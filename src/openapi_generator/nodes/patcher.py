"""
Patcher — one piece of the document per LLM call (PROBLEMS P32).

For the current piece in operations_plan[current_op_idx] — a schema, a
security scheme, an operation, the parameters a path shares, or a callback
(utils.pieces):

  - Early-return for an operation whose action is 'keep' or 'discard' → no
    LLM. The legacy fragment already in final_openapi is kept (the Assembler
    pops it when action='discard'). Returns an empty fragment.

  Otherwise:
    1. The piece's rules, and only those, from target.source_rule_ids, gated
       through _rule_verdict: rules the bank's Validator rejected are marked
       DISPUTED, with the objection and the bank's score, and the model
       decides; none is dropped (P39).
    2. The baseline: what the document (seeded from the legacy) already holds
       at the piece's address, when it holds anything.
    3. The context of the piece: the specification clauses its rules were read
       from, by the clause number in their section_title (the Loader's
       sections, no search); the names of the schemas the document defines, for $refs; for
       an operation, the parameters its path declares for every method; the
       OpenAPI 3.0 sections of the constructs it uses, asked by construct name.
       A similarity search over the specification only when no clause was
       found.
    4. One LLM call (PatcherPiece): the content alone.
    5. The code places the content at the piece's address, and checks it —
       shape (utils.document_shape) and OpenAPI 3.0 structure. A piece that
       fails is written once more, with what was wrong.

  The model no longer sees the whole document, nor writes an operation and
  every schema it carries in one answer: the largest of those answers were the
  ones that went wrong, and blocks came back at places the model chose (P30,
  P31).

After the review, the Validator's fixes are applied as EDITS (action, place,
value), each carried out by the code at its place; nothing else is restated.

State reads:
    operations_plan, current_op_idx, op_iteration_count, rules_bank,
    legacy_openapi, final_openapi, parsed_spec_sections, rag_exclude,
    validation_errors

State writes:
    current_fragment        — the piece placed at its address (empty for keep/discard)
    op_iteration_count      — incremented by 1
    op_context              — per operation, the context it was written from
    shape_errors            — what a piece or an edit put where it cannot go

LLM/Retriever injection:
    llm        — passed via build_openapi_gen_graph(llm=...); falls back
                 to config.llm_config.get_llm() when None.
    retriever  — 3GPP spec RAG callable; falls back to
                 rag.retriever.node_retriever (this specification's own
                 collection and the corpus, P31). OpenAPI reference RAG
                 is always tools.rag_tools.search_openapi_reference.
"""

import copy
import json
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import yaml

from openapi_generator.config import get_logger
from openapi_generator.prompts.patcher_prompts import patcher_prompt, piece_task
from openapi_generator.rag.cited_specs import cited_context
from openapi_generator.schemas.operation import PatcherPiece
from openapi_generator.schemas.rule_types import format_for_prompt
from openapi_generator.utils.bank_gaps import declared_incomplete_refs
from openapi_generator.utils.document_shape import check_components_shape, check_paths_shape
from openapi_generator.utils.parsers import normative_only
from openapi_generator.utils.pieces import existing_content, piece_address, piece_label, place
from openapi_generator.utils.request_body import body_declared_optional, complete_body_required
from openapi_generator.utils.structured import invoke_structured

logger = get_logger(__name__)

# The full taxonomy, not just the types this piece happens to carry: the
# guidance has to hold for any MnS, and a bank that starts emitting a type the
# prompt never described would otherwise be handled blind.
RULE_TYPE_GUIDE = format_for_prompt()

# A piece that fails its check is written once more, with what was wrong.
PIECE_ATTEMPTS = 2
# How much of the specification one call reads: each source clause, and all.
CLAUSE_CHARS = 12000
CLAUSES_CHARS = 30000
# How much of the specifications the source clauses cite one call reads (P31).
CITED_CHARS = 8000
# OpenAPI reference sections per piece. The default (10) was 16 to 20 thousand
# characters per call, most of it about other constructs (P31).
REFERENCE_CHUNKS = 4

# The constructs each kind of piece is made of, for the OpenAPI reference.
_PIECE_CONSTRUCTS = {
    "schema": "Schema Object",
    "security": "Security Scheme Object",
    "operation": "Operation Object",
    "path": "Path Item Object Parameter Object",
    "callback": "Callback Object Path Item Object",
}


def _empty_fragment(target_op: Dict[str, Any]) -> Dict[str, Any]:
    """Skeleton returned when there is nothing to do (no LLM call)."""
    return {
        "path": target_op.get("path", ""),
        "method": target_op.get("method", ""),
        "paths": {},
        "components": {},
    }


def _rule_score(rule: Dict[str, Any]) -> Optional[float]:
    """The score the bank's reviewer gave the rule, or None when it gave none.

    The bank writes it as `reflector_score`; `reflection_confidence` is the
    name older banks used, read when it is there. Reading only the old name
    left every rule of the bank of 18/Nov unscored (P39).
    """
    for field in ("reflector_score", "reflection_confidence"):
        value = rule.get(field)
        if isinstance(value, (int, float)) and not isinstance(value, bool):
            return float(value)
    return None


def _rule_verdict(rule: Dict[str, Any]) -> Tuple[str, str]:
    """Decide how one rules_bank rule is shown, returning (verdict, objection).

    A rule the bank's Validator approved is authoritative — 'ok', whatever its
    score: the score does not track correctness (a wrong rule scored 1.0, a
    right one 0.0, P39), so marking approved rules as doubtful would invite the
    model to take right ones out.

    A rule it rejected was force-included by the bank's Builder at MAX_ITERATIONS,
    and always goes to 'review': it reaches the prompt with the Validator's
    objection, the reviewer's score and reasoning, and the model decides whether
    to apply it. No rule is dropped before anyone reads it (P39, decided 13/Dec);
    the score and the bank's own suggestion to discard are evidence for that
    decision, not a decision.

    The bank does not persist `error_type` on a force-included rule — its Builder
    folds it into `validation_notes` as "Force-included at max attempts.
    Failed: <instruction>".
    """
    if rule.get("validation_passed", True):
        return "ok", ""

    notes = (rule.get("validation_notes") or "").strip()
    objection = notes.split("Failed:", 1)[1].strip() if "Failed:" in notes else notes
    return "review", objection


def _references_line(mapping: Dict[str, Any]) -> str:
    """The schemas a rule names in `openapi_mapping.references`, as $ref targets.

    A rule may give its target only there: the request bodies of the bank of
    18/Nov carry the media type as their value and the schema only as a
    reference, and without it the model wrote `application/json: {}` (P34).
    """
    targets = []
    for ref in mapping.get("references") or []:
        if not isinstance(ref, dict) or not ref.get("schema_name"):
            continue
        target = f"{ref.get('file') or ''}#/components/schemas/{ref['schema_name']}"
        if target not in targets:
            targets.append(target)
    return ", ".join(f"'{t}'" for t in targets)


def _build_rules_block(
    rules: List[Dict[str, Any]],
    indices: List[int],
    gaps: Optional[Dict[int, Dict[str, Any]]] = None,
    known_errors: Optional[List[Dict[str, Any]]] = None,
) -> Tuple[str, Dict[str, List[int]]]:
    """Render the applicable rules for the prompt, gated by their bank verdict.

    `known_errors` (utils.known_errors) marks the rules a known error of the
    bank corrects, with the correction, so every node reads the decision next
    to the rule it overrides (P40, P41).

    `gaps` (utils.bank_gaps.declared_incomplete_refs) marks the rules whose $ref
    the bank declared it never completed: the reference is written as given and
    its target is not defined here — inventing a local definition would turn a
    gap the bank declared into a schema nobody specified (P7, P16).

    Returns (block, buckets); buckets maps verdict → rule indices so the caller
    can log what was used and what was withheld.
    """
    buckets: Dict[str, List[int]] = {"ok": [], "review": []}
    if not indices:
        return "(no rules attached to this operation)", buckets

    # Error-response rules the document leaves out by decision (P27): a pure
    # function of the rules, so every node sees the same choice the Planner made.
    from openapi_generator.utils.error_responses import select_error_responses
    left_out = select_error_responses(rules)

    lines: List[str] = []
    for i in indices:
        if not 0 <= i < len(rules):
            logger.warning(f"Patcher → rule index {i} out of range; skipping")
            continue
        r = rules[i]
        verdict, objection = _rule_verdict(r)
        buckets[verdict].append(i)

        mapping = r.get("openapi_mapping") or {}
        entry = [
            f"- [{i}] type={r.get('rule_type', '?')} "
            f"source={r.get('source_name', '?')!r}",
            f"      status     : {'VALIDATED' if verdict == 'ok' else 'DISPUTED'}",
            f"      text       : {r.get('rule_text', '?')}",
            f"      maps to    : object={mapping.get('openapi_object', '?')} "
            f"field={mapping.get('openapi_field', '?')} "
            f"value={mapping.get('openapi_value', '?')!r}",
        ]
        references = _references_line(mapping)
        if references:
            entry.append(f"      references : {references}")
        from openapi_generator.utils.known_errors import rule_correction
        correction = rule_correction(known_errors or [], r)
        if correction:
            entry.append(f"      correction : {correction}")
        if i in left_out:
            entry.append(
                f"      decision   : LEFT OUT BY THE GENERATOR ({left_out[i]['case']}): "
                f"{left_out[i]['reason']}. Do not write this response and do not ask "
                "for it (PROBLEMS P27).")
        gap = (gaps or {}).get(i)
        if gap:
            undefined = ", ".join(gap["types"]) or "its target"
            entry.append(
                f"      gap        : DECLARED BY THE RULES BANK — {gap['reason']} "
                f"Write the $ref exactly as given and do not define {undefined} in "
                "this document."
            )
        if verdict == "review":
            reasoning = " ".join((r.get("reflection_reasoning") or "").split())
            score = _rule_score(r)
            entry.append(f"      objection  : {objection or '(the bank recorded none)'}")
            if reasoning:
                entry.append(f"      defence    : {reasoning[:600]}")
            if score is not None:
                entry.append(f"      bank score : {score:.2f} (the bank reviewer's; not a verdict)")
            if r.get("discard_suggestion"):
                entry.append("      bank note  : the bank's reviewer suggested discarding it")
            entry.append(
                "      -> Weigh the objection against the defence and the spec "
                "context. Apply this rule only if it holds up; otherwise omit it."
            )
        lines.append("\n".join(entry))

    return ("\n".join(lines) if lines else "(no usable rule for this operation)"), buckets


# The model's report on its own correction work (PatcherCorrectedDocument's
# applied / skipped / removed). Not OpenAPI, so it must never reach the document.
_REPORT_KEYS = frozenset({"applied", "skipped", "removed"})

# OpenAPI maps whose keys are NAMES chosen by the document — a path, a property,
# a schema, a status code, a media type — rather than fixed field names. A key
# there is content even when it is spelled like a report key: a schema may well
# have a property called `removed`.
_NAME_MAPS = frozenset({
    "paths", "properties", "patternProperties", "schemas", "parameters",
    "requestBodies", "responses", "headers", "content", "encoding", "examples",
    "links", "callbacks", "securitySchemes", "variables", "mapping",
})


def _strip_report_keys(node: Any, _at: str = "", names: bool = False) -> List[str]:
    """Drop the model's report keys wherever they sit, in place. Returns the
    dotted paths dropped.

    The structured output invites the model to nest its report inside the
    blocks it returns rather than beside them — `applied` turned up under
    `put.callbacks`, `skipped` under `put` (P10). Filtering only the first
    level let those through to the published YAML, so the whole tree is
    walked. `names` marks a dict whose keys are names (see _NAME_MAPS); those
    keys are content and are never dropped.
    """
    dropped: List[str] = []
    if isinstance(node, dict):
        for key in list(node):
            here = f"{_at}.{key}" if _at else str(key)
            if not names and key in _REPORT_KEYS:
                node.pop(key)
                dropped.append(here)
                continue
            dropped.extend(_strip_report_keys(
                node[key], here, names=not names and key in _NAME_MAPS
            ))
    elif isinstance(node, list):
        for i, value in enumerate(node):
            dropped.extend(_strip_report_keys(value, f"{_at}[{i}]"))
    return dropped


_INDEX = re.compile(r"\[(\d+)\]")
_INDEXED_KEY = re.compile(r"(.+?)((?:\[\d+\])+)")


_BRACKET_KEY = re.compile(r"""\[(['"])(.+?)\1\]""")


def place_steps(where: str) -> List[str]:
    """The steps of a dotted place, with a key in brackets taken as one quoted step.

    The review writes a key holding dots in brackets, as JSONPath does —
    `callbacks.notifyMOICreation['{$request.body#/notificationRecipientAddress}'].post`
    — and split on dots that key matched nothing: in the run of 14/Dec ten fixes
    at callbacks were lost that way. `['key']` becomes the step `'key'`, which
    _locate joins back across its dots and _key_in reads without the quotes. A
    list index (`oneOf[0]`) is not in quotes and stays as it is.
    """
    spelled = _BRACKET_KEY.sub(lambda m: f".{m.group(1)}{m.group(2)}{m.group(1)}", where or "")
    return [s for s in spelled.split(".") if s]


def _unquoted(step: str) -> str:
    """A step of a place without the quotes YAML writes around some keys."""
    step = step.strip()
    if len(step) >= 2 and step[0] == step[-1] and step[0] in "'\"":
        return step[1:-1]
    return step


def _bare(step: str) -> str:
    """A key as it is spelled once its quotes and its outer braces are gone."""
    step = _unquoted(step)
    if len(step) >= 2 and step[0] == "{" and step[-1] == "}" and _balanced(step[1:-1]):
        return step[1:-1]
    return step


def _key_in(node: Dict[str, Any], step: str) -> Optional[Any]:
    """The key of `node` a step names, or None.

    The step is taken as written first. Failing that, the Validator may have
    written the key as the YAML shows it, or without the braces it has: in the
    run of 25/Nov a callback's expression came as `'{$request.body#/…}'` (the
    quotes YAML puts around a key starting with `{`) and as `$request.body#/…`,
    and every fix at those places was lost (P36). The key is then matched
    without quotes and outer braces, and only when exactly one key matches.
    """
    if step in node:
        return step
    unquoted = _unquoted(step)
    if unquoted in node:
        return unquoted
    bare = _bare(step)
    matches = [key for key in node if isinstance(key, str) and _bare(key) == bare]
    return matches[0] if len(matches) == 1 else None


def _locate(node: Any, segments: List[str]) -> Optional[Tuple[Any, Any]]:
    """The (parent, key) a dotted path names in the document, or None.

    A dotted path cannot be split blindly on dots: keys may hold dots
    themselves. A callback is keyed by a runtime expression such as
    '{$request.body#/<field>}', which a split on '.' cuts in two, so no removal
    inside a callback ever resolved. The segments are therefore matched against
    the keys actually present, longest join first, backing off when the rest of
    the path does not resolve below it.

    A list item is named by its index after the key — `oneOf[0].required` —
    and then the parent is the list and the key the index. Without it no place
    inside a composition member could be named (PROBLEMS P30, D).

    A step written with quotes, or without the braces of the key it names, is
    matched to that key (_key_in, P36).
    """
    if not segments:
        return None
    if isinstance(node, list):
        match = _INDEX.fullmatch(segments[0])
        if not match or int(match.group(1)) >= len(node):
            return None
        index = int(match.group(1))
        return (node, index) if len(segments) == 1 else _locate(node[index], segments[1:])
    if not isinstance(node, dict):
        return None
    for end in range(len(segments), 0, -1):
        joined = ".".join(segments[:end])
        candidates = [(_key_in(node, joined), [])]
        indexed = _INDEXED_KEY.fullmatch(joined)
        if indexed and candidates[0][0] is None:
            candidates.append((_key_in(node, indexed.group(1)),
                               _INDEX.findall(indexed.group(2))))
        for key, indices in candidates:
            if key is None:
                continue
            rest = [f"[{i}]" for i in indices] + segments[end:]
            if not rest:
                return node, key
            found = _locate(node[key], rest)
            if found is not None:
                return found
    return None


# Signals in a rule → the OpenAPI 3.0 section that governs what it produces.
# Keys are the reference document's own headings, which is what the collection
# is indexed on.
_CONSTRUCT_BY_SIGNAL = {
    "Reference Object $ref": lambda field, value, rtype: "$ref" in value,
    "Schema Object composition allOf oneOf anyOf":
        lambda field, value, rtype: field in ("allOf", "oneOf", "anyOf"),
    "Responses Object status codes content":
        lambda field, value, rtype: rtype == "response",
    "Request Body Object content":
        lambda field, value, rtype: rtype == "request_body",
    "Parameter Object in path query":
        lambda field, value, rtype: rtype in ("path_parameter", "query_parameter"),
}


def _openapi_reference_query(
    rules: List[Dict[str, Any]], indices: List[int], base: str = ""
) -> str:
    """Name the OpenAPI constructs this fragment will use, for the reference RAG.

    The two RAGs need different questions. The 3GPP collection is asked in the
    specification's own vocabulary ("POST /notificationSink —
    notifyThresholdCrossing"). The OpenAPI-reference collection holds the
    OpenAPI 3.0 document, where those words never occur — asking it the same
    question returns whatever sits nearby rather than the sections that govern
    what we are about to write. The rules already say which constructs the
    fragment will contain, so we ask for those by name. `base` names the
    construct the piece itself is (a Schema Object, a Callback Object), asked
    first.
    """
    wanted = [base] if base else []
    for i in indices:
        if not 0 <= i < len(rules):
            continue
        mapping = rules[i].get("openapi_mapping") or {}
        args = (
            str(mapping.get("openapi_field") or ""),
            str(mapping.get("openapi_value") or ""),
            rules[i].get("rule_type") or "",
        )
        wanted += [name for name, matches in _CONSTRUCT_BY_SIGNAL.items()
                   if matches(*args) and name not in wanted]
    return " — ".join(wanted) if wanted else "Schema Object Operation Object"


def _decide_servers(
    llm,
    retriever,
    spec_text: str,
    document_paths: List[str],
    spec_collection: str = "",
    target_number: str = "",
) -> List[Dict[str, Any]]:
    """Work out the document's `servers`, reading the specification.

    The generator owns this block: it says where the service is hosted, which
    is a property of the document rather than a rule extracted from a clause.

    A specification may legitimately declare no server — a notification sink
    addressed through a subscription has none the producer could name — and in
    that case a marked placeholder goes in, so the document still tells a
    client what to call and the gap stays visible instead of being filled with
    a sibling service's prefix.
    """
    from openapi_generator.prompts.patcher_prompts import patcher_servers_prompt
    from openapi_generator.schemas.operation import PatcherServerDecision
    from openapi_generator.utils.servers import (
        explain_empty_defaults,
        placeholder_servers,
        uri_clauses,
    )

    rag_context = ""
    if retriever is not None and document_paths:
        try:
            chunks = retriever(
                f"resource URI structure server root {document_paths[0]}", k=3
            )
            rag_context = "\n\n---\n\n".join(chunks or [])
        except Exception as e:
            logger.warning(f"Patcher → servers RAG failed: {e}")

    clauses = uri_clauses(spec_text, document_paths, spec_collection)
    # The URI variables are defined by reference ("See clause 4.4.2 of TS
    # 32.158"): the cited text comes along (P31).
    cited, cited_numbers = cited_context(clauses, target_number, CITED_CHARS)
    if cited_numbers:
        logger.info(f"Patcher → servers: read the cited TS {', '.join(cited_numbers)}")
    try:
        chain = patcher_servers_prompt | llm.with_structured_output(
            PatcherServerDecision, method="function_calling"
        )
        decision: PatcherServerDecision = invoke_structured(chain, {
            "document_paths": ", ".join(document_paths) or "(none yet)",
            "uri_clauses": clauses,
            "cited_specs": cited or "(no other specification cited)",
            "rag_context": rag_context or "(no 3GPP RAG context)",
        }, "servers pass")
    except Exception as e:
        logger.error(f"Patcher → servers pass failed: {e}", exc_info=True)
        return [placeholder_servers(
            f"The servers pass could not run ({type(e).__name__}), so the "
            "specification was never consulted for this block."
        )]

    if not decision.url:
        logger.info(f"Patcher → no server in the specification: {decision.rationale[:120]}")
        return [placeholder_servers(
            decision.rationale
            or "The specification states no server for this service."
        )]

    server: Dict[str, Any] = {"url": decision.url}
    if decision.description:
        server["description"] = decision.description
    if decision.variables:
        # description before default, the order the published specs use.
        server["variables"] = {
            v.name: {
                key: value
                for key, value in (("description", v.description), ("default", v.default))
                if value or key == "default"
            }
            for v in decision.variables
        }
        # The empty default stays; the description says why (P38).
        noted = explain_empty_defaults(server["variables"])
        if noted:
            logger.info(f"Patcher → servers: no value in the specification for {', '.join(noted)}")
    logger.info(f"Patcher → servers: {decision.url}")
    return [server]


# ── The context of one piece ─────────────────────────────────────────────

def _target_number(state: dict) -> str:
    """The spec_number of the specification being generated ("28532"), or ""."""
    from openapi_generator.rag.retriever import target_spec_number

    return target_spec_number(state.get("spec_doc_path") or "", state.get("rag_exclude"))


_CLAUSE_NUMBER = re.compile(r"^\s*(\d+(?:\.[0-9A-Za-z]+)*)(?=\s|$)")


def _clause_number(title: str) -> str:
    """The clause number a heading starts with ('12.1.1.4.1a.1 Type Resource' → '12.1.1.4.1a.1')."""
    match = _CLAUSE_NUMBER.match(str(title or ""))
    return match.group(1) if match else ""


def _source_clauses(
    rules: List[Dict[str, Any]],
    indices: List[int],
    sections: List[Dict[str, Any]],
) -> Tuple[str, List[str]]:
    """The specification text the piece's rules were read from, and the clause numbers.

    Every rule carries the clause it came from. Those clauses are the exact
    context of the piece, taken from the Loader's sections — no search. A
    search by similarity, asked "PUT /{className}={id} — createMOI", brought
    back TS 28.831's change proposals and the YANG mapping instead (P31).

    Matched by the clause NUMBER in the titles, never by `section_id`: each
    repository numbers the sections it parses in its own sequence, and for TS
    28.532 the bank's is two behind the Loader's — matched by id, Resource
    would have been given the clause of CorrelatedNotification. A clause
    without a number is matched by its whole title.
    """
    by_key: Dict[str, Dict[str, Any]] = {}
    for section in sections or []:
        title = str(section.get("title") or "").strip()
        by_key.setdefault(_clause_number(title) or title, section)
    wanted: List[str] = []
    for i in indices:
        if 0 <= i < len(rules):
            title = str(rules[i].get("section_title") or "").strip()
            key = _clause_number(title) or title
            if key and key not in wanted:
                wanted.append(key)
    blocks: List[str] = []
    found: List[str] = []
    total = 0
    for key in wanted:
        section = by_key.get(key)
        if not section:
            continue
        text = (section.get("content") or "").strip() or "(no text of its own)"
        if len(text) > CLAUSE_CHARS:
            text = text[:CLAUSE_CHARS] + "\n[… clause cut here]"
        block = f"§ {section.get('title') or key}\n{text}"
        if total + len(block) > CLAUSES_CHARS and blocks:
            logger.info(f"Patcher → clause {key} left out: the clauses reached {total} characters")
            continue
        blocks.append(block)
        found.append(key)
        total += len(block)
    return "\n\n---\n\n".join(blocks), found


def _schema_names(state: dict, own: str = "") -> str:
    """The schemas this document defines, by name: what a local $ref may point at."""
    from openapi_generator.utils.reference_gaps import rule_schemas

    names = set(rule_schemas(state.get("rules_bank")))
    for source in (state.get("final_openapi"), state.get("legacy_openapi")):
        names |= set(((source or {}).get("components") or {}).get("schemas") or {})
    names.discard(own)
    return ", ".join(sorted(names)) or "(none)"


def _path_parameters(plan: List[Dict[str, Any]], rules: List[Dict[str, Any]], path: str) -> str:
    """For an operation: the parameters its path declares for every method."""
    lines = []
    for item in plan:
        if item.get("kind") == "path" and item.get("path") == path:
            for rid in item.get("source_rule_ids") or []:
                if 0 <= rid < len(rules):
                    mapping = rules[rid].get("openapi_mapping") or {}
                    lines.append(f"  - {mapping.get('openapi_field', '?')} "
                                 f"({rules[rid].get('source_name', '?')})")
    return "\n".join(lines) or "(none)"


def _as_yaml(node: Any) -> str:
    try:
        return yaml.safe_dump(node, sort_keys=False, allow_unicode=True).strip()
    except Exception:
        return json.dumps(node, indent=2, ensure_ascii=False)


def _piece_problems(
    piece: Dict[str, Any], fragment: Dict[str, Any], aside: List[Dict[str, Any]]
) -> List[Dict[str, str]]:
    """What is wrong with a piece before it joins the document: shape and structure.

    Run on copies: the Assembler runs the shape check again and takes out what
    does not belong. Local $refs are not checked here — other pieces define
    their targets — only the OpenAPI 3.0 structure of the piece itself.
    """
    from openapi_generator.utils.openapi_validity import _schema_problems

    paths = copy.deepcopy(fragment.get("paths") or {})
    components = copy.deepcopy(fragment.get("components") or {})
    problems = [{"where": a["where"], "problem": a["problem"]} for a in aside]
    problems += [{"where": e["where"], "problem": e["problem"]}
                 for e in check_paths_shape(paths) + check_components_shape(components)]
    if not (fragment.get("paths") or fragment.get("components")):
        problems.append({"where": piece_address(piece), "problem": "the piece came back empty"})
    if problems:
        return problems

    probe = {"openapi": "3.0.1", "info": {"title": "piece", "version": "0"},
             "paths": copy.deepcopy(fragment.get("paths") or {})}
    if fragment.get("components"):
        probe["components"] = copy.deepcopy(fragment["components"])
    if piece.get("kind") == "callback":
        # The owner operation is another piece; only its callbacks are here.
        owner = probe["paths"][piece["path"]][piece["method"]]
        owner.setdefault("responses", {"default": {"description": "owner"}})
    return _schema_problems(probe)


def _problems_block(problems: List[Dict[str, str]], previous: Dict[str, Any]) -> str:
    lines = ["YOUR PREVIOUS ANSWER FOR THIS PIECE WAS WRONG — write the piece again,",
             "fixing these and changing nothing else:"]
    lines += [f"  - {p['where']}: {p['problem']}" for p in problems]
    lines += ["", "Your previous content:", _as_yaml(previous), ""]
    return "\n".join(lines)


def _build_piece(state: dict, llm, retriever) -> Dict[str, Any]:
    """Write the current piece: one LLM call (two when the check fails), placed by code."""
    plan = state.get("operations_plan") or []
    idx = state.get("current_op_idx", 0)
    iteration = state.get("op_iteration_count", 0)
    target = plan[idx]
    kind = target.get("kind") or "operation"
    label = piece_label(target)
    action = target.get("action", "create")
    logger.info(f"Patcher → piece {idx + 1}/{len(plan)} ({label}) action={action}")

    if kind == "operation" and action in ("keep", "discard"):
        logger.info(f"Patcher → skipping LLM for action={action} on {label}")
        return {"current_fragment": _empty_fragment(target), "op_iteration_count": iteration + 1}

    rules_bank = state.get("rules_bank") or {}
    rules: List[Dict[str, Any]] = rules_bank.get("rules") or []
    ids = target.get("source_rule_ids") or []

    applicable_rules, buckets = _build_rules_block(rules, ids, declared_incomplete_refs(rules_bank),
                                                   state.get("known_errors"))
    logger.info(
        f"Patcher → rules for {label}: {len(buckets['ok'])} validated, "
        f"{len(buckets['review'])} disputed (for the model to decide)"
    )

    baseline = existing_content(state.get("final_openapi"), target)
    if baseline is None:
        baseline = existing_content(state.get("legacy_openapi"), target)

    clauses, clause_ids = _source_clauses(rules, ids, state.get("parsed_spec_sections") or [])
    rag_context = ""
    if not clauses:
        # Only when the rules name no clause the Loader has: a complement, never the source.
        from openapi_generator.rag.retriever import node_retriever
        names = " — ".join(dict.fromkeys(
            rules[i].get("source_name") or "" for i in ids if 0 <= i < len(rules)))
        try:
            chunks = node_retriever(state, retriever)(
                f"{label} — {names}".strip(" —"), k=3)
            rag_context = "\n\n---\n\n".join(chunks or [])
        except Exception as e:
            logger.warning(f"Patcher → 3GPP RAG call failed: {e}")
    # What the source clauses cite, from the cited specification itself (P31).
    cited, cited_numbers = (cited_context(clauses, _target_number(state), CITED_CHARS)
                            if clauses else ("", []))
    logger.info(
        f"Patcher → context for {label}: clauses {', '.join(clause_ids) or '(none)'}"
        + (f"; cited TS {', '.join(cited_numbers)}" if cited_numbers else "")
        + ("" if clauses else f"; similarity search {'found passages' if rag_context else 'found nothing'}")
    )

    reference = ""
    reference_query = _openapi_reference_query(rules, ids, _PIECE_CONSTRUCTS.get(kind, ""))
    try:
        from openapi_generator.tools.rag_tools import search_openapi_reference
        reference = search_openapi_reference(reference_query, k=REFERENCE_CHUNKS) or ""
    except Exception as e:
        logger.warning(f"Patcher → OpenAPI reference RAG call failed: {e}")

    summary = [f"kind    : {kind}", f"address : {piece_address(target)}", f"action  : {action}"]
    if target.get("name"):
        summary.insert(1, f"name    : {target['name']}")
    if target.get("path"):
        summary.insert(1, f"path    : {target['path']}"
                       + (f"\nmethod  : {target['method']}" if target.get("method") else ""))

    inputs = {
        "piece_task": piece_task(kind),
        "piece_summary": "\n".join(summary),
        "applicable_rules": applicable_rules,
        "baseline": _as_yaml(baseline) if baseline is not None else "(none)",
        "source_clauses": clauses or "(no source clause found)",
        "cited_specs": cited or "(no other specification cited)",
        "schema_names": _schema_names(state, target.get("name", "") if kind == "schema" else ""),
        "path_parameters": (_path_parameters(plan, rules, target.get("path", ""))
                            if kind == "operation" else "(not an operation)"),
        "rag_context": rag_context or "(not needed: the source clauses are above)"
        if clauses else rag_context or "(nothing found)",
        "openapi_reference": reference or "(OpenAPI reference unavailable for this run)",
        "rule_type_guide": RULE_TYPE_GUIDE,
        "problems_to_fix": "",
    }

    chain = patcher_prompt | llm.with_structured_output(PatcherPiece, method="function_calling")
    fragment: Dict[str, Any] = {}
    aside: List[Dict[str, Any]] = []
    for attempt in range(1, PIECE_ATTEMPTS + 1):
        try:
            answer: PatcherPiece = invoke_structured(chain, inputs, "Patcher")
        except Exception as e:
            logger.error(f"Patcher → LLM call failed for {label}: {e}", exc_info=True)
            break
        fragment, aside = place(target, answer.content)
        problems = _piece_problems(target, fragment, aside)
        if not problems:
            # What the model decided about each rule the bank rejected (P39).
            for line in answer.disputed:
                logger.info(f"Patcher → disputed rule, {label}: {line}")
            if buckets["review"] and not answer.disputed:
                logger.warning(
                    f"Patcher → {label}: rules {buckets['review']} were disputed and "
                    "the model said nothing about them"
                )
            break
        for p in problems:
            logger.warning(f"Patcher → {label}, attempt {attempt}: {p['where']}: {p['problem']}")
        inputs["problems_to_fix"] = _problems_block(problems, answer.content)

    if not fragment:
        return {"current_fragment": _empty_fragment(target), "op_iteration_count": iteration + 1}

    # The guide's convention for request bodies, applied by code (P35).
    if kind in ("operation", "callback") and not body_declared_optional(rules, ids):
        for where in complete_body_required(fragment.get("paths") or {}, "paths"):
            logger.info(f"Patcher → {label}: required: true written at {where}")

    logger.info(f"Patcher → wrote {label} at {piece_address(target)}")
    out: Dict[str, Any] = {
        "current_fragment": fragment,
        "op_iteration_count": iteration + 1,
        # What the piece held that belongs to another piece stays out.
        "shape_errors": (state.get("shape_errors") or []) + aside,
    }

    # Kept for the Reflector, which reviews each operation with its path's
    # parameters and its callbacks: judged against other passages, a sound
    # operation can be made to look wrong.
    if kind in ("operation", "path", "callback"):
        context = dict(state.get("op_context") or {})
        owners = ([f"{target['method']} {target['path']}"] if kind != "path" else
                  [f"{p.get('method')} {p.get('path')}" for p in plan
                   if p.get("kind") == "operation" and p.get("path") == target.get("path")])
        for key in owners:
            kept = dict(context.get(key) or {})
            text = "\n\n---\n\n".join(t for t in (clauses or rag_context, cited) if t)
            if text and text not in (kept.get("rag_context") or ""):
                kept["rag_context"] = "\n\n---\n\n".join(
                    t for t in (kept.get("rag_context"), text) if t)
            kept.setdefault("openapi_reference", reference)
            context[key] = kept
        out["op_context"] = context

    # `servers` belongs to the document, not to any piece, so it is settled
    # once — on the first piece that produces paths, which are what identify
    # the service when a specification defines several.
    final_openapi = state.get("final_openapi")
    paths_block = fragment.get("paths") or {}
    if final_openapi is not None and not final_openapi.get("servers") and paths_block:
        document_paths = sorted(set(final_openapi.get("paths") or {}) | set(paths_block))
        spec_text = ""
        spec_path = state.get("spec_doc_path") or ""
        if spec_path:
            try:
                # Normative text only, as the Loader reads it. The annex holds
                # the finished OpenAPI documents, `servers` block included.
                spec_text = normative_only(Path(spec_path).read_text(encoding="utf-8"))
            except Exception as e:
                logger.warning(f"Patcher → could not read the spec for servers: {e}")
        from openapi_generator.rag.retriever import node_retriever
        updated = copy.deepcopy(final_openapi)
        updated["servers"] = _decide_servers(
            llm, node_retriever(state, retriever), spec_text,
            document_paths, state.get("spec_collection", ""), _target_number(state),
        )
        out["final_openapi"] = updated
    return out


# ── Correction by edits ──────────────────────────────────────────────────

def _balanced(segment: str) -> bool:
    return segment.count("{") == segment.count("}")


def _set_at(document: Dict[str, Any], where: str, value: Any) -> bool:
    """Write `value` at the dotted place `where`, creating what is missing. False when it cannot.

    An existing place is found as _locate finds it (keys holding dots, list
    indices). A missing place is created only when its parent exists: the
    last step is the one new key, or one item at the end of a list. Deeper is
    refused. A key holding a dot cannot be told from two steps — in the run of
    25/Nov the Validator wrote a callback expression without its braces,
    `$request.body#/…`, and creating each step left an empty `$request` key in
    two callbacks — so something new and deep is written by setting its
    parent with the content inside the value.
    """
    segments = place_steps(where)
    if not segments:
        return False
    found = _locate(document, segments)
    if found is not None:
        parent, key = found
        parent[key] = copy.deepcopy(value)
        return True
    for cut in range(len(segments) - 1, -1, -1):
        if cut:
            above = _locate(document, segments[:cut])
            if above is None:
                continue
            node = above[0][above[1]]
        else:
            node = document
        rest = segments[cut:]
        if len(rest) != 1 or not _balanced(rest[0]):
            return False
        # A new key is written as a key, not as YAML shows it: `'4XX'` is `4XX`.
        last = _unquoted(rest[0])
        indexed = re.fullmatch(r"(.*?)((?:\[\d+\])+)", last)
        if indexed:
            key, positions = indexed.group(1), [int(i) for i in _INDEX.findall(indexed.group(2))]
            container = node.get(key) if key else node
            if key and container is None and isinstance(node, dict) and positions == [0]:
                node[key] = [copy.deepcopy(value)]
                return True
            for position in positions[:-1]:
                if not isinstance(container, list) or position >= len(container):
                    return False
                container = container[position]
            if isinstance(container, list) and positions[-1] == len(container):
                container.append(copy.deepcopy(value))
                return True
            return False
        if not isinstance(node, dict):
            return False
        node[last] = copy.deepcopy(value)
        return True
    return False


def _apply_corrections(state: dict, llm, retriever) -> Dict[str, Any]:
    """Apply the Validator's fixes to the assembled document, as edits.

    One call for all of them: the fixes touch places spread across the
    document and some depend on each other — a schema added and the $ref
    pointing at it. The model returns edits (action, place, value) and the code
    carries each out at its place, so everything no edit names stays exactly as
    it was; nothing is restated (P32).
    """
    from openapi_generator.nodes.reflector import document_rag_context
    from openapi_generator.prompts.patcher_prompts import patcher_correction_prompt
    from openapi_generator.schemas.operation import PatcherCorrectionEdits
    from openapi_generator.utils.review_view import review_view

    document = state.get("final_openapi") or {}
    fixes = state.get("validation_errors") or []
    iteration = state.get("op_iteration_count", 0)
    rules = (state.get("rules_bank") or {}).get("rules") or []
    plan = state.get("operations_plan") or []

    logger.info(f"Patcher → applying {len(fixes)} fix(es), round {iteration + 1}")

    # The rules of the places the fixes touch, as the Validator read them (P41).
    from openapi_generator.nodes.reflector import rules_for_places
    rules_block, rule_type_guide = rules_for_places(
        state, document,
        [f.get("ref") or "" for f in fixes],
        [f.get("instruction") or "" for f in fixes],
        [rid for f in fixes for rid in (f.get("rule_ids") or []) if isinstance(rid, int)],
        "Patcher")
    _, reference = document_rag_context(document, rules, plan, retriever=None)

    fixes_block = "\n".join(
        f"  - {f.get('action', 'change').upper()} at {f.get('ref', '?')}\n"
        f"      {f.get('instruction', '')}"
        + (f"\n      rules: {f['rule_ids']}" if f.get("rule_ids") else "")
        for f in fixes
    )

    try:
        chain = patcher_correction_prompt | llm.with_structured_output(
            PatcherCorrectionEdits, method="function_calling"
        )
        corrected: PatcherCorrectionEdits = invoke_structured(chain, {
            "document_yaml": yaml.safe_dump(review_view(document), sort_keys=False,
                                            allow_unicode=True),
            "fixes": fixes_block,
            "applicable_rules": rules_block,
            "rule_type_guide": rule_type_guide,
            "openapi_reference": reference or "(no OpenAPI reference)",
        }, "correction pass")
    except Exception as e:
        # Includes an answer that did not parse (invoke_structured raises on
        # None). Leave the document as it was; the round is spent either way,
        # and the budget in graph.conditions stops the loop.
        logger.error(f"Patcher → correction pass failed: {e}", exc_info=True)
        return {"op_iteration_count": iteration + 1, "validation_errors": []}

    updated = copy.deepcopy(document)
    for edit in corrected.edits:
        logger.debug(f"Patcher → edit {edit.action} at {edit.where}: {str(edit.value)[:200]}")

    # Every place names the document as it stood before the edits. The sets go
    # first, in order; then the removals, every one resolved before any goes,
    # list items from the highest index down, so that no edit shifts the place
    # another one names. A place that does not resolve is a disagreement
    # between what the model says and what the document holds: logged, never
    # passed over.
    not_done: List[str] = []
    for edit in [e for e in corrected.edits if e.action == "set"]:
        value = edit.value
        if isinstance(value, (dict, list)):
            stripped = _strip_report_keys(value, edit.where)
            if stripped:
                logger.warning(f"Patcher → dropped the model's report keys from an edit: {stripped}")
        if _set_at(updated, edit.where, value):
            logger.info(f"Patcher → set {edit.where}")
        else:
            not_done.append(edit.where)
            logger.warning(f"Patcher → could not set {edit.where}; nothing was changed there")

    located = []
    for edit in [e for e in corrected.edits if e.action == "remove"]:
        found = _locate(updated, place_steps(edit.where))
        if found is not None:
            located.append((edit.where, found))
        else:
            not_done.append(edit.where)
            logger.warning(
                f"Patcher → declared a removal of {edit.where}, which the document "
                "does not have; nothing was removed"
            )
    for where, (parent, key) in sorted(
        located, key=lambda item: item[1][1] if isinstance(item[1][1], int) else -1,
        reverse=True,
    ):
        parent.pop(key)
        logger.info(f"Patcher → removed {where}")

    # No edit misassembles a composition (P41). Where the rules make a schema's
    # own keys the content of its single `object` member, a round that writes
    # them beside the oneOf/anyOf makes them bind every alternative; the check
    # that says so used to speak only in the next round, after the edit was in.
    # Such a schema keeps what it was before the edits.
    from openapi_generator.utils.composition_check import composition_check
    rules_bank = state.get("rules_bank") or {}
    misassembled_before = {p["where"] for p in composition_check(document, rules_bank)[0]}
    for problem in composition_check(updated, rules_bank)[0]:
        where = problem["where"]
        if where in misassembled_before or not where.startswith("components.schemas."):
            continue
        name = where[len("components.schemas."):]
        before = ((document.get("components") or {}).get("schemas") or {}).get(name)
        schemas = (updated.setdefault("components", {})).setdefault("schemas", {})
        if before is None:
            schemas.pop(name, None)
        else:
            schemas[name] = copy.deepcopy(before)
        logger.info(f"Patcher → edits to {where} undone: they misassembled its composition "
                    "(the schema's own keys beside the oneOf/anyOf)")

    # No edit removes a schema a rule of the bank defines (P47). The review once
    # took "nothing references it" for "invented" and asked for the removal;
    # such a schema is what the bank asks for, referenced or not.
    from openapi_generator.utils.reference_gaps import rule_schemas
    schemas_before = (document.get("components") or {}).get("schemas") or {}
    schemas_after = (updated.get("components") or {}).get("schemas") or {}
    for name in sorted(rule_schemas(rules_bank)):
        if name in schemas_before and name not in schemas_after:
            restored = (updated.setdefault("components", {})).setdefault("schemas", {})
            restored[name] = copy.deepcopy(schemas_before[name])
            logger.warning(f"Patcher → removal of components.schemas.{name} undone: a rule of "
                           "the bank defines this schema")

    # No edit renames an operation: the name was settled when the operation
    # was built, and a renaming round invites the next one to rename it back
    # (P41).
    from openapi_generator.utils.operation_ids import (
        operation_ids, restore_operation_ids, settle_operation_ids)
    for where, edited, name in restore_operation_ids(updated, operation_ids(document)):
        logger.info(f"Patcher → operationId at {where} kept as {name} (an edit made it {edited!r})")
    settle_operation_ids(updated)

    # No edit brings a known error of the bank back (P40).
    if state.get("known_errors"):
        from openapi_generator.utils.known_errors import apply_known_errors, record
        record(updated, apply_known_errors(updated, state["known_errors"]))

    # What an edit put where OpenAPI 3.0 does not allow it stays out of the
    # document and goes to the next review as a shape error.
    shape_errors = (
        check_paths_shape(updated.get("paths") or {})
        + check_components_shape(updated.get("components") or {})
    )
    for error in shape_errors:
        logger.warning(f"Patcher → shape error at {error['where']}: {error['problem']}")

    logger.info(
        f"Patcher → {len(corrected.edits) - len(not_done)} edit(s) applied for "
        f"{len(corrected.applied)} fix(es)"
        + (f", {len(not_done)} not applicable" if not_done else "")
        + (f", skipped {len(corrected.skipped)}" if corrected.skipped else "")
    )
    for skipped in corrected.skipped:
        logger.warning(f"Patcher → fix not applied: {skipped}")

    target = state.get("openapi_target_path") or ""
    out: Dict[str, Any] = {
        "final_openapi": updated,
        "op_iteration_count": iteration + 1,
        # Cleared so the next review starts from what the document now says.
        "validation_errors": [],
        "fragment_reflection": {},
        "shape_errors": (state.get("shape_errors") or []) + shape_errors,
    }
    if target:
        try:
            from openapi_generator.nodes.assembler import _write_final_yaml
            out["final_output_path"] = _write_final_yaml(updated, target, state.get("rules_bank"))
        except Exception as e:
            logger.error(f"Patcher → could not rewrite the YAML: {e}", exc_info=True)
    return out


def patcher_node(state: dict, llm=None, retriever=None) -> Dict[str, Any]:
    # Two modes. With fixes pending, the document is corrected by edits;
    # otherwise the next piece in the plan is written.
    if llm is None and (state.get("validation_errors") or state.get("operations_plan")):
        from openapi_generator.config.llm_config import get_llm
        llm = get_llm()
    if state.get("validation_errors"):
        return _apply_corrections(state, llm, retriever)

    plan = state.get("operations_plan") or []
    idx = state.get("current_op_idx", 0)
    if not (0 <= idx < len(plan)):
        logger.error(
            f"Patcher → current_op_idx={idx} out of bounds (plan size={len(plan)}); "
            "returning empty fragment"
        )
        return {
            "current_fragment": _empty_fragment({}),
            "op_iteration_count": state.get("op_iteration_count", 0) + 1,
        }
    return _build_piece(state, llm, retriever)

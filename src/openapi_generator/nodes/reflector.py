"""
Reflector — structural checks (no LLM) then two LLM passes over the document.

Runs after the Patcher has produced every piece and the Assembler has merged
them, and again after every correction round, so what it reads is the assembled
document rather than a fragment. It reads the document without the generator's
own record (x-ai-generation; utils.review_view).
It reports what is wrong; it neither rewrites the document nor prescribes fixes.
Turning its findings into instructions is the Validator's job — the account of
a problem is written by whoever noticed it, the fix by whoever answers for the
retry.

Three stages, each narrowing what the next has to think about:

  1. Structural checks, in code. Everything the OpenAPI specification settles on
     its own: a $ref either resolves or it does not, a path variable either has
     a parameter or it does not. These cost nothing and never vary, but they see
     shape rather than intent, so they produce CANDIDATES, not verdicts.

  2. First pass, part by part. Each operation and each schema against the rules
     behind it, with the candidates as context so the pass spends its attention
     on what a checker cannot see — whether the document says what the rules
     meant — instead of rediscovering broken references.

  3. Second pass, over the whole document, given everything found so far. It
     confirms or sets aside each problem raised, and looks for what no single
     part reveals: a rule nothing reflects, something invented, an inconsistency
     between operations. This is also where what to ADD and what to REMOVE is
     decided, since absence and excess are rarely visible from inside one part.

State reads : final_openapi, rules_bank, operations_plan, shape_errors
State writes: fragment_reflection — the confirmed problems, for the Validator,
                                    and the shape errors behind any of them
              shape_errors        — cleared: each is reviewed once
"""

import re
from typing import Any, Dict, Iterator, List, Optional, Tuple

import yaml

from openapi_generator.config import get_logger
from openapi_generator.utils.structured import invoke_structured
from openapi_generator.nodes.patcher import RULE_TYPE_GUIDE, _build_rules_block
from openapi_generator.schemas.rule_types import HTTP_METHODS
from openapi_generator.utils.bank_gaps import declared_gap_types, declared_incomplete_refs
from openapi_generator.utils.composition_check import composition_check, keyword_property_problems
from openapi_generator.utils.reference_gaps import invented_schemas, rule_schemas

logger = get_logger(__name__)

_HTTP_METHODS = HTTP_METHODS

# A local reference points inside this document; anything else names another
# file and cannot be resolved from here.
_LOCAL_REF = re.compile(r"^#/components/schemas/([A-Za-z0-9_.-]+)$")

# The schema named in a candidate's text, e.g. '#/components/schemas/Foo names ...'.
_LOCAL_REF_IN_TEXT = re.compile(r"#/components/schemas/([A-Za-z0-9_.-]+)")

# Path template variables, e.g. {id}.
_PATH_VARIABLE = re.compile(r"\{([^}]+)\}")


# ── Stage 1 — structural checks, no LLM ─────────────────────────────────────

def _walk(node: Any, at: str = "") -> Iterator[Tuple[str, Any]]:
    """Every node in the document, with its dotted path."""
    yield at, node
    if isinstance(node, dict):
        for key, value in node.items():
            yield from _walk(value, f"{at}.{key}" if at else str(key))
    elif isinstance(node, list):
        for i, value in enumerate(node):
            yield from _walk(value, f"{at}[{i}]")


def _operations(document: Dict[str, Any]) -> Iterator[Tuple[str, str, Dict[str, Any]]]:
    """Every (path, method, operation object) the document declares."""
    for path, item in (document.get("paths") or {}).items():
        if not isinstance(item, dict):
            continue
        for method, operation in item.items():
            if method.lower() in _HTTP_METHODS and isinstance(operation, dict):
                yield path, method, operation


def _structural_checks(document: Dict[str, Any]) -> List[Dict[str, str]]:
    """Problems the OpenAPI specification settles without interpretation.

    Candidates for the passes that follow, not conclusions: `_unreferenced`
    in particular flags something a specification does legitimately — declaring
    a public type no operation uses — and exists so the LLM can weigh it.
    """
    problems: List[Dict[str, str]] = []

    def add(where: str, problem: str) -> None:
        problems.append({"where": where, "problem": problem})

    schemas = (document.get("components") or {}).get("schemas") or {}
    referenced: set = set()

    for at, node in _walk(document):
        if not isinstance(node, dict):
            continue

        # A Reference Object carries $ref alone: OpenAPI 3.0 says "any
        # properties added SHALL be ignored", so a sibling is dead text.
        if "$ref" in node and len(node) > 1:
            siblings = ", ".join(sorted(k for k in node if k != "$ref"))
            add(at, f"$ref shares its object with {siblings}; OpenAPI 3.0 ignores "
                    "every key beside a $ref, so those are dropped when read")

        ref = node.get("$ref")
        if isinstance(ref, str):
            match = _LOCAL_REF.match(ref.strip().strip("'\""))
            if match:
                referenced.add(match.group(1))
                if match.group(1) not in schemas:
                    add(at, f"{ref} names a schema this document does not define")

        # A path parameter is required by definition.
        if node.get("in") == "path" and node.get("required") is not True:
            add(at, "a path parameter must be required: true")

        # required names must exist among the same object's properties; when
        # there are none at all they belong to a sibling composition member,
        # which this check cannot see.
        if isinstance(node.get("required"), list) and "properties" in node:
            declared = set(node.get("properties") or {})
            for name in node["required"]:
                if isinstance(name, str) and name not in declared:
                    add(f"{at}.required",
                        f"{name} is required but the object declares no such property")

    for name in sorted(set(schemas) - referenced):
        add(f"components.schemas.{name}",
            "nothing in the document references this schema")

    for path, item in (document.get("paths") or {}).items():
        if not isinstance(item, dict):
            continue
        variables = set(_PATH_VARIABLE.findall(path))
        shared = {
            p.get("name") for p in (item.get("parameters") or [])
            if isinstance(p, dict) and p.get("in") == "path"
        }
        for method, operation in item.items():
            if method.lower() not in _HTTP_METHODS or not isinstance(operation, dict):
                continue
            declared = shared | {
                p.get("name") for p in (operation.get("parameters") or [])
                if isinstance(p, dict) and p.get("in") == "path"
            }
            for name in sorted(variables - declared):
                add(f"paths.{path}.{method}",
                    f"the path declares {{{name}}} but the operation has no parameter for it")

    seen_ids: Dict[str, List[str]] = {}
    for path, method, operation in _operations(document):
        at = f"paths.{path}.{method}"
        if not (operation.get("responses") or {}):
            add(at, "the operation declares no responses, which OpenAPI requires")
        for code, response in (operation.get("responses") or {}).items():
            if (
                isinstance(response, dict)
                and "$ref" not in response
                and not str(response.get("description") or "").strip()
            ):
                add(f"{at}.responses.{code}",
                    "the response has no description, which OpenAPI requires")
        name = operation.get("operationId")
        if isinstance(name, str) and name:
            seen_ids.setdefault(name, []).append(at)

    for name, places in seen_ids.items():
        if len(places) > 1:
            for at in places:
                add(at, f"operationId {name!r} is used by more than one operation")

    # A composition inherits from the members before it, so a member restating
    # one of their properties is redundant at best, contradictory at worst.
    for name, schema in schemas.items():
        members = schema.get("allOf") if isinstance(schema, dict) else None
        if not isinstance(members, list):
            continue
        seen: Dict[str, int] = {}
        for i, member in enumerate(members):
            if not isinstance(member, dict):
                continue
            for prop in (member.get("properties") or {}):
                if prop in seen:
                    add(f"components.schemas.{name}.allOf[{i}].properties.{prop}",
                        f"{prop} is already declared by an earlier allOf member")
                else:
                    seen[prop] = i

    if problems:
        logger.info(f"Reflector → structural checks: {len(problems)} candidate(s)")
    return problems


# ── Rendering for the prompts ───────────────────────────────────────────────

def _format_problems(problems: List[Dict[str, Any]]) -> str:
    if not problems:
        return "(nothing found)"
    lines = []
    for p in problems:
        line = f"  - {p.get('where', '?')}: {p.get('problem', '?')}"
        if p.get("severity"):
            line += f" [{p['severity']}]"
        lines.append(line)
    return "\n".join(lines)


def _format_rules(
    rules: List[Dict[str, Any]],
    plan: List[Dict[str, Any]],
    gaps: Optional[Dict[int, Dict[str, Any]]] = None,
    known_errors: Optional[List[Dict[str, Any]]] = None,
) -> str:
    """The rules behind the document, grouped by the piece that received them.

    Rendered the way the Patcher renders them, `rule_text` included. Judging
    whether the document says what a rule meant takes the rule's own sentence:
    a mapping alone shows where a value landed, not what was being asked for,
    and a reviewer without the sentence ends up inventing a standard of its own.
    """
    if not plan:
        return "(no plan available)"
    from openapi_generator.utils.pieces import piece_label

    lines: List[str] = []
    for op in plan:
        lines.append(f"  {piece_label(op)}")
        rule_ids = [rid for rid in (op.get("source_rule_ids") or []) if 0 <= rid < len(rules)]
        block, _ = _build_rules_block(rules, rule_ids, gaps, known_errors)
        lines.extend(f"  {line}" for line in block.splitlines())
    return "\n".join(lines)


def document_rag_context(
    document: Dict[str, Any],
    rules: List[Dict[str, Any]],
    plan: List[Dict[str, Any]],
    retriever=None,
) -> Tuple[str, str]:
    """Retrieve what the document under review is about, from both collections.

    Judging a document takes the same two kinds of grounding the Patcher needed
    to write it: the OpenAPI specification, to say whether a construct is
    well-formed, and the 3GPP text, to say whether it means what the
    specification asked for. Neither is asked in the abstract — both queries
    are built from what this document actually contains, so the passages that
    come back are about the operations and types under review rather than about
    OpenAPI in general.

    Returns (3GPP context, OpenAPI reference), each empty when unavailable.
    """
    from openapi_generator.nodes.patcher import _openapi_reference_query

    operations = [f"{m.upper()} {p}" for p, m, _ in _operations(document)]
    schemas = sorted((document.get("components") or {}).get("schemas") or {})

    spec_context = ""
    if retriever is not None and (operations or schemas):
        query = " — ".join(operations[:4] + schemas[:4])
        try:
            spec_context = "\n\n---\n\n".join(retriever(query, k=6) or [])
        except Exception as e:
            logger.warning(f"Reflector → 3GPP RAG failed: {e}")

    reference = ""
    rule_ids = [rid for op in plan for rid in (op.get("source_rule_ids") or [])]
    try:
        from openapi_generator.tools.rag_tools import search_openapi_reference
        reference = search_openapi_reference(
            _openapi_reference_query(rules, rule_ids)
        ) or ""
    except Exception as e:
        logger.warning(f"Reflector → OpenAPI reference RAG failed: {e}")

    return spec_context, reference


def _operation_rule_ids(
    plan: List[Dict[str, Any]], op: Dict[str, Any], document: Dict[str, Any], count: int
) -> List[int]:
    """The rules behind an operation's part of the document.

    Each piece of the plan carries its own rules (P32), and the part reviewed
    for an operation also holds the parameters its path shares, its callbacks
    and the schemas it reaches: their pieces' rules come along, so each part
    is judged against the rules that made it.
    """
    path, method = op.get("path") or "", (op.get("method") or "").lower()
    reached = set(_schemas_reached_by(document, path, method))
    ids: List[int] = []
    for item in plan:
        kind = item.get("kind") or "operation"
        if (item is op
                or (kind == "path" and item.get("path") == path)
                or (kind == "callback" and item.get("path") == path
                    and (item.get("method") or "").lower() == method)
                or (kind == "schema" and item.get("name") in reached)):
            ids += [rid for rid in (item.get("source_rule_ids") or [])
                    if 0 <= rid < count and rid not in ids]
    return ids


def _schemas_reached_from(document: Dict[str, Any], names: List[str]) -> List[str]:
    """The schemas named and every schema they reach, following $ref transitively."""
    schemas = (document.get("components") or {}).get("schemas") or {}
    found: List[str] = []
    pending = list(names)
    while pending:
        name = pending.pop()
        if name in found or name not in schemas:
            continue
        found.append(name)
        pending.extend(n for _, node in _walk(schemas[name]) for n in [_local_ref_name(node)] if n)
    return found


_CITED_RULES = re.compile(r"\brules?\s*((?:\[?\d+\]?(?:\s*(?:,|and|&|or)\s*)?)+)", re.I)


def _cited_rule_ids(text: str) -> List[int]:
    """The rule numbers a text cites: "rule 31", "rules 4 and 5", "rule [14]"."""
    return [int(n) for group in _CITED_RULES.findall(text or "") for n in re.findall(r"\d+", group)]


_DOCUMENT_LEVEL = ("openapi", "info", "servers", "tags", "security", "externalDocs")


def rule_ids_for_places(
    plan: List[Dict[str, Any]], document: Dict[str, Any], places: List[str],
    cited: List[int], count: int,
) -> Tuple[List[int], List[str]]:
    """The rules behind the places a round of fixes touches (P41).

    The rules the Reflector's first pass gave the part each place belongs to,
    narrowed to what the place can touch:
      - a schema: its own rules and those of the schemas it reaches;
      - inside an operation's callback: the operation's rules, callbacks
        included, as the Reflector's part holds them;
      - elsewhere in an operation: its own rules, its path's, and those of the
        schemas it reaches outside its callbacks;
      - the path itself (its parameters): the path's rules;
      - the document's top level (servers, info...): no rule addresses it.
    Rules cited by number come along. A place that is no address at all is
    returned apart, so the caller can fall back to every rule.
    """
    paths = sorted((document.get("paths") or {}).keys(), key=len, reverse=True)
    ids: List[int] = []
    unplaced: List[str] = []

    def add(new: List[int]) -> None:
        ids.extend(i for i in new if 0 <= i < count and i not in ids)

    def schema_rules(names: List[str]) -> List[int]:
        reached = set(_schemas_reached_from(document, names)) | set(names)
        return [rid for item in plan if (item.get("kind") or "operation") == "schema"
                and item.get("name") in reached for rid in (item.get("source_rule_ids") or [])]

    def path_rules(path: str) -> List[int]:
        return [rid for item in plan if item.get("kind") == "path" and item.get("path") == path
                for rid in (item.get("source_rule_ids") or [])]

    for raw in places:
        # A place may name more than one address ("paths.a.put.x and paths.a.patch.x").
        tokens = [t.strip(" '\",;()") for t in (raw or "").split()]
        addresses = [a for a in tokens if a.startswith(("paths.", "components."))]
        placed = False
        if not addresses and tokens and tokens[0].split(".")[0] in _DOCUMENT_LEVEL:
            placed = True          # no rule addresses the top level
        for where in addresses:
            if where.startswith("components.schemas."):
                name = where[len("components.schemas."):].split(".")[0].split("[")[0]
                add(schema_rules([name]))
                placed = True
                continue
            path = next((p for p in paths if where == f"paths.{p}"
                         or where.startswith(f"paths.{p}.")), None)
            if path is None:
                continue
            rest = where[len(f"paths.{path}"):].lstrip(".")
            method = rest.split(".")[0].lower() if rest else ""
            op = next((o for o in plan if (o.get("kind") or "operation") == "operation"
                       and o.get("path") == path
                       and (o.get("method") or "").lower() == method), None)
            if method in _HTTP_METHODS and op is not None:
                if rest.split(".")[1:2] == ["callbacks"]:
                    add(_operation_rule_ids(plan, op, document, count))
                else:
                    operation = dict(((document.get("paths") or {}).get(path) or {})
                                     .get(method) or {})
                    operation.pop("callbacks", None)
                    reached = [n for _, node in _walk(operation)
                               for n in [_local_ref_name(node)] if n]
                    add(list(op.get("source_rule_ids") or []))
                    add(path_rules(path))
                    add(schema_rules(reached))
                placed = True
                continue
            own = path_rules(path)
            if own:
                add(own)
            else:
                for item in plan:
                    if (item.get("kind") or "operation") == "operation" and item.get("path") == path:
                        add(_operation_rule_ids(plan, item, document, count))
            placed = True
        if not placed:
            unplaced.append(raw)
    add(cited)
    return sorted(ids), unplaced


def rules_for_places(state: Dict[str, Any], document: Dict[str, Any], places: List[str],
                     texts: List[str], extra_ids: List[int], node: str) -> Tuple[str, str]:
    """The rules block and the guide to their types, for the places a round touches.

    Used by the Validator and by the Patcher's correction, so both read the
    rules the Reflector read for the same parts. When a place belongs to no
    piece of the plan, every rule of the plan goes, as before (P41).
    """
    from openapi_generator.schemas.rule_types import format_for_prompt
    rules_bank = state.get("rules_bank") or {}
    rules = rules_bank.get("rules") or []
    plan = state.get("operations_plan") or []
    cited = [i for text in texts for i in _cited_rule_ids(text)] + list(extra_ids or [])
    ids, unplaced = rule_ids_for_places(plan, document, places, cited, len(rules))
    if unplaced:
        every = sorted({rid for op in plan for rid in (op.get("source_rule_ids") or [])})
        logger.info(f"{node} → {len(unplaced)} place(s) belong to no piece "
                    f"({unplaced[:3]}); every rule of the plan goes")
        ids = sorted(set(ids) | set(every))
    logger.info(f"{node} → {len(ids)} of {len(rules)} rule(s) for {len(places)} place(s)")
    logger.debug(f"{node} → rules {ids}")
    block, _ = _build_rules_block(rules, ids, declared_incomplete_refs(rules_bank),
                                  state.get("known_errors"))
    types = sorted({rules[i].get("rule_type") for i in ids if 0 <= i < len(rules)} - {None})
    return block, format_for_prompt(types)


def _schemas_reached_by(document: Dict[str, Any], path: str, method: str) -> List[str]:
    """Names of the schemas an operation reaches, following $ref transitively."""
    operation = ((document.get("paths") or {}).get(path) or {}).get(method)
    if operation is None:
        return []
    schemas = (document.get("components") or {}).get("schemas") or {}
    found: List[str] = []
    # The path's parameters belong to the operation too: it inherits them.
    path_parameters = ((document.get("paths") or {}).get(path) or {}).get("parameters") or []
    pending = [name for _, node in _walk({"op": operation, "parameters": path_parameters})
               for name in [_local_ref_name(node)] if name]
    while pending:
        name = pending.pop()
        if name in found or name not in schemas:
            continue
        found.append(name)
        pending.extend(
            n for _, node in _walk(schemas[name])
            for n in [_local_ref_name(node)] if n
        )
    return found


def _slice_for(document: Dict[str, Any], path: str, method: str) -> str:
    """The part of the assembled document one operation accounts for, as YAML.

    Cut from the document rather than taken from the fragment the Patcher
    returned: the Assembler merges, and a merge can change what ends up there —
    a schema name already taken keeps its first definition. What matters is
    what the document now says, which is also what makes the layout worth
    showing, since the text here is the text that was written out.

    Schemas reachable from the operation come along, so a $ref can be followed
    to what it names.
    """
    operation = ((document.get("paths") or {}).get(path) or {}).get(method)
    if operation is None:
        return "(this operation is not in the document)"

    schemas = (document.get("components") or {}).get("schemas") or {}
    wanted = _schemas_reached_by(document, path, method)

    # The path's own parameters come along: the operation inherits them, and
    # without them a path parameter looks undeclared (P41).
    item = (document.get("paths") or {}).get(path) or {}
    holder: Dict[str, Any] = {}
    if item.get("parameters"):
        holder["parameters"] = item["parameters"]
    holder[method] = operation
    part: Dict[str, Any] = {"paths": {path: holder}}
    if wanted:
        part["components"] = {"schemas": {n: schemas[n] for n in sorted(wanted)}}
    try:
        return yaml.dump(part, sort_keys=False, allow_unicode=True, default_flow_style=False)
    except Exception as e:
        logger.warning(f"Reflector → could not serialise {method} {path}: {e}")
        return "(this operation could not be serialised)"


def _local_ref_name(node: Any) -> Optional[str]:
    """The schema a node's $ref names, when it points inside this document."""
    if isinstance(node, dict) and isinstance(node.get("$ref"), str):
        match = _LOCAL_REF.match(node["$ref"].strip().strip("'\""))
        if match:
            return match.group(1)
    return None


def _unreviewed_yaml(
    document: Dict[str, Any], covered: set, reviewed_ops: List[Tuple[str, str]]
) -> str:
    """Whatever the per-operation passes did not reach.

    The passes before this one are driven by the plan: one slice per operation
    the Planner listed. Anything the plan does not name is therefore invisible
    to them — and being invisible is exactly the condition of the defects worth
    finding. A key sitting under `paths` that is not a path, an operation the
    document grew that no plan entry claims, a schema nothing references: none
    of them belong to an operation, so none of them would ever be looked at.

    Nothing is exempt from review by omission. What no slice covered is
    gathered here and reviewed like any other part — the reviewer decides
    whether it is a defect, as it does everywhere else.
    """
    left: Dict[str, Any] = {}

    paths = document.get("paths") or {}
    claimed = {(p, m) for p, m in reviewed_ops}
    leftover_paths: Dict[str, Any] = {}
    for key, item in paths.items():
        # A Path Item key begins with "/" — OpenAPI 3.0 says so. A key that
        # does not is something else that ended up here, and the reviewer is
        # the one to say what.
        if not str(key).startswith("/"):
            leftover_paths[key] = item
            continue
        if not isinstance(item, dict):
            leftover_paths[key] = item
            continue
        rest = {
            method: body
            for method, body in item.items()
            if (key, str(method).lower()) not in claimed
            and str(method).lower() in _HTTP_METHODS
        }
        if rest:
            leftover_paths[key] = rest
    if leftover_paths:
        left["paths"] = leftover_paths

    schemas = (document.get("components") or {}).get("schemas") or {}
    orphans = {n: s for n, s in schemas.items() if n not in covered}
    if orphans:
        left["components"] = {"schemas": orphans}

    if not left:
        return ""
    try:
        return yaml.dump(left, sort_keys=False, allow_unicode=True,
                         default_flow_style=False)
    except Exception:
        return ""


def _document_yaml(document: Dict[str, Any]) -> str:
    """The whole document, as the second pass has to see it.

    Not truncated. This pass exists to judge the document as a whole — to
    catch what reviewing one operation at a time cannot — and a review of the
    first N characters is not that. Cutting the tail would silently exempt
    whatever sits at the end from ever being reviewed, and the reviewer would
    report finding nothing wrong there, which is worse than reporting that it
    could not look.
    """
    from openapi_generator.utils.review_view import review_view
    try:
        return yaml.safe_dump(review_view(document), sort_keys=False, allow_unicode=True)
    except Exception as e:
        logger.warning(f"Reflector → could not serialise the document: {e}")
        return "(the document could not be serialised)"


# ── Node ────────────────────────────────────────────────────────────────────

def _shape_candidates(shape_errors: List[Dict[str, Any]]) -> List[Dict[str, str]]:
    """Shape errors as structural candidates, the removed content shown in full.

    The content never reached the document, so without it here the review
    would have no way to know something was taken out — nor to tell a schema
    that is now missing from residue that needed nothing.
    """
    candidates = []
    for error in shape_errors:
        try:
            content = yaml.safe_dump(error.get("content"), sort_keys=False,
                                     allow_unicode=True).rstrip()
        except Exception:
            content = repr(error.get("content"))
        candidates.append({
            "where": error.get("where", "?"),
            "problem": (
                "CONTENT KEPT OUT OF THE DOCUMENT — " + error.get("problem", "?")
                + ". It was removed before merging, so the document does not hold "
                "it. What was there:\n" + content
            ),
        })
    return candidates


_SERIALISATION = {
    "style": re.compile(r"\bstyle:\s*([A-Za-z]+)"),
    "explode": re.compile(r"\bexplode:\s*(true|false)\b", re.IGNORECASE),
}
# OpenAPI 3.0 Parameter Object: the style a parameter has when none is written,
# by location. explode then defaults to true for 'form' and false otherwise.
_DEFAULT_STYLE = {"query": "form", "cookie": "form", "path": "simple", "header": "simple"}
_PARAMETER_FIELD = re.compile(r"parameters\[in=([^,\]]+),\s*name=([^\]]+)\]")


def _serialisation_checks(
    document: Dict[str, Any], rules: List[Dict[str, Any]]
) -> List[Dict[str, str]]:
    """A parameter whose rule states style/explode and whose declaration differs.

    The rules bank writes a parameter's serialisation into the rule's value when
    the specification states it ('array of string; style: form; explode:
    false'); the document must carry it on the Parameter Object. It decides how
    a client puts the value on the wire — 'a,b' or 'x=a&x=b' — so a declaration
    that means something else is a different contract, and a check in code can
    see it. What the declaration MEANS is compared, not what it spells out: an
    omitted field takes the OpenAPI default, and omitting a default the rule
    states is the same contract, so it is not reported.
    A parameter the document does not declare is left to the review: that is a
    rule not applied, not a serialisation that differs.
    """
    problems: List[Dict[str, str]] = []
    paths = document.get("paths") or {}
    for index, rule in enumerate(rules):
        if rule.get("rule_type") not in ("query_parameter", "path_parameter"):
            continue
        mapping = rule.get("openapi_mapping") or {}
        value = str(mapping.get("openapi_value") or "")
        stated = {k: m.group(1).lower() if k == "explode" else m.group(1)
                  for k, pattern in _SERIALISATION.items() for m in [pattern.search(value)] if m}
        field = _PARAMETER_FIELD.search(str(mapping.get("openapi_field") or ""))
        obj = str(mapping.get("openapi_object") or "")
        if not stated or not field or not obj.startswith("paths."):
            continue
        location, name = field.group(1).strip(), field.group(2).strip()
        target = re.match(rf"^(.+?)\.({'|'.join(_HTTP_METHODS)})$", obj[len("paths."):])
        path, method = (target.group(1), target.group(2)) if target else (obj[len("paths."):], None)
        holder = (paths.get(path) or {})
        holder = holder.get(method) if method else holder
        if not isinstance(holder, dict):
            continue
        at = f"paths.{path}" + (f".{method}" if method else "")
        for i, param in enumerate(holder.get("parameters") or []):
            if not (isinstance(param, dict) and param.get("name") == name
                    and param.get("in") == location):
                continue
            # What the declaration means, written or not: an omitted field takes
            # the OpenAPI default, so omitting a default is the same contract.
            style = param.get("style") or _DEFAULT_STYLE.get(location, "")
            explode = (str(param["explode"]).lower() if "explode" in param
                       else ("true" if style == "form" else "false"))
            effective = {"style": style, "explode": explode}
            differs = {k: v for k, v in stated.items() if effective[k] != v}
            if differs:
                def shown(k: str) -> str:
                    if k in param:
                        return f"{k}: {effective[k]}"
                    return f"{k}: {effective[k]} (not written; the OpenAPI default)"
                problems.append({"where": f"{at}.parameters[{i}]", "problem": (
                    "SERIALISATION DIFFERS FROM ITS RULE — nothing was changed. "
                    f"Rule [{index}] states "
                    + ", ".join(f"{k}: {v}" for k, v in stated.items())
                    + f" for parameter {name!r}; the declaration means "
                    + ", ".join(shown(k) for k in differs)
                )})
    return problems


def _as_declared_gaps(
    problems: List[Dict[str, str]], rules_bank: Dict[str, Any]
) -> List[Dict[str, str]]:
    """Say so when a $ref with no target is a gap the rules bank declared.

    "Names a schema this document does not define" reads as something to add,
    and the review would ask for a definition nobody specified. When the bank
    declared that reference incomplete, the candidate says that instead: the
    reference stays, and nothing is to be defined here.
    """
    by_type = declared_gap_types(rules_bank)
    if not by_type:
        return problems
    out = []
    for p in problems:
        match = _LOCAL_REF_IN_TEXT.search(p["problem"])
        name = match.group(1) if match else None
        if name in by_type and "does not define" in p["problem"]:
            p = {**p, "problem": (
                f"{p['problem']} — a DECLARED GAP: the rules bank could not establish "
                f"whether {name} is defined in this document or imported (rules "
                f"{by_type[name]}). Leave the reference as written; do not define "
                f"{name} here."
            )}
        out.append(p)
    return out


def _as_rule_gaps(
    problems: List[Dict[str, str]],
    rules_bank: Dict[str, Any],
    legacy: Optional[Dict[str, Any]] = None,
) -> List[Dict[str, str]]:
    """Say so when a $ref with no target names a type no rule defines (P7).

    The generator defines a schema only when a rule targets it. A type the rules
    reference and none defines is imported from another document or missing
    from the bank, and defining it here would invent it; so the candidate says
    to leave the reference as written. A type some rule defines keeps the plain
    candidate: that schema was lost, and the review should bring it back.
    Gaps the bank declared are already marked (_as_declared_gaps).
    """
    allowed = rule_schemas(rules_bank) | set(
        ((legacy or {}).get("components") or {}).get("schemas") or {})
    out = []
    for p in problems:
        match = _LOCAL_REF_IN_TEXT.search(p["problem"])
        name = match.group(1) if match else None
        if (name and name not in allowed and "does not define" in p["problem"]
                and "DECLARED GAP" not in p["problem"]):
            p = {**p, "problem": (
                f"{p['problem']} — NO RULE DEFINES IT: no rule of the rules bank defines "
                f"{name}, so it is imported from another document or missing from the "
                f"bank. Leave the reference as written; do not define {name} here."
            )}
        out.append(p)
    return out


_UNREFERENCED = "nothing in the document references this schema"


def _without_unreferenced_rule_schemas(
    problems: List[Dict[str, str]],
    rules_bank: Dict[str, Any],
) -> List[Dict[str, str]]:
    """Drop "nothing references this schema" for a schema some rule defines (P47).

    A rule defining a schema is satisfied by the schema being defined, whether
    or not anything references it (the prompt says so, and the official
    documents declare such public types). For those schemas the candidate can
    lead to no valid fix, only to a removal of what the bank asks for. A schema
    no rule defines is still reported, as invented, by its own check.
    """
    from openapi_generator.utils.reference_gaps import rule_schemas

    defined = rule_schemas(rules_bank)
    kept = []
    for p in problems:
        where = p.get("where", "")
        name = where[len("components.schemas."):] if where.startswith("components.schemas.") else ""
        if p.get("problem") == _UNREFERENCED and name in defined:
            logger.debug(f"Reflector → structural candidate at {where} dropped: a rule defines "
                         f"this schema, and an unreferenced schema a rule defines is not a problem")
            continue
        kept.append(p)
    return kept


def _invented_schema_candidates(
    document: Dict[str, Any],
    rules_bank: Dict[str, Any],
    legacy: Optional[Dict[str, Any]] = None,
) -> List[Dict[str, str]]:
    """A schema the document defines with no rule behind it (P7, P3).

    Written by a model, not by a rule: typically an empty `type: object` for an
    imported type, which accepts anything and makes every $ref resolve. Removing
    it leaves the reference without a target, which is then reported, not filled.
    """
    return [{
        "where": f"components.schemas.{name}",
        "problem": (
            f"SCHEMA WITHOUT A RULE — no rule of the rules bank defines {name} and the "
            f"legacy document does not have it: this definition was invented here. "
            f"Remove it; a reference to {name} then stays without a target, as intended."
        ),
    } for name in invented_schemas(document, rules_bank, legacy)]


def _validity_candidates(document: Dict[str, Any]) -> List[Dict[str, str]]:
    """OpenAPI 3.0 validity problems of the document as published.

    The same checks openapi_analysis runs as its layer 2. A broken local
    reference to a schema is left out: _structural_checks already reports it,
    with the schema's name.
    """
    from openapi_generator.nodes.assembler import published_view
    from openapi_generator.utils.openapi_validity import validity_problems

    try:
        problems = validity_problems(published_view(document))
    except Exception as e:  # a check that cannot run must not stop the review
        logger.warning(f"Reflector → OpenAPI validity check failed: {e}")
        return []
    return [p for p in problems if "'#/components/schemas/" not in p["problem"]]


def _log_issues(stage: str, issues: List[Dict[str, Any]]) -> None:
    """Each issue a pass found, in full, at DEBUG: the counts at INFO say how
    many, and only the text says why a round asked for what it did (P41)."""
    for issue in issues:
        logger.debug(f"Reflector → {stage}: [{issue.get('severity', '')}] "
                     f"{issue.get('where', '')}: {issue.get('problem', '')}")


def _without_known_errors(problems: List[Dict[str, Any]], entries: List[Dict[str, Any]],
                         stage: str) -> List[Dict[str, Any]]:
    """The problems, less those at a place a known error of the bank corrects.

    The entry holds the decision, with its evidence (P40); a problem raised
    there would only ask the Validator for a fix it drops anyway, and keep the
    round from ending clean (P41).
    """
    from openapi_generator.utils.known_errors import corrects
    from openapi_generator.utils.review_view import is_generator_record
    kept = []
    for problem in problems:
        if is_generator_record(problem.get("where") or ""):
            logger.info(f"Reflector → {stage} problem at {problem.get('where')} dropped: "
                        "the generator's record is not reviewed")
            continue
        entry = corrects(entries or [], problem.get("where") or "")
        if entry:
            logger.info(f"Reflector → {stage} problem at {problem.get('where')} dropped: "
                        f"known error {entry} corrects it")
        else:
            kept.append(problem)
    return kept


def reflector_node(state: dict, llm=None, retriever=None) -> Dict[str, Any]:
    document = state.get("final_openapi") or {}
    shape_errors = state.get("shape_errors") or []
    if not (document.get("paths") or document.get("components") or shape_errors):
        logger.info("Reflector → nothing generated yet; skipping")
        return {"fragment_reflection": {"problems": [], "summary": ""}}

    # Shape errors are reviewed once: they are handed on to the Validator in
    # fragment_reflection and cleared from the state.
    validity = _validity_candidates(document)
    if validity:
        logger.info(f"Reflector → the document is not valid OpenAPI 3.0: "
                    f"{len(validity)} problem(s)")
    rules_bank = state.get("rules_bank") or {}
    legacy = state.get("legacy_openapi")
    structural = (_as_rule_gaps(_as_declared_gaps(
                      _without_unreferenced_rule_schemas(_structural_checks(document), rules_bank),
                      rules_bank), rules_bank, legacy)
                  + _invented_schema_candidates(document, rules_bank, legacy)
                  + composition_check(document, rules_bank)[0]
                  + keyword_property_problems(document, rules_bank)
                  + _serialisation_checks(document, rules_bank.get("rules") or [])
                  + validity + _shape_candidates(shape_errors))
    known = state.get("known_errors") or []
    structural = _without_known_errors(structural, known, "structural")
    _log_issues("structural check", structural)
    if shape_errors:
        logger.info(f"Reflector → {len(shape_errors)} shape error(s) to weigh")

    if llm is None:
        from openapi_generator.config.llm_config import get_llm
        llm = get_llm()

    from openapi_generator.prompts.reflector_prompts import (
        reflector_document_prompt,
        reflector_parts_prompt,
    )
    from openapi_generator.schemas.operation import ReflectorReview

    rules = (state.get("rules_bank") or {}).get("rules") or []
    plan = state.get("operations_plan") or []
    document_yaml = _document_yaml(document)
    gaps = declared_incomplete_refs(state.get("rules_bank") or {})
    rules_block = _format_rules(rules, plan, gaps, state.get("known_errors"))

    # This specification from its own collection, the others from the corpus
    # without it (P31); a plugged retriever, without this spec's annex (P24).
    from openapi_generator.rag.retriever import node_retriever
    retriever = node_retriever(state, retriever)
    spec_context, reference = document_rag_context(document, rules, plan, retriever)

    # ── Stage 2 — one pass per operation ────────────────────────────────
    # Reviewing the document a part at a time is what keeps each part next to
    # the rules that produced it. Read whole, the correspondence is lost and
    # sound parts start to look wrong against a standard nobody set.
    first: List[Dict[str, Any]] = []
    op_context = state.get("op_context") or {}
    chain = reflector_parts_prompt | llm.with_structured_output(
        ReflectorReview, method="function_calling"
    )

    covered: set = set()
    cleared: List[str] = []
    reviewed_ops: List[Tuple[str, str]] = []
    for op in plan:
        path, method = op.get("path") or "", (op.get("method") or "").lower()
        if (op.get("kind") or "operation") != "operation" or not path or not method:
            continue
        part = _slice_for(document, path, method)
        covered.update(_schemas_reached_by(document, path, method))
        reviewed_ops.append((path, method))

        rule_ids = _operation_rule_ids(plan, op, document, len(rules))
        op_rules, _ = _build_rules_block(rules, rule_ids, gaps, state.get("known_errors"))
        # The context the Patcher retrieved to write this operation; judging it
        # against anything else invites disagreement over nothing.
        kept = op_context.get(f"{method} {path}") or {}

        try:
            review: ReflectorReview = invoke_structured(chain, {
                "operation": f"{method.upper()} {path}",
                "document_yaml": part,
                "rules_by_operation": op_rules,
                "rule_type_guide": RULE_TYPE_GUIDE,
                "structural_report": _format_problems(
                    [p for p in structural if path in p["where"] or not p["where"].startswith("paths")]
                ),
                "rag_context": kept.get("rag_context") or spec_context or "(no 3GPP context)",
                "openapi_reference": kept.get("openapi_reference") or reference
                or "(no OpenAPI reference)",
            }, "Reflector first pass")
            found = [issue.model_dump() for issue in review.issues]
            _log_issues(f"{method.upper()} {path}", found)
            first.extend(found)
            if not found:
                cleared.append(f"{method.upper()} {path}")
            logger.info(
                f"Reflector → {method.upper()} {path}: "
                + (f"{len(found)} issue(s)" if found else "nothing to report")
            )
        except Exception as e:
            logger.error(f"Reflector → pass over {method} {path} failed: {e}", exc_info=True)

    unreviewed = _unreviewed_yaml(document, covered, reviewed_ops)
    if unreviewed:
        try:
            review = invoke_structured(chain, {
                "operation": "parts of the document no operation pass covered",
                "document_yaml": unreviewed,
                "rules_by_operation": rules_block,
                "rule_type_guide": RULE_TYPE_GUIDE,
                # Everything the walk found outside the operations reviewed
                # above: this pass is what stands between those findings and
                # never being read.
                "structural_report": _format_problems([
                    p for p in structural
                    if not any(
                        p["where"].startswith(f"paths.{path}") for path, _ in reviewed_ops
                    )
                ]),
                "rag_context": spec_context or "(no 3GPP context)",
                "openapi_reference": reference or "(no OpenAPI reference)",
            }, "Reflector uncovered pass")
            found = [issue.model_dump() for issue in review.issues]
            _log_issues("parts no operation covered", found)
            first.extend(found)
            logger.info(
                f"Reflector → parts no operation covered: "
                + (f"{len(found)} issue(s)" if found else "nothing to report")
            )
        except Exception as e:
            logger.error(f"Reflector → pass over uncovered parts failed: {e}", exc_info=True)

    first = _without_known_errors(first, known, "first-pass")
    logger.info(f"Reflector → first pass over {len(plan)} operation(s): {len(first)} issue(s)")

    # ── Stage 3 — the document as a whole ───────────────────────────────
    try:
        chain = reflector_document_prompt | llm.with_structured_output(
            ReflectorReview, method="function_calling"
        )
        final: ReflectorReview = invoke_structured(chain, {
            "document_yaml": document_yaml,
            "rules_by_operation": rules_block,
            "rule_type_guide": RULE_TYPE_GUIDE,
            "structural_report": _format_problems(structural),
            "first_pass_report": _format_problems(first),
            "cleared_parts": "\n".join(f"  - {p}" for p in cleared) or "(none)",
            "rag_context": spec_context or "(no 3GPP context)",
            "openapi_reference": reference or "(no OpenAPI reference)",
        }, "Reflector second pass")
    except Exception as e:
        logger.error(f"Reflector → second pass failed: {e}", exc_info=True)
        # Without the confirming pass, the unweighed findings are all there is.
        return {
            "fragment_reflection": {
                "problems": structural + first,
                "summary": "the confirming pass did not run; findings are unweighed",
                "confirmed": False,
                "shape_errors": shape_errors,
            },
            "shape_errors": [],
        }

    confirmed = [issue.model_dump() for issue in final.issues]
    _log_issues("second pass", confirmed)
    problems = _without_known_errors(confirmed, known, "confirmed")
    errors = sum(1 for p in problems if p.get("severity") == "error")
    logger.info(
        f"Reflector → confirmed {len(problems)} problem(s) "
        f"({errors} error, {len(problems) - errors} warning) from "
        f"{len(structural)} structural + {len(first)} first-pass candidate(s)"
    )

    return {
        "fragment_reflection": {
            "problems": problems,
            "unapplied_rule_ids": final.unapplied_rule_ids,
            "ungrounded": final.ungrounded,
            "summary": final.summary,
            "confirmed": True,
            "shape_errors": shape_errors,
        },
        "shape_errors": [],
    }

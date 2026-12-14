"""
Assembler — deterministic, no LLM.

Runs once per piece (an operation, a schema, a callback, ...; PROBLEMS P32),
directly after the Patcher: it merges the fragment
just produced into the accumulated document, writes the document out, and
advances the loop. Review comes afterwards, over the assembled whole, so what
the Reflector and the Validator read is a real document rather than a fragment.

Writing on every pass is deliberate, and mirrors how openapi_rulesbank's
Builder saves its bank after each section: the document grows on disk as it is
built, so a failure partway through costs the operations still to come rather
than the ones already done.

Responsibilities per call:
  1. Deep-merge:
       final_openapi['paths']      ← current_fragment['paths']
       final_openapi['components'] ← current_fragment['components']
     A schema or security scheme piece replaces the definition at its name (it
     was written on top of it); otherwise existing schemas under
     components.schemas are preserved on name collision and the conflict is
     logged.
     An operation planned as 'discard' is removed from the document instead.
     Before merging, the shape check (utils.document_shape) keeps out what sits
     where OpenAPI 3.0 does not allow it, and records it in `shape_errors`.
  2. Write the document to openapi_target_path, reporting the path back via
     `final_output_path`.
  3. Track what was merged in `validated_fragments_by_op`.
  4. Advance the loop: current_op_idx += 1, op_iteration_count = 0, and clear
     the per-operation scratch fields.

State reads:
    current_fragment          — fragment to merge (path+method+paths+components)
    final_openapi             — accumulator (seeded by Loader)
    current_op_idx            — index of the operation just processed
    operations_plan           — the plan being worked through
    openapi_target_path       — destination for the YAML
    validated_fragments_by_op — accumulator of merged fragments

State writes (return dict):
    final_openapi             — updated accumulator
    final_output_path         — path written
    current_op_idx            — advanced by 1
    op_iteration_count        — reset to 0
    current_fragment          — cleared
    validated_fragments_by_op — updated with the just-merged fragment
    shape_errors              — what the shape check kept out, appended
"""

import copy
import re
from pathlib import Path
from typing import Any, Dict, List, Optional

import yaml

from openapi_generator.config import get_logger
from openapi_generator.utils.document_shape import check_components_shape, check_paths_shape
from openapi_generator.utils.pieces import piece_label

logger = get_logger(__name__)


def _deep_merge(dst: Dict[str, Any], src: Dict[str, Any], path: str = "") -> None:
    """Recursively merge `src` into `dst` in-place.

    Dict + dict → recurse. Anything else → src wins, except under
    `components.schemas`: when both sides have the same schema name, keep
    the destination (legacy / earlier fragment wins) and log the conflict.
    """
    for key, src_val in src.items():
        if key not in dst:
            dst[key] = src_val
            continue
        dst_val = dst[key]
        here = f"{path}.{key}" if path else key

        # Conflict on a schema name → keep existing, log.
        if here.startswith("components.schemas.") and here.count(".") == 2:
            logger.warning(
                f"Schema conflict at {here}: keeping existing definition, "
                "discarding new one from this fragment."
            )
            continue

        if isinstance(dst_val, dict) and isinstance(src_val, dict):
            _deep_merge(dst_val, src_val, here)
        else:
            dst[key] = src_val



_GENERATOR_KEY = "x-ai-generation:"
_HEADING = "# AI generation information — how this document was produced"
_SEPARATOR = "# " + "-" * 70


class _IndentedDumper(yaml.SafeDumper):
    """Indent list items under the key that owns them.

    PyYAML writes a sequence flush with its parent key, which reads as though
    the item sat at the parent's level. Published OpenAPI documents indent it,
    so generated files match what a reader is used to.
    """

    def increase_indent(self, flow=False, indentless=False):
        return super().increase_indent(flow, False)


class _StatusCode(str):
    """A key of a Responses Object that is a status code or a range."""


_IndentedDumper.add_representer(
    _StatusCode,
    lambda dumper, key: dumper.represent_scalar("tag:yaml.org,2002:str", str(key), style="'"),
)

_STATUS_CODE = re.compile(r"[1-5](?:[0-9]{2}|XX)")


def _quoted_status_codes(node: Any, under_responses: bool = False,
                         is_components: bool = False) -> Any:
    """Return a copy of `node` whose status-code keys are written quoted.

    OpenAPI asks for status codes in quotes, for compatibility between JSON and
    YAML, and the published 3GPP documents write them so ('200', '204'). PyYAML
    already quotes '200' (it would read back as a number) but not '4XX', so the
    writer quotes every code and range under `responses` alike; `default` stays
    bare, as in those documents. Quoting is how the file is written, never
    something an edit decides (PROBLEMS P36). The state keeps the plain keys.
    `components.responses` holds names, not codes, and is left as it is.
    """
    if isinstance(node, dict):
        copied = {}
        for key, value in node.items():
            if under_responses and _STATUS_CODE.fullmatch(str(key)):
                key = _StatusCode(str(key))
            copied[key] = _quoted_status_codes(
                value,
                under_responses=key == "responses" and not is_components,
                is_components=key == "components" and not under_responses,
            )
        return copied
    if isinstance(node, list):
        return [_quoted_status_codes(item) for item in node]
    return node


def _rule_after_generator_block(text: str) -> str:
    """Head and close the generation block with comments.

    The document opens with how it was produced and continues with the OpenAPI
    proper. Read as one list the two run together, so the block is announced by
    a heading and closed by a rule where the next top-level key begins — after
    which the file reads exactly like a hand-written OpenAPI document.
    """
    lines = text.splitlines()
    try:
        start = next(i for i, line in enumerate(lines) if line.startswith(_GENERATOR_KEY))
    except StopIteration:
        return text

    # A top-level key is written flush left, so the block ends at the first
    # such line after it.
    for i in range(start + 1, len(lines)):
        line = lines[i]
        if line.strip() and not line.startswith((" ", "-")):
            lines.insert(i, _SEPARATOR)
            break
    lines.insert(start, _HEADING)
    return "\n".join(lines) + "\n"


def published_view(final_openapi: Dict[str, Any]) -> Dict[str, Any]:
    """The document as it is written out: the top-level blocks nothing filled are left out.

    The Loader reserves the optional top-level blocks so the document comes out
    in canonical order; the ones nothing filled are dropped rather than
    published empty. Whatever judges the document — the validity check
    included — must look at this view: an empty `externalDocs` reserved in the
    state is invalid OpenAPI, and is never published.
    """
    return {
        key: value
        for key, value in final_openapi.items()
        if value or key in ("openapi", "info", "paths")
    }


def usage_summary() -> str:
    """What the run has spent so far, as one line; empty before the first call."""
    from openapi_generator.config.llm_config import usage_tracker
    from openapi_generator.config.settings import runtime_seconds
    usage = usage_tracker.as_dict()
    if not usage["llm_calls"]:
        return ""
    return (
        f"{runtime_seconds():.0f}s in, "
        f"{usage['llm_calls']} call(s), "
        f"{usage['total_tokens']:,} tokens "
        f"({usage['prompt_tokens']:,} prompt / "
        f"{usage['completion_tokens']:,} completion"
        + (f", {usage['reasoning_tokens']:,} reasoning" if usage["reasoning_tokens"] else "")
        + (f", {usage['cached_prompt_tokens']:,} cached" if usage["cached_prompt_tokens"] else "")
        + ")"
        + (f" — US$ {usage['cost_usd']:.4f}" if usage["cost_usd"] else "")
    )


def _write_final_yaml(
    final_openapi: Dict[str, Any],
    target_path: str,
    rules_bank: Optional[Dict[str, Any]] = None,
    writer: str = "Assembler",
) -> str:
    """Write the final OpenAPI document to disk. Returns the absolute path.

    Every local `$ref` the document leaves without a target is listed in the
    generation block (`unresolved-references`), saying whether a rule defines
    the type (lost on the way) or none does (left undefined by design, P7):
    the generator never invents a definition, so the gap has to be stated.
    A composed schema whose rules cannot say which inline member each property
    belongs to is listed too (`ambiguous-compositions`, P29).
    """
    p = Path(target_path).resolve()
    p.parent.mkdir(parents=True, exist_ok=True)
    document = published_view(final_openapi)
    from openapi_generator.utils.composition_check import composition_check
    from openapi_generator.utils.reference_gaps import unresolved_reference_report
    recorded = {
        "unresolved-references": unresolved_reference_report(document, rules_bank),
        # A oneOf/anyOf with two inline objects: the rules do not say which
        # member each property belongs to, so it is written without guessing.
        "ambiguous-compositions": composition_check(document, rules_bank)[1],
    }
    generation = document.get("x-ai-generation")
    if isinstance(generation, dict):
        # Copy, as for the usage below: the block is shared with the state.
        generation = {k: v for k, v in generation.items() if k not in recorded}
        generation.update({k: v for k, v in recorded.items() if v})
        document["x-ai-generation"] = generation
    # What the run spent, recorded in the document itself rather than only in a
    # log — the same place openapi_rulesbank puts it in its bank's metadata, so
    # a generated artefact carries the cost of generating it. Written on every
    # pass, so the figure is always the total so far.
    try:
        from openapi_generator.config.llm_config import usage_tracker
        from openapi_generator.config.settings import runtime_seconds
        usage = {"runtime_seconds": round(runtime_seconds(), 1), **usage_tracker.as_dict()}
        generation = document.get("x-ai-generation")
        if usage["llm_calls"] and isinstance(generation, dict):
            # Copy rather than mutate: the shallow filter above shares this
            # block with the accumulator in the state, and a figure meant for
            # the file should not become part of the state.
            document["x-ai-generation"] = {**generation, "usage": usage}
    except Exception as e:  # never let bookkeeping block a written document
        logger.debug(f"Assembler → usage unavailable: {e}")

    text = yaml.dump(
        _quoted_status_codes(document),
        Dumper=_IndentedDumper,
        sort_keys=False,
        allow_unicode=True,
        default_flow_style=False,
    )
    # safe_dump writes no comments, so the heading and the rule that set the
    # generation block apart from the document are drawn afterwards.
    text = _rule_after_generator_block(text)
    with p.open("w", encoding="utf-8") as f:
        f.write(text)
    logger.info(f"{writer} → wrote final OpenAPI to {p}")

    # Report what the run has spent so far. The document is written after every
    # operation, so this doubles as progress: a long plan shows its cost
    # climbing rather than arriving as one number at the end.
    try:
        summary = usage_summary()
        if summary:
            # At the end of the run the figure is the total, and says so.
            total = "run total: " if writer == "Finish" else ""
            logger.info(f"{writer} → {total}{summary}")
    except Exception as e:  # never let reporting break a written document
        logger.debug(f"{writer} → usage unavailable: {e}")

    return str(p)


def assembler_node(state: dict, llm=None, retriever=None) -> Dict[str, Any]:
    # llm, retriever: unused (deterministic node) — accepted for uniform DI.
    plan = state.get("operations_plan") or []
    current_idx = state.get("current_op_idx", 0)
    op = plan[current_idx] if 0 <= current_idx < len(plan) else {}
    op_key = piece_label(op)

    # The Assembler now runs directly after the Patcher, so what it merges is
    # the fragment just produced. Review comes later, over the whole document.
    fragment = state.get("current_fragment") or {}

    # ── Deep-merge (or remove on discard) ────────────────────────
    final_openapi = copy.deepcopy(state.get("final_openapi") or {})
    final_openapi.setdefault("paths", {})
    final_openapi.setdefault("components", {}).setdefault("schemas", {})

    frag_paths: Dict[str, Any] = {}
    frag_components: Dict[str, Any] = {}
    shape_errors: List[Dict[str, Any]] = []

    if op.get("action") == "discard" and (op.get("kind") or "operation") == "operation":
        op_path = op.get("path", "")
        op_method = (op.get("method") or "").lower()
        path_item = (final_openapi.get("paths") or {}).get(op_path)
        if isinstance(path_item, dict) and op_method in path_item:
            path_item.pop(op_method, None)
            if not path_item:
                final_openapi["paths"].pop(op_path, None)
            logger.info(f"Assembler → discarded {op_key} from final_openapi")
        else:
            logger.warning(
                f"Assembler → discard requested for {op_key} but it was "
                "not present in final_openapi (already removed?)"
            )
    else:
        # Copies: the shape check takes content out in place, and the fragment
        # belongs to the state.
        frag_paths = copy.deepcopy(fragment.get("paths") or {})
        frag_components = copy.deepcopy(fragment.get("components") or {})
        shape_errors = check_paths_shape(frag_paths) + check_components_shape(frag_components)
        for error in shape_errors:
            logger.warning(f"Assembler → shape error at {error['where']}: {error['problem']}")
        # A schema or security scheme piece is the whole definition at its
        # address, written on top of what was there (P32): it replaces it.
        # Between operations a name collision keeps the first, but here
        # there is one writer per name.
        kind = op.get("kind") or "operation"
        if kind in ("schema", "security"):
            section = "schemas" if kind == "schema" else "securitySchemes"
            name = op.get("name", "")
            if name in (frag_components.get(section) or {}):
                existing = final_openapi["components"].get(section) or {}
                if name in existing:
                    existing.pop(name)
                    logger.info(f"Assembler → {op_key} replaces the definition that was there")
        if frag_paths:
            _deep_merge(final_openapi["paths"], frag_paths, "paths")
        if frag_components:
            _deep_merge(final_openapi["components"], frag_components, "components")

        logger.info(
            f"Assembler → merged {op_key}: "
            f"+{len(frag_paths)} path block(s), "
            f"+{len((frag_components.get('schemas') or {}))} schema(s)"
        )

    # Each operationId in the convention and unique, once the piece is in
    # (P41): two methods named after one operation of the specification each
    # get their method appended.
    from openapi_generator.utils.operation_ids import settle_operation_ids
    for where, before, after in settle_operation_ids(final_openapi):
        logger.info(f"Assembler → operationId at {where}: {before} -> {after}")

    # Every piece in: the bank's known errors are corrected before the review
    # reads the document (P40).
    if current_idx + 1 >= len(plan) and state.get("known_errors"):
        from openapi_generator.utils.known_errors import apply_known_errors, record
        record(final_openapi, apply_known_errors(final_openapi, state["known_errors"]))

    # ── 3. Track accepted fragment ────────────────────────────────
    validated = dict(state.get("validated_fragments_by_op") or {})
    validated[op_key] = {
        "path": op.get("path", ""),
        "method": op.get("method", ""),
        "source_rule_ids": op.get("source_rule_ids", []),
        "paths_added": list(frag_paths.keys()),
        "schemas_added": list((frag_components.get("schemas") or {}).keys()),
    }

    # ── 2. Write the document, every pass ────────────────────────
    # Saving as it grows means an operation that fails late does not take the
    # ones already merged with it.
    final_output_path = ""
    target = state.get("openapi_target_path") or ""
    if target:
        try:
            final_output_path = _write_final_yaml(final_openapi, target, state.get("rules_bank"))
        except Exception as e:
            logger.error(f"Assembler → failed to write the YAML: {e}", exc_info=True)

    # ── 3. Advance loop ──────────────────────────────────────────
    return {
        "final_openapi": final_openapi,
        "final_output_path": final_output_path,
        "current_op_idx": current_idx + 1,
        "op_iteration_count": 0,
        "current_fragment": {},
        "validated_fragments_by_op": validated,
        "shape_errors": (state.get("shape_errors") or []) + shape_errors,
    }

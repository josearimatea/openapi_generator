"""
What the rules bank declares it could not finish, read so the generator does not
paper over it.

openapi_rulesbank records two kinds of declared gap in the bank's metadata:

  rules_never_completed  rules whose $ref it left as written because no section
                         said whether the type is defined in this document or
                         imported from another (section, type, name, address,
                         reason).
  unresolved_missing     rules its Validator asked for and its Extractor never
                         created (section, title, request, origin).

Neither was read here. The first is what PROBLEMS P7 needed: without it, a $ref
to a type nobody defines looks like a schema lost on the way, and the Patcher
or a correction "resolves" it by inventing a local definition — valid OpenAPI,
silently wrong. Read, the reference stays as the bank wrote it and is reported
as a gap the bank declared, which is what it is. openapi_analysis reads the same
field to judge those references (A.5 there).
"""

import re
from typing import Any, Dict, List, Set

_LOCAL_SCHEMA_REF = re.compile(r"#/components/schemas/([A-Za-z0-9_.-]+)")


def _matches(rule: Dict[str, Any], entry: Dict[str, Any]) -> bool:
    mapping = rule.get("openapi_mapping") or {}
    return (
        str(rule.get("section_id", "")) == str(entry.get("section_id", ""))
        and rule.get("rule_type") == entry.get("rule_type")
        and rule.get("source_name") == entry.get("source_name")
        and mapping.get("openapi_object") == entry.get("openapi_object")
        and mapping.get("openapi_field") == entry.get("openapi_field")
    )


def _defined_schemas(rules: List[Dict[str, Any]]) -> Set[str]:
    """Schemas some rule of the bank defines."""
    from openapi_generator.nodes.planner import _rule_group_key

    names = set()
    for rule in rules:
        key = _rule_group_key(rule) or ""
        if key.startswith("schema:"):
            names.add(key.split(":", 1)[1])
    return names


def declared_incomplete_refs(rules_bank: Dict[str, Any]) -> Dict[int, Dict[str, Any]]:
    """Rule index → {"reason", "types"} for each rule the bank never completed.

    `types` holds every local schema the rule references that no rule of the
    bank defines — not only the one the reason names: a `oneOf` of two such
    types is one rule with one reason, and both are equally undefined.
    """
    rules = (rules_bank or {}).get("rules") or []
    entries = ((rules_bank or {}).get("metadata") or {}).get("rules_never_completed") or []
    if not entries:
        return {}
    defined = _defined_schemas(rules)
    out: Dict[int, Dict[str, Any]] = {}
    for entry in entries:
        for index, rule in enumerate(rules):
            if index in out or not _matches(rule, entry):
                continue
            value = str((rule.get("openapi_mapping") or {}).get("openapi_value") or "")
            types = sorted({n for n in _LOCAL_SCHEMA_REF.findall(value) if n not in defined})
            out[index] = {"reason": str(entry.get("reason", "")).strip(), "types": types}
            break
    return out


def declared_gap_types(rules_bank: Dict[str, Any]) -> Dict[str, List[int]]:
    """Schema name → indices of the rules the bank declared incomplete that reference it."""
    by_type: Dict[str, List[int]] = {}
    for index, gap in declared_incomplete_refs(rules_bank).items():
        for name in gap["types"]:
            by_type.setdefault(name, []).append(index)
    return by_type


def _line(entry: Any) -> str:
    if isinstance(entry, dict):
        return "; ".join(f"{k}: {v}" for k, v in entry.items() if v not in ("", None, []))
    return str(entry)


def bank_gap_report(rules_bank: Dict[str, Any]) -> Dict[str, List[str]]:
    """The bank's declared gaps, one line each, for the document's generation block.

    Empty when the bank declares none, so a clean bank adds nothing.
    """
    meta = (rules_bank or {}).get("metadata") or {}
    report: Dict[str, List[str]] = {}
    incomplete = [
        f"[section {e.get('section_id', '?')}] {e.get('openapi_object', '?')}."
        f"{e.get('openapi_field', '?')}: {e.get('reason', '?')}"
        for e in meta.get("rules_never_completed") or []
        if isinstance(e, dict)
    ]
    if incomplete:
        report["rules-never-completed"] = incomplete
    missing = [_line(e) for e in meta.get("unresolved_missing") or []]
    if missing:
        report["unresolved-missing"] = missing
    return report

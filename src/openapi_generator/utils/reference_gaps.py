"""
A local `$ref` with no target, and a schema no rule defines (PROBLEMS P7, P3).

The generator defines a schema only when a rule of the rules bank targets it
(`components/schemas/<Name>`). A type the rules reference and none defines is
imported from another document, or missing from the bank; writing a
definition for it here invents one — an empty `type: object` that accepts
anything and that no check notices, since every `$ref` then resolves. So such
a reference stays without a target, visible, and is recorded in the
document's generation block; and a schema defined without any rule behind it
is reported to the review as invented.

A schema the legacy document already defines counts as defined: it came with
the document, not from a model.
"""

from typing import Any, Dict, Iterator, List, Optional, Set, Tuple

_LOCAL_PREFIX = "#/components/schemas/"


def _walk(node: Any, at: str) -> Iterator[Tuple[str, str]]:
    """(where, schema name) for every local schema `$ref` under `node`."""
    if isinstance(node, dict):
        ref = node.get("$ref")
        if isinstance(ref, str):
            ref = ref.strip().strip("'\"")
            if ref.startswith(_LOCAL_PREFIX):
                yield at, ref[len(_LOCAL_PREFIX):]
        for key, value in node.items():
            yield from _walk(value, f"{at}.{key}" if at else str(key))
    elif isinstance(node, list):
        for i, value in enumerate(node):
            yield from _walk(value, f"{at}[{i}]")


def local_schema_refs(document: Dict[str, Any]) -> Dict[str, List[str]]:
    """Schema name → where the document references it locally."""
    found: Dict[str, List[str]] = {}
    for where, name in _walk(document or {}, ""):
        found.setdefault(name, []).append(where)
    return found


def rule_schemas(rules_bank: Optional[Dict[str, Any]]) -> Set[str]:
    """Schemas some rule of the bank defines."""
    from openapi_generator.utils.bank_gaps import _defined_schemas

    return _defined_schemas((rules_bank or {}).get("rules") or [])


def _schemas(document: Optional[Dict[str, Any]]) -> Dict[str, Any]:
    return ((document or {}).get("components") or {}).get("schemas") or {}


def unresolved_references(
    document: Dict[str, Any], rules_bank: Optional[Dict[str, Any]]
) -> Dict[str, Dict[str, Any]]:
    """Name → {"where", "has_rule"} for each local `$ref` the document leaves without a target.

    `has_rule` tells the two cases apart: False, no rule defines the type (the
    reference stays, by design); True, a rule does and the schema was lost on
    the way (a defect for the review to fix).
    """
    defined = set(_schemas(document))
    with_rule = rule_schemas(rules_bank)
    return {
        name: {"where": where, "has_rule": name in with_rule}
        for name, where in sorted(local_schema_refs(document).items())
        if name not in defined
    }


def unresolved_reference_report(
    document: Dict[str, Any], rules_bank: Optional[Dict[str, Any]]
) -> List[str]:
    """One line per local `$ref` without a target, for the generation block."""
    lines = []
    for name, item in unresolved_references(document, rules_bank).items():
        where = item["where"]
        more = f" (and {len(where) - 1} more)" if len(where) > 1 else ""
        why = ("a rule defines it, and the schema is missing from the document"
               if item["has_rule"] else
               "no rule of the rules bank defines it: imported from another document "
               "or missing from the bank; left without a definition")
        lines.append(f"{_LOCAL_PREFIX}{name} — referenced at {where[0]}{more}; {why}")
    return lines


def invented_schemas(
    document: Dict[str, Any],
    rules_bank: Optional[Dict[str, Any]],
    legacy: Optional[Dict[str, Any]] = None,
) -> List[str]:
    """Schemas the document defines that no rule defines and the legacy does not have."""
    allowed = rule_schemas(rules_bank) | set(_schemas(legacy))
    return sorted(name for name in _schemas(document) if name not in allowed)

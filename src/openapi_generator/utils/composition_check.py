"""
Is each `oneOf` / `anyOf` built the way its rules describe it? (PROBLEMS P29)

The rules bank addresses everything of a composed schema to the schema itself
(openapi_rulesbank, convention of 18/Nov): one rule `oneOf` (or `anyOf`) whose
value is the member list, each member by its form — `$ref: '<ref>'`, a primitive
type, `object` for an inline object, `<keyword>: [<members>]` for a nested
composition — plus the properties, `required` and `additionalProperties` of the
inline object member, and a rule of its own for a nested composition.

OpenAPI 3.0 leaves one reading of those rules. Keywords at one level of a
schema all apply at once, and an instance matches a `oneOf` when it matches one
and only one member. So:

  - the properties, `required` and `additionalProperties` belong INSIDE the
    `object` member: beside the `oneOf` they bind every alternative, and the
    alternatives that are not that object fail them;
  - the nested composition's own rule is that member's content: written again
    beside the `oneOf`, every instance must also match it.

Assembled the other way, TS 28.532's Resource rejects every resource, generic
and NRM alike, and a rule-by-rule comparison addressed by the root cannot tell
the two apart. This check reports it; it moves nothing (like the shape check),
and the correction round fixes it. With more than one `object` member the
rules do not say which member each property belongs to: that schema is not
checked, and is recorded as ambiguous instead of guessed.
"""

import re
from typing import Any, Dict, List, Optional, Tuple

_KEYWORDS = ("oneOf", "anyOf")
_NESTED = re.compile(r"^(oneOf|anyOf|allOf)\s*:")
_OWN_KEYS = ("properties", "required", "additionalProperties")
_SCHEMA_OBJECT = re.compile(r"^components/schemas/([^./]+)$")


def split_members(value: str) -> List[str]:
    """The top-level members of a list value: "[object, anyOf: [$ref: 'a', ...]]"."""
    text = str(value or "").strip()
    if text.startswith("[") and text.endswith("]"):
        text = text[1:-1]
    members, depth, quote, current = [], 0, "", []
    for ch in text:
        if quote:
            quote = "" if ch == quote else quote
        elif ch in "'\"":
            quote = ch
        elif ch in "[{":
            depth += 1
        elif ch in "]}":
            depth -= 1
        elif ch == "," and depth == 0:
            members.append("".join(current).strip())
            current = []
            continue
        current.append(ch)
    if "".join(current).strip():
        members.append("".join(current).strip())
    return members


def _compositions(rules_bank: Optional[Dict[str, Any]]) -> Dict[str, Dict[str, Any]]:
    """Schema → {keyword: members, "own": set of own keys the rules address}."""
    out: Dict[str, Dict[str, Any]] = {}
    for rule in (rules_bank or {}).get("rules") or []:
        mapping = rule.get("openapi_mapping") or {}
        match = _SCHEMA_OBJECT.match(str(mapping.get("openapi_object") or "").strip().rstrip("/"))
        if not match:
            continue
        entry = out.setdefault(match.group(1), {"own": set()})
        field = str(mapping.get("openapi_field") or "")
        if field in _KEYWORDS:
            entry[field] = split_members(mapping.get("openapi_value"))
        elif field.split(".")[0] in _OWN_KEYS:
            entry["own"].add(field.split(".")[0])
    return {name: e for name, e in out.items() if any(k in e for k in _KEYWORDS)}


def composition_check(
    document: Dict[str, Any], rules_bank: Optional[Dict[str, Any]]
) -> Tuple[List[Dict[str, str]], List[str]]:
    """(problems, ambiguous): misassembled compositions, and schemas whose rules
    cannot say which inline member each property belongs to."""
    schemas = ((document or {}).get("components") or {}).get("schemas") or {}
    problems: List[Dict[str, str]] = []
    ambiguous: List[str] = []
    for name, entry in sorted(_compositions(rules_bank).items()):
        schema = schemas.get(name)
        for keyword in _KEYWORDS:
            members = entry.get(keyword)
            if members is None or not isinstance(schema, dict) or keyword not in schema:
                continue
            at = f"components.schemas.{name}"
            objects = [m for m in members if m.strip().lower() == "object"]
            if len(objects) > 1:
                if entry["own"]:
                    ambiguous.append(name)
                continue
            beside = [k for k in _OWN_KEYS if k in schema]
            if objects and beside:
                problems.append({"where": at, "problem": (
                    f"COMPOSITION MISASSEMBLED — {', '.join(beside)} written beside the "
                    f"{keyword} of {name}; its rules make them the content of the `object` "
                    f"member of that {keyword}. Beside it they bind every alternative, so the "
                    f"members that are not that object fail them. Move them into the object "
                    f"member; nothing else changes.")})
            for member in members:
                nested = _NESTED.match(member.strip())
                if nested and nested.group(1) in schema and nested.group(1) != keyword:
                    problems.append({"where": at, "problem": (
                        f"COMPOSITION MISASSEMBLED — the {nested.group(1)} of {name} is "
                        f"written beside its {keyword}; its rules make it a member of that "
                        f"{keyword}. Beside it every instance must also match it. Write it "
                        f"once, as that member, and take it from beside the {keyword}.")})
    return problems, sorted(set(ambiguous))

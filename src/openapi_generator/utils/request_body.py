"""
`requestBody.required`, completed by code (PROBLEMS P35, decided 11/Dec).

OpenAPI 3.0 makes a Request Body Object's `required` optional, defaulting to
false. The guide (schemas.rule_types, `request_body`) tells the model to mark a
body `required: true` unless a rule says it is optional — 28 of the 29 bodies in
the published 3GPP YAMLs carry it — and in the run of 25/Nov the model did so in
3 of 5 callbacks and not in the other 2. The convention is applied here, in
code, when a piece is placed: no extra call, and the review does not have to
ask for it.

A body is optional only when a rule says so in its mapping: a rule addressing
the body's `required` field with a false value. The rule's prose is not read —
"optionally commentSystem" speaks of a field of the body, not of the body.
What the model wrote stays: a `required` already present is never changed.
"""

from typing import Any, Dict, Iterable, List

_FALSE = (False, "false", "False", "no")


def body_declared_optional(rules: List[Dict[str, Any]], indices: Iterable[int]) -> bool:
    """True when one of these rules maps the request body's `required` to false."""
    for i in indices:
        if not 0 <= i < len(rules):
            continue
        mapping = rules[i].get("openapi_mapping") or {}
        place = f"{mapping.get('openapi_object') or ''}.{mapping.get('openapi_field') or ''}"
        if place.endswith("requestBody.required") and mapping.get("openapi_value") in _FALSE:
            return True
    return False


# Maps whose keys are names the document chooses: a property may well be called
# `requestBody`, and it is a schema, not a Request Body Object.
_NAME_MAPS = frozenset({"properties", "patternProperties", "schemas", "examples"})


def complete_body_required(node: Any, _at: str = "", _names: bool = False) -> List[str]:
    """Write `required: true` first in every request body that has no `required`.

    Walks the whole fragment, so an operation's body and the bodies of the
    operations its callbacks hold are all reached. A Reference Object (`$ref`)
    is left alone: nothing may sit beside it. Returns the places completed.
    """
    done: List[str] = []
    if isinstance(node, dict):
        for key, value in list(node.items()):
            here = f"{_at}.{key}" if _at else str(key)
            if (not _names and key == "requestBody" and isinstance(value, dict)
                    and "$ref" not in value and "required" not in value):
                node[key] = {"required": True, **value}
                done.append(here)
                value = node[key]
            done.extend(complete_body_required(
                value, here, _names=not _names and key in _NAME_MAPS))
    elif isinstance(node, list):
        for i, value in enumerate(node):
            done.extend(complete_body_required(value, f"{_at}[{i}]"))
    return done

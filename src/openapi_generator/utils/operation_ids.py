"""
operationId: the model names each operation once, and code settles the name (PROBLEMS P41).

OpenAPI 3.0 makes `operationId` optional and asks only that it be unique among
all operations, recommending "common programming naming conventions"; no
specification of the 28 series uses it, and no rule of a bank gives one. The
only 3GPP convention written down is the 29 series' (TS 29.501 5.3.18, TS 29.122
5.2.9.13): an operation should have an Operation ID, written as in their
examples, UpperCamelCase (`GetNFInstance`, `UpdateIndSubsc`).

So the name the Patcher writes from the operation it builds is kept, and code
makes it follow that convention and be unique. When one name serves several
operations — one operation of the specification mapped to two HTTP methods —
each gets its method appended. After that the name is settled: no review round
changes it, because a round that renames an operation can make the next round
rename it again, and nothing makes one invented name better than another.
"""

import re
from typing import Any, Dict, Iterator, List, Tuple

from openapi_generator.schemas.rule_types import HTTP_METHODS

Place = Tuple[str, str]   # (path, method)


def _operations(document: Dict[str, Any]) -> Iterator[Tuple[str, str, Dict[str, Any]]]:
    for path, item in ((document or {}).get("paths") or {}).items():
        if not isinstance(item, dict):
            continue
        for method in HTTP_METHODS:
            operation = item.get(method)
            if isinstance(operation, dict):
                yield path, method, operation


def upper_camel(name: str) -> str:
    """`modifyMOIAttributes` -> `ModifyMOIAttributes`; separators are dropped.

    Only the first letter of each word is raised: the rest is the name as
    written, so an acronym inside it stays as it was.
    """
    words = [w for w in re.split(r"[^A-Za-z0-9]+", name or "") if w]
    return "".join(w[0].upper() + w[1:] for w in words)


def _path_words(path: str) -> str:
    """The fixed words of a path, for telling apart two operations of one method."""
    fixed = re.sub(r"\{[^}]*\}", " ", path or "")
    return upper_camel(fixed)


def settle_operation_ids(document: Dict[str, Any]) -> List[Tuple[str, str, str]]:
    """Write every operationId in the convention and make each one unique.

    An operation without one is left without: the field is optional. Returns
    what changed, as (place, before, after).
    """
    named = [(path, method, op) for path, method, op in _operations(document)
             if isinstance(op.get("operationId"), str) and op["operationId"].strip()]
    wanted: Dict[Place, str] = {(p, m): upper_camel(op["operationId"]) for p, m, op in named}

    users: Dict[str, List[Place]] = {}
    for place, name in wanted.items():
        users.setdefault(name, []).append(place)
    for name, places in users.items():
        if len(places) > 1:
            for path, method in places:
                wanted[(path, method)] = name + method.capitalize()

    # Still shared: the same method on two paths. The path's own words tell
    # them apart, and a number when it has none.
    users = {}
    for place, name in wanted.items():
        users.setdefault(name, []).append(place)
    for name, places in users.items():
        if len(places) > 1:
            for n, (path, method) in enumerate(sorted(places), 1):
                wanted[(path, method)] = name + (_path_words(path) or str(n))

    changes = []
    for path, method, op in named:
        new = wanted[(path, method)]
        if op["operationId"] != new:
            changes.append((f"paths.{path}.{method}.operationId", op["operationId"], new))
            op["operationId"] = new
    return changes


def operation_ids(document: Dict[str, Any]) -> Dict[Place, str]:
    """Each operation's operationId, by (path, method)."""
    return {(p, m): op["operationId"] for p, m, op in _operations(document)
            if isinstance(op.get("operationId"), str)}


def restore_operation_ids(document: Dict[str, Any], before: Dict[Place, str]) -> List[Tuple[str, str, str]]:
    """Put back the names an edit changed or removed. Returns (place, edited, restored)."""
    restored = []
    for path, method, op in _operations(document):
        name = before.get((path, method))
        if name is not None and op.get("operationId") != name:
            restored.append((f"paths.{path}.{method}.operationId", op.get("operationId"), name))
            op["operationId"] = name
    return restored


def is_operation_id_place(where: str) -> bool:
    """Whether a fix addresses an operationId, which code settles."""
    return (where or "").strip().strip("'\"").endswith(".operationId")

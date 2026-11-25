"""
The pieces the document is built from, and where each one goes (PROBLEMS P32).

One Patcher call writes one piece: a schema, a security scheme, an operation,
the parameters a path shares, or a callback. The address of a piece follows
from the rules that make it — the rules bank addresses every rule — so the code
places what the model writes, and the model never decides where it goes. A
model that returned a schema at `components.<Name>`, or several schemas inside
another one, is what this replaced (P30).

    schema    components.schemas.<name>
    security  components.securitySchemes.<name>
    operation paths.<path>.<method>          (its callbacks are pieces of their own)
    path      paths.<path>.parameters
    callback  paths.<path>.<method>.callbacks.<name>
"""

import copy
from typing import Any, Dict, List, Tuple

_PATH_FIELDS = ("parameters",)


def piece_label(piece: Dict[str, Any]) -> str:
    """How the logs and the review name a piece."""
    kind = piece.get("kind") or "operation"
    path, method, name = piece.get("path", ""), (piece.get("method") or ""), piece.get("name", "")
    if kind == "schema":
        return f"schema {name}"
    if kind == "security":
        return f"security scheme {name}"
    if kind == "path":
        return f"parameters of {path}"
    if kind == "callback":
        return f"callback {name} of {method.upper()} {path}"
    return f"{method.upper()} {path}"


def piece_address(piece: Dict[str, Any]) -> str:
    """The dotted place the piece occupies in the document."""
    kind = piece.get("kind") or "operation"
    path, method, name = piece.get("path", ""), (piece.get("method") or ""), piece.get("name", "")
    if kind == "schema":
        return f"components.schemas.{name}"
    if kind == "security":
        return f"components.securitySchemes.{name}"
    if kind == "path":
        return f"paths.{path}.parameters"
    if kind == "callback":
        return f"paths.{path}.{method}.callbacks.{name}"
    return f"paths.{path}.{method}"


def existing_content(document: Dict[str, Any], piece: Dict[str, Any]) -> Any:
    """What the document (or a legacy) already holds at the piece's address, or None."""
    document = document or {}
    kind = piece.get("kind") or "operation"
    path, method, name = piece.get("path", ""), (piece.get("method") or ""), piece.get("name", "")
    components = document.get("components") or {}
    path_item = (document.get("paths") or {}).get(path) or {}
    if kind == "schema":
        return (components.get("schemas") or {}).get(name)
    if kind == "security":
        return (components.get("securitySchemes") or {}).get(name)
    if kind == "path":
        return {"parameters": path_item["parameters"]} if "parameters" in path_item else None
    operation = path_item.get(method) if isinstance(path_item, dict) else None
    if not isinstance(operation, dict):
        return None
    if kind == "callback":
        return (operation.get("callbacks") or {}).get(name)
    return {k: v for k, v in operation.items() if k != "callbacks"}


def place(piece: Dict[str, Any], content: Dict[str, Any]) -> Tuple[Dict[str, Any], List[Dict[str, Any]]]:
    """The fragment the Assembler merges: `content` put at the piece's address.

    Returns (fragment, set aside). What cannot go at that address is set aside
    and reported rather than placed: callbacks written inside an operation
    (they are pieces of their own), and anything but `parameters` returned for
    a path's shared parameters.
    """
    kind = piece.get("kind") or "operation"
    path, method, name = piece.get("path", ""), (piece.get("method") or ""), piece.get("name", "")
    content = copy.deepcopy(content or {})
    aside: List[Dict[str, Any]] = []
    fragment: Dict[str, Any] = {"path": path, "method": method, "paths": {}, "components": {}}

    if kind in ("schema", "security"):
        section = "schemas" if kind == "schema" else "securitySchemes"
        fragment["components"] = {section: {name: content}}
    elif kind == "path":
        for key in [k for k in content if k not in _PATH_FIELDS]:
            aside.append({"where": f"paths.{path}.{key}",
                          "problem": "this call writes only the parameters the path shares",
                          "content": content.pop(key)})
        if content.get("parameters"):
            fragment["paths"] = {path: {"parameters": content["parameters"]}}
    elif kind == "callback":
        fragment["paths"] = {path: {method: {"callbacks": {name: content}}}}
    else:
        if "callbacks" in content:
            aside.append({"where": f"paths.{path}.{method}.callbacks",
                          "problem": "a callback is written by a call of its own",
                          "content": content.pop("callbacks")})
        fragment["paths"] = {path: {method: content}}
    return fragment, aside

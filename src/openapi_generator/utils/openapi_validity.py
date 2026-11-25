"""
Is the document valid OpenAPI 3.0? The same three checks openapi_analysis runs.

openapi_analysis judges the generator's output in layers, and its layer 2 asks
only this question (openapi_analysis/docs/VALIDATION.md). Running the same checks
here, with the same library, means "valid" says the same thing in both
repositories, and a document the analysis would reject is caught before it is
published rather than after.

  schema     the document against the official OpenAPI 3.0 JSON Schema shipped in
             openapi-spec-validator. Lists every violation; resolves no $ref.
  local_ref  every local $ref ('#/...') points to something in the document.
  semantics  openapi-spec-validator's own checks (path parameters declared,
             operationIds unique, ...). Runs only when the two above pass.

External $refs ('<OtherSpec>.yaml#/...') point to files of other specifications,
which are not available. An external file resolves to a stub in which any
schema exists and accepts anything: the document is validated, not the files it
imports.

Findings come back in the shape the Reflector's structural checks use, as
candidates for the review — never as verdicts acted on directly.
"""

from typing import Any, Dict, List

from jsonschema import Draft4Validator
from jsonschema.exceptions import best_match
from jsonschema_path import SchemaPath
from openapi_spec_validator import OpenAPIV30SpecValidator
from openapi_spec_validator.schemas import schema_v30

_BASE_URI = "file:///openapi_generator/document.yaml"


class _AnySchemas(dict):
    """components.schemas of an external file we do not have: every name exists, as {}."""

    def __contains__(self, key: object) -> bool:
        return True

    def __getitem__(self, key: Any) -> dict:
        return {}


def _external_file(uri: str) -> dict:
    return {"components": {"schemas": _AnySchemas()}}


def _where(path: Any) -> str:
    """The dotted notation the rest of the review uses, [i] for list items."""
    out = ""
    for part in path:
        if isinstance(part, int):
            out += f"[{part}]"
        else:
            out = f"{out}.{part}" if out else str(part)
    return out or "(document)"


def _deepest(error: Any) -> Any:
    """The sub-error that names what is actually wrong.

    A Schema Object position accepts a Schema or a Reference, so an invalid
    schema fails both, and `best_match` tends to pick the Reference branch:
    "'$ref' is a required property", which tells the review nothing (in the run
    of 24/Nov the real errors were "[] should be non-empty" on a `required` and
    a list standing where a property belongs). The branch that got deepest into
    the document is the one that matched the object's shape, and its own
    deepest error is the offending key.
    """
    while error.context:
        error = max(error.context, key=lambda e: len(e.absolute_path))
    return error


def _schema_problems(document: Dict[str, Any]) -> List[Dict[str, str]]:
    problems = []
    for error in Draft4Validator(schema_v30).iter_errors(document):
        specific = _deepest(error) if error.validator in ("oneOf", "anyOf") else error
        if specific is error and error.context:          # defensive: keep the old pick
            specific = best_match(error.context)
        problems.append({"where": _where(specific.absolute_path),
                         "problem": f"invalid OpenAPI 3.0: {specific.message[:240]}"})
    return sorted(problems, key=lambda p: p["where"])


def _resolves(document: Dict[str, Any], pointer: str) -> bool:
    node: Any = document
    for raw in pointer.lstrip("/").split("/") if pointer.strip("/") else []:
        key = raw.replace("~1", "/").replace("~0", "~")
        if isinstance(node, dict) and key in node:
            node = node[key]
        elif isinstance(node, list) and key.isdigit() and int(key) < len(node):
            node = node[int(key)]
        else:
            return False
    return True


def _local_ref_problems(document: Dict[str, Any]) -> List[Dict[str, str]]:
    problems: List[Dict[str, str]] = []

    def walk(node: Any, path: list) -> None:
        if isinstance(node, dict):
            ref = node.get("$ref")
            if isinstance(ref, str) and ref.startswith("#") and not _resolves(document, ref[1:]):
                problems.append({"where": _where(path),
                                 "problem": f"$ref '{ref}' points to nothing in this document"})
            for key, value in node.items():
                walk(value, [*path, str(key)])
        elif isinstance(node, list):
            for i, value in enumerate(node):
                walk(value, [*path, i])

    walk(document, [])
    return problems


def _semantic_problems(document: Dict[str, Any]) -> List[Dict[str, str]]:
    spec = SchemaPath.from_dict(document, base_uri=_BASE_URI,
                                handlers={"file": _external_file})
    try:
        return [{"where": _where(getattr(e, "absolute_path", [])),
                 "problem": f"invalid OpenAPI 3.0: {str(getattr(e, 'message', e))[:240]}"}
                for e in OpenAPIV30SpecValidator(spec).iter_errors()]
    except Exception as exc:  # the validator aborts with varied types; report, never crash
        return [{"where": "(validator)",
                 "problem": f"the OpenAPI validator stopped: {type(exc).__name__}: {str(exc)[:200]}"}]


def validity_problems(document: Dict[str, Any]) -> List[Dict[str, str]]:
    """Every way the document fails OpenAPI 3.0, as {where, problem}. Empty when valid."""
    problems = _schema_problems(document) + _local_ref_problems(document)
    return problems or _semantic_problems(document)

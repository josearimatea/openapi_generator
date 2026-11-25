"""
Shape check: keep model output in the places OpenAPI 3.0 allows, before it is merged.

Both merges — the Assembler's, after each operation, and the Patcher's, after a
correction — used to take whatever keys the model returned. On 20/Sep that
published a path called `components`, a callback name and a runtime expression
as keys of a path item, schemas inside an operation and directly under
`components`, and `responses` inside a `requestBody` (PROBLEMS P10): a document
the OpenAPI 3.0 schema rejects in 18 places, which nothing here noticed.

The check is structural and fixed by the OpenAPI 3.0 specification alone —
which fields each object may hold — so it holds for any service. It does not
judge content.

It descends into Schema Objects too (PROBLEMS P30, B). On 24/Nov a response
that closed a brace too late put seven schemas inside another schema and a
`required` list inside `properties`; the first level of `components` looked
right, so it all went in. Inside a schema, a key that is no Schema Object
field, and a value under `properties` that is no schema, are taken out the
same way. What a schema holds as an example or a default is not looked into.

What sits in the wrong place does not enter the document, and comes back as a
SHAPE ERROR: where it was, which rule of OpenAPI it breaks, and the content
itself. Nothing is moved — moving would be this code guessing what the model
meant, and for some of it there is no obvious right place. The errors go to
the Reflector, which decides whether the document now lacks something, and to
the Validator, which says where the content belongs; the Patcher puts it there
in the correction round that already exists.
"""

import re
from typing import Any, Dict, List

# Fixed fields of each object, per OpenAPI 3.0.3. Any object may also carry
# specification extensions (`x-…`), and a Reference Object (`$ref`) may stand
# in for most of them.
_METHODS = frozenset({"get", "put", "post", "delete", "options", "head", "patch", "trace"})
_PATH_ITEM = _METHODS | {"$ref", "summary", "description", "servers", "parameters"}
_OPERATION = frozenset({
    "tags", "summary", "description", "externalDocs", "operationId", "parameters",
    "requestBody", "responses", "callbacks", "deprecated", "security", "servers",
})
_REQUEST_BODY = frozenset({"description", "content", "required"})
_RESPONSE = frozenset({"description", "headers", "content", "links"})
_MEDIA_TYPE = frozenset({"schema", "example", "examples", "encoding"})
_COMPONENTS = frozenset({
    "schemas", "responses", "parameters", "examples", "requestBodies", "headers",
    "securitySchemes", "links", "callbacks",
})
_SCHEMA = frozenset({
    "title", "multipleOf", "maximum", "exclusiveMaximum", "minimum", "exclusiveMinimum",
    "maxLength", "minLength", "pattern", "maxItems", "minItems", "uniqueItems",
    "maxProperties", "minProperties", "required", "enum", "type", "allOf", "oneOf",
    "anyOf", "not", "items", "properties", "additionalProperties", "description",
    "format", "default", "nullable", "discriminator", "readOnly", "writeOnly", "xml",
    "externalDocs", "example", "deprecated",
})
_SCHEMA_LISTS = ("allOf", "oneOf", "anyOf")
# A key of the Responses Object: 'default', a status code, or a range ('4XX').
_RESPONSE_KEY = re.compile(r"^(default|[1-5][0-9]{2}|[1-5]XX)$")

ShapeError = Dict[str, Any]


def _extension(key: Any) -> bool:
    return isinstance(key, str) and key.startswith("x-")


def _reference(node: Any) -> bool:
    return isinstance(node, dict) and "$ref" in node


class _Check:
    """One pass over a block: what does not belong is taken out and recorded."""

    def __init__(self) -> None:
        self.errors: List[ShapeError] = []

    def take_out(self, parent: Dict[str, Any], key: Any, at: str, problem: str) -> None:
        self.errors.append({"where": at, "problem": problem, "content": parent.pop(key)})

    def fields(self, node: Dict[str, Any], allowed: frozenset, at: str, what: str) -> None:
        for key in list(node):
            if key not in allowed and not _extension(key):
                self.take_out(node, key, f"{at}.{key}", f"`{key}` is not a field of {what}")

    def paths(self, node: Dict[str, Any], at: str) -> None:
        for key in list(node):
            here = f"{at}.{key}"
            if _extension(key):
                continue
            if not str(key).startswith("/"):
                self.take_out(node, key, here,
                              f"`{key}` is not a path: every key of `paths` begins with '/'")
            elif not isinstance(node[key], dict):
                self.take_out(node, key, here, "a Path Item must be an object")
            else:
                self.path_item(node[key], here)

    def path_item(self, node: Dict[str, Any], at: str) -> None:
        if "$ref" in node:
            return
        self.fields(node, _PATH_ITEM, at, "a Path Item, which holds only the HTTP "
                    "methods, parameters, summary, description, servers and $ref")
        for method in sorted(_METHODS & set(node)):
            if not isinstance(node[method], dict):
                self.take_out(node, method, f"{at}.{method}", "an Operation must be an object")
            else:
                self.operation(node[method], f"{at}.{method}")

    def operation(self, node: Dict[str, Any], at: str) -> None:
        self.fields(node, _OPERATION, at, "an Operation")
        body = node.get("requestBody")
        if isinstance(body, dict) and not _reference(body):
            self.fields(body, _REQUEST_BODY, f"{at}.requestBody", "a Request Body")
            self.content(body, f"{at}.requestBody")
        if isinstance(node.get("responses"), dict):
            self.responses(node["responses"], f"{at}.responses")
        if isinstance(node.get("callbacks"), dict):
            self.callbacks(node["callbacks"], f"{at}.callbacks")

    def responses(self, node: Dict[str, Any], at: str) -> None:
        for key in list(node):
            here = f"{at}.{key}"
            if _extension(key):
                continue
            if not _RESPONSE_KEY.match(str(key)):
                self.take_out(node, key, here, f"`{key}` is not a status code, a range "
                              "such as 4XX, or 'default'")
            elif isinstance(node[key], dict) and not _reference(node[key]):
                self.fields(node[key], _RESPONSE, here, "a Response")
                self.content(node[key], here)

    def content(self, holder: Dict[str, Any], at: str) -> None:
        content = holder.get("content")
        if not isinstance(content, dict):
            return
        for media_type, media in content.items():
            if isinstance(media, dict) and not _reference(media):
                self.fields(media, _MEDIA_TYPE, f"{at}.content.{media_type}", "a Media Type")
                if isinstance(media.get("schema"), dict):
                    self.schema(media["schema"], f"{at}.content.{media_type}.schema")

    def schema(self, node: Dict[str, Any], at: str) -> None:
        """A Schema Object and the schemas inside it."""
        if _reference(node):
            return
        self.fields(node, _SCHEMA, at, "a Schema Object (a schema inside another "
                    "schema, or a keyword out of place)")
        properties = node.get("properties")
        if isinstance(properties, dict):
            for name in list(properties):
                here = f"{at}.properties.{name}"
                if not isinstance(properties[name], dict):
                    self.take_out(properties, name, here,
                                  f"`{name}` under `properties` holds no schema: a property's "
                                  "value is a Schema Object; a keyword of the schema itself "
                                  "goes beside `properties`, not inside it")
                else:
                    self.schema(properties[name], here)
        for key in ("items", "not", "additionalProperties"):
            if isinstance(node.get(key), dict):
                self.schema(node[key], f"{at}.{key}")
        for key in _SCHEMA_LISTS:
            if isinstance(node.get(key), list):
                for i, member in enumerate(node[key]):
                    if isinstance(member, dict):
                        self.schema(member, f"{at}.{key}[{i}]")

    def callbacks(self, node: Dict[str, Any], at: str) -> None:
        # name → Callback Object, which maps a runtime expression to a Path Item.
        # Its keys are expressions, not paths: the '/' rule does not apply.
        for name, callback in node.items():
            if not isinstance(callback, dict) or _reference(callback):
                continue
            for expression in list(callback):
                here = f"{at}.{name}.{expression}"
                if _extension(expression):
                    continue
                if not isinstance(callback[expression], dict):
                    self.take_out(callback, expression, here, "a Path Item must be an object")
                else:
                    self.path_item(callback[expression], here)


def check_paths_shape(paths: Dict[str, Any], at: str = "paths") -> List[ShapeError]:
    """Take out, in place, what does not belong in a `paths` block; return it as errors."""
    check = _Check()
    check.paths(paths, at)
    return check.errors


def check_components_shape(
    components: Dict[str, Any], at: str = "components"
) -> List[ShapeError]:
    """Take out, in place, what does not belong in a `components` block; return it as errors."""
    check = _Check()
    check.fields(components, _COMPONENTS, at,
                 "Components; a schema goes under `components.schemas`")
    schemas = components.get("schemas")
    if isinstance(schemas, dict):
        for name in list(schemas):
            if isinstance(schemas[name], dict):
                check.schema(schemas[name], f"{at}.schemas.{name}")
    return check.errors

"""
The rule taxonomy the rules bank emits, and where each type lands in OpenAPI.

Single source of truth for the pipeline. The types come from openapi_rulesbank's
RawRule.rule_type; every node that reasons about a rule — the Planner routing
it, the Patcher rendering it, the prompts describing it — reads them from here
rather than repeating a list that drifts out of step.

Two fields carry the placement, and both are needed:

    rule_type        which OpenAPI construct the rule describes
    openapi_mapping  where it lands: {openapi_object, openapi_field,
                     openapi_value, references}

They are not redundant, because each type writes the address differently. A
`path_operation` puts the path in `openapi_object` and the method in
`openapi_field`; a `response` puts path AND method inside `openapi_object`
(`paths./x.post.responses`) and uses `openapi_field` for the status code. So
`rule_type` is what tells a reader how to parse `openapi_mapping` — neither
field alone is enough.
"""

from typing import Dict, List, NamedTuple, Optional


class RuleTypeSpec(NamedTuple):
    """What one rule type means and where it belongs."""

    source_name: str   # what `source_name` holds for this type
    destination: str   # where the rule lands in the OpenAPI document
    address: str       # how openapi_mapping encodes that destination
    guidance: str      # how the Patcher should render it


RULE_TYPES: Dict[str, RuleTypeSpec] = {
    "path_operation": RuleTypeSpec(
        source_name="IS operation name (createMOI, getMOIAttributes)",
        destination="paths.<path>.<method> — the Operation Object itself",
        address="openapi_object is paths.<path>; openapi_field is the method",
        guidance=(
            "Declares that the operation exists and gives it its identity. "
            "Derive a stable, lowerCamelCase `operationId` from source_name "
            "(the IS operation the spec names), and a summary from rule_text. "
            "One such rule per (path, method)."
        ),
    ),
    "request_body": RuleTypeSpec(
        source_name="IS operation name",
        destination="paths.<path>.<method>.requestBody",
        address=(
            "openapi_object carries path and method; openapi_field is 'content' "
            "and openapi_value the media type"
        ),
        guidance=(
            "The payload the consumer sends. Such a rule names `content` as its "
            "field and the media type as its value, so emit `content` keyed by "
            "that media type (application/json unless the rule says otherwise), "
            "whose `schema` is a $ref to the type the rule names — in its "
            "`references` when its value is only the media type — never an "
            "inline copy of a schema defined elsewhere. Mark it `required: true` "
            "unless a rule says the body is optional."
        ),
    ),
    "response": RuleTypeSpec(
        source_name="IS operation name",
        destination="paths.<path>.<method>.responses.<code>",
        address="openapi_object carries path and method; openapi_field is the status code",
        guidance=(
            "One rule per status code, and openapi_field IS that code. Emit it "
            "exactly as written — '204', a range such as '4XX', or 'default' — "
            "never converting between those forms, since a range and 'default' "
            "are different constructs. Every response needs a `description`. A "
            "response with a body carries `content` with a schema, preferring a "
            "$ref when the schema already exists; a 204 carries none."
        ),
    ),
    "path_parameter": RuleTypeSpec(
        source_name="parameter name (MnSVersion, id)",
        destination="paths.<path>.parameters, or one operation's — see guidance",
        address=(
            "openapi_object is paths.<path>, or paths.<path>.<method> when the "
            "parameter belongs to one operation; openapi_field names it"
        ),
        guidance=(
            "Always `in: path` and `required: true` — OpenAPI admits no optional "
            "path parameter. The name MUST match the {…} variable in the path "
            "template exactly, and every variable in the path needs one. Give it "
            "a `schema` (type string unless the rule says another). "
            "OpenAPI allows it either in the path item's own `parameters`, shared "
            "by every method, or inside one operation, and prefers neither. Let "
            "the rule decide: naming a method, it belongs to that operation; "
            "naming the path alone, to the path item, where one declaration "
            "serves every method. Either way declare it once — never in both."
        ),
    ),
    "query_parameter": RuleTypeSpec(
        source_name="parameter name (scope, filter)",
        destination="paths.<path>.<method>.parameters — that operation alone",
        address=(
            "openapi_object carries path and method (paths.<path>.<method>); "
            "openapi_field names the parameter"
        ),
        guidance=(
            "`in: query`, and optional unless a rule states it is required. Give "
            "it a `schema`; when the rule names a type defined in the document, "
            "point at it with a $ref rather than restating it. "
            "It belongs to the one operation its rule names, inside that "
            "operation's `parameters`. Never in the path item: that would offer "
            "the parameter on every method sharing the path, and a rule that "
            "meant every method would have named each one. "
            "When the value carries the serialisation after the schema — "
            "'<schema>; style: <s>; explode: <b>' — those are the Parameter "
            "Object's own `style` and `explode` fields: write them beside "
            "`schema`, never inside it. When it carries none, write neither: "
            "the defaults apply, and a stated default is not in the rule."
        ),
    ),
    "schema_property": RuleTypeSpec(
        source_name="NRM attribute name, or the composition keyword",
        destination="components.schemas.<Name>",
        address=(
            "openapi_object is components/schemas/<Name>; openapi_field is the "
            "property or the keyword"
        ),
        guidance=(
            "openapi_field is either properties.<name> for a single property, or "
            "a keyword describing the schema as a whole: allOf, oneOf, anyOf, "
            "enum, required, items (the element type of an array), or "
            "additionalProperties (the value type of an open map, or false to "
            "close it). Rules sharing a schema and a keyword are merged into one "
            "list, never emitted twice. A keyword describing the schema as a "
            "whole sits beside `properties`, never inside it: inside, it reads "
            "as a property of that name. A `required` whose list is empty ([]) "
            "states that nothing is required: write no `required` at all, since "
            "OpenAPI 3.0 needs at least one name in it. A rule for "
            "properties.<name> is met when that property is declared as the rule "
            "states. A condition its text gives on when the property appears "
            "(present only for some values of another property) describes the "
            "property; it does not ask for the schema to be restructured. Only a "
            "rule whose openapi_field is allOf, oneOf or anyOf makes a schema a "
            "composition. When the schema's oneOf or anyOf rule lists a single "
            "`object` member, the rules addressed to the schema itself "
            "(properties.<name>, required, additionalProperties) are the content of "
            "that object member and are written inside it, never beside the "
            "composition: beside it, they would bind every alternative, and the "
            "members that are not that object would fail them."
        ),
    ),
    "callback": RuleTypeSpec(
        source_name="notification name (notifyMOICreation)",
        destination="paths.<path>.<method>.callbacks.<name>",
        address=(
            "openapi_object holds the callback chain, registering method "
            "included: paths.<path>.<method>.callbacks.<name>…; openapi_field "
            "is the DELIVERY method, which is a different thing"
        ),
        guidance=(
            "An out-of-band notification the producer sends back to the "
            "consumer. It belongs INSIDE the operation that registers it, keyed "
            "by notification name under `callbacks`. Its URL is the runtime "
            "expression the rule's value gives, written in the OpenAPI grammar "
            "for runtime expressions, which starts each one with `$` "
            "(`$request.`, `$response.`, `$url`, `$method`, `$statusCode`) and "
            "embeds it in braces: a rule giving '{request.body#/address}' is "
            "written '{$request.body#/address}'. Add the `$` when the rule omits "
            "it, and change nothing else of the expression. "
            "It is never a path of its own: emitting one as a top-level path "
            "yields a URL full of dots and braces that no server can route."
        ),
    ),
    "security_scheme": RuleTypeSpec(
        source_name="scheme name (OAuth2, BearerAuth)",
        destination="components.securitySchemes.<Name>",
        address="openapi_object is components/securitySchemes/<Name>",
        guidance=(
            "A document-level component. Define it under components; reference "
            "it from an operation's `security` only when a rule says that "
            "operation requires it."
        ),
    ),
}

KNOWN_RULE_TYPES = frozenset(RULE_TYPES)

# The HTTP methods a rules bank emits, and the ones openapi_rulesbank validates
# against. OpenAPI also allows head, options and trace, but a rule naming one is
# rejected upstream before it reaches the generator, so recognising them here
# would only mean accepting what cannot arrive. Kept beside the rule taxonomy
# because it is part of the same contract with the bank.
HTTP_METHODS = ("get", "put", "post", "delete", "patch")


def format_for_prompt(rule_types: Optional[List[str]] = None) -> str:
    """Render the taxonomy for an LLM prompt.

    Pass the types actually present in the rules at hand so the prompt carries
    only what matters; omit to describe all of them. Unknown names are skipped
    rather than raising — a rules bank may add a type before this catches up,
    and the prompt is better short than broken.
    """
    names = list(RULE_TYPES) if rule_types is None else rule_types
    seen: set = set()
    lines: List[str] = []
    for name in names:
        spec = RULE_TYPES.get(name)
        if spec is None or name in seen:
            continue
        seen.add(name)
        lines.append(
            f"  {name}\n"
            f"      lands in : {spec.destination}\n"
            f"      how      : {spec.guidance}"
        )
    return "\n".join(lines) if lines else "  (no recognised rule type in this set)"

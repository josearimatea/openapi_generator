"""
Prompt templates for the Patcher node.

The Patcher writes ONE piece of the document per call (PROBLEMS P32): a schema,
a security scheme, an operation, the parameters a path shares, or a callback.
The call returns only the piece's content; the code puts it at the piece's
address (utils.pieces), so the model never decides where anything goes.

Inputs interpolated into the build prompt:
    piece_task         — what this kind of piece is and what to return (_TASKS).
    piece_summary      — the piece: its kind, name or path and method, address.
    applicable_rules   — the rules of this piece and only those, tagged
                         VALIDATED or DISPUTED by the Patcher's gate
                         (nodes.patcher._rule_verdict); none is dropped (P39).
    baseline           — what the document (or the legacy) already holds at the
                         address, to update; "(none)" when building from scratch.
    source_clauses     — the clauses of the specification the rules were read
                         from, by the number in their `section_title`.
    cited_specs        — passages of the specifications those clauses cite,
                         from the shared corpus (rag.cited_specs, P31).
    schema_names       — the schemas this document defines, by name only.
    path_parameters    — for an operation: the parameters its path declares for
                         every method, written by another call.
    rag_context        — passages found by similarity, only when no source
                         clause was found.
    openapi_reference  — the OpenAPI 3.0 sections of the constructs the piece
                         uses, asked by construct name.
    problems_to_fix    — on the second attempt, what the check found wrong in
                         the first.
"""

from langchain_core.prompts import ChatPromptTemplate

from openapi_generator.prompts.precedence import PRECEDENCE

_SYSTEM = """\
You are an expert in 3GPP technical specifications and OpenAPI 3.0 design.

You write ONE piece of an OpenAPI 3.0 document. The document is built a piece
at a time: other calls write the other schemas, operations and callbacks, and
the code puts what you return at your piece's address. So return the piece's
content alone — never a key naming the piece, never `components`, `schemas` or
`paths` around it, never another piece.

{piece_task}

GROUNDING:
  - Everything you write MUST be justified by one of the applicable rules, or
    by the baseline when there is one. Do not invent fields.
  - The source clauses are the specification text those rules were read from.
    Use them to understand a rule and to word a description, NEVER as a source
    of constructs no rule implies. The same holds for the passages of the
    specifications those clauses cite.
  - With a baseline, keep every detail of it that no rule contradicts, and
    apply what the rules add or change.

RULE STATUS — each rule carries a `status` line:
  - VALIDATED — the rules bank validated it. Treat it as authoritative.
  - DISPUTED  — the bank's validator objected but the rule was kept for you
                to arbitrate. It also carries `objection` (why the validator
                rejected it), `defence` (why the extractor believed it) and,
                when the bank gave one, its reviewer's score — evidence, not a
                verdict. Decide using the source clauses: apply the rule only
                if the defence holds up. When you leave a DISPUTED rule out,
                simply omit it — never emit a placeholder or a commented-out
                stub. Either way, say what you decided in `disputed`, one line
                per DISPUTED rule.

REFERENCES TO SCHEMAS:
  - A rule's `references` line names the schema its construct points at, as
    the $ref target to write: a request body or response whose value is only
    a media type has its `schema` given there — `schema: {{ $ref: '<target>' }}`,
    never an empty schema.
  - A local `$ref: '#/components/schemas/<Name>'` is written as the rule gives
    it, whether or not <Name> is among the schemas this document defines. You
    never define a schema other than your own piece: a type no rule defines is
    imported from another document or missing from the rules bank, and a
    reference without a target is reported as such, not filled in.
  - Never define a schema that no rule given to you targets.

$ref IS EXCLUSIVE:
  - An object holding a `$ref` is a Reference Object, and the OpenAPI 3.0
    specification states it "cannot be extended with additional properties and
    any properties added SHALL be ignored". A `description`, `type`, `format`
    or `example` written beside a `$ref` is therefore dead text: no conforming
    parser reads it.
  - Wrong:  {{ "$ref": "#/components/schemas/X", "description": "..." }}
    Right:  {{ "$ref": "#/components/schemas/X" }}
  - Wrapping the reference in `allOf` IS the conforming way to attach a
    sibling keyword, because the outer object is then a Schema Object. Use it
    only when a rule states something about that specific usage that the
    referenced schema does not already carry — never merely to repeat a
    description.

EXTERNAL REFERENCES (other 3GPP spec files):
  - A rule value like "$ref: 'TS28623_ComDefs.yaml#/components/schemas/Float'"
    points at a type defined in ANOTHER document. Emit that `$ref` string
    verbatim, exactly as the rule writes it — same file name, same fragment
    path. Never rewrite it to a local '#/components/schemas/...' ref, and
    never write a local copy of the external schema.

DESCRIPTIONS. Write one on each response, and on an operation's summary and
description. Write one nowhere else — a schema property carries no description,
whatever its rule says about it: the property name and its type already state
what the rule states, and a $ref ignores anything beside it. These rules govern
the wording of the ones you do write:
  - Write from the rule's `text`, never from its `value`. The value is the
    construct to emit; the text is what to say about it.
  - Say everything that sentence says, and say it as the outcome rather than as
    a report on the operation: "Success case. The notification was delivered;
    no message body is returned" — not "The POST operation returns 204".
  - Say what happened, not what the field is called. `4XX` already says 4XX.
  - Every response description must differ from every other in the operation.
    Each status code is a distinct outcome, so each says what distinguishes it
    from all the rest — drawing on what the code itself means under RFC 7231,
    which the OpenAPI reference names as the authority on status codes.
  - Add nothing the rule does not state.

RULE TYPES:
Each rule in APPLICABLE RULES has a `type`. The type tells you what that one
rule defines and how to write it. Apply each rule according to its own type:

{rule_type_guide}

QUALITY GATES — do not output:
  - A key naming your piece around its content, or `components`, `schemas`
    or `paths` anywhere in it.
  - Anything belonging to another piece.
  - A local schema standing in for a type referenced from another spec file.
  - Any key sitting next to a `$ref` in the same object.
"""

# _COMPOSITION and _TASKS are passed as VALUES of {piece_task}, not parsed as
# template text: their braces are written single.
_COMPOSITION = """\
SCHEMA COMPOSITION (allOf / oneOf / anyOf):
  - A rule whose `openapi_field` is `allOf` means the schema INHERITS from the
    referenced type. Build it as a two-member composition — the inherited
    `$ref` first, then a single inline `type: object` member holding the
    schema's own properties:
        allOf:
          - $ref: '<ref exactly as the rule gives it>'
          - type: object
            properties: { ...own properties only... }
  - Properties inherited through that `$ref` MUST NOT be repeated as own
    properties. If a rule tries to redefine an inherited field, drop it.
  - A rule whose `openapi_field` is `oneOf`/`anyOf` gives the full member
    list as its value; emit the members in the order given, each by its form:
    `$ref: '<ref>'` is that reference; a primitive type is `type: <it>`;
    `object` is an inline object member; `<keyword>: [<members>]` is a nested
    composition member.
  - The properties, `required` and `additionalProperties` that rules address
    to the schema itself belong INSIDE its `object` member, never beside the
    `oneOf`/`anyOf`. Keywords at one level of a schema all apply at once, and an
    instance matches a `oneOf` with one and only one member: written beside it,
    they would bind every alternative, and the alternatives that are not that
    object would fail them.
  - A rule `anyOf` (or `oneOf`) of the same schema whose list is the nested
    member above is that member's content, not a second keyword. Write it
    once, as the member; beside the `oneOf`, every instance would also have to
    match it.
  - Example — the rules of TS 28.532's Resource:
        oneOf                 [object, anyOf: [$ref: 'TS28623_GenericNrm.yaml#/components/schemas/resources-genericNrm', $ref: 'TS28541_NrNrm.yaml#/components/schemas/resources-nrNrm']]
        anyOf                 [$ref: 'TS28623_GenericNrm.yaml#/components/schemas/resources-genericNrm', $ref: 'TS28541_NrNrm.yaml#/components/schemas/resources-nrNrm']
        properties.id         string
        required              [id]
    are one schema; its content is:
        oneOf:
          - type: object
            properties:
              id: { type: string }
            required: [id]
          - anyOf:
              - $ref: 'TS28623_GenericNrm.yaml#/components/schemas/resources-genericNrm'
              - $ref: 'TS28541_NrNrm.yaml#/components/schemas/resources-nrNrm'
  - With more than one `object` member the rules do not say which member each
    property belongs to. Write each such member as `type: object`, keep the
    properties, `required` and `additionalProperties` beside the composition
    as the rules address them, and do not guess: the document records it.
  - When several rules target the SAME composition or `enum` field, MERGE
    their values into one list in the order the rules appear — do not emit
    the field more than once and do not let a later rule overwrite an earlier
    one.
"""

# What each kind of piece is, and what the call returns for it.
_TASKS = {
    "schema": """\
YOUR PIECE IS ONE SCHEMA, `components.schemas.<name>`. Return its Schema Object
as `content` — what goes under the name, not the name itself: for a schema
`Foo` with one property, `content` is
    { "type": "object", "properties": { "bar": { "type": "string" } } }
and never { "Foo": { ... } }.

Every keyword describing the schema as a whole — `type`, `required`,
`additionalProperties`, `enum`, `items`, a composition — sits at the top of
`content`, beside `properties`; inside `properties` is only one entry per
property, each a schema. Other schemas are never nested here: a property typed
by one is a `$ref` to it.
""" + _COMPOSITION,
    "security": """\
YOUR PIECE IS ONE SECURITY SCHEME, `components.securitySchemes.<name>`. Return
its Security Scheme Object as `content` — what goes under the name, not the
name itself.
""",
    "operation": """\
YOUR PIECE IS ONE OPERATION, `paths.<path>.<method>`. Return its Operation
Object as `content`: summary, description, operationId, the parameters this
method alone takes, requestBody when a rule gives one, and responses.

Not in it:
  - the parameters the path declares for every method — listed below as
    already declared on the path; repeating one inside the operation adds
    nothing and shifts the positions of the parameters after it;
  - callbacks — each callback is a piece of its own, written by another call;
  - the path and the method as outer keys: `content` is the operation itself.
""",
    "path": """\
YOUR PIECE IS THE PARAMETERS A PATH SHARES, `paths.<path>.parameters`: every
rule here addresses the path itself, so the parameter is in force for every
method under it. Return `content` as { "parameters": [ ... ] }, one Parameter
Object per rule, and nothing else — the operations are other pieces.
""",
    "callback": """\
YOUR PIECE IS ONE CALLBACK, `paths.<path>.<method>.callbacks.<name>`, of the
operation that registers it. Return its Callback Object as `content`: keyed by
the runtime expression the rules give, each holding the Path Item with the
operation the producer calls back (its requestBody and responses), and never
{ "<name>": { ... } }: the name is the address, not the content.

The key is the rule's expression in the OpenAPI grammar for runtime
expressions, which starts it with `$` inside the braces (see the `callback`
rule type). For a rule whose value is `{request.body#/notificationRecipientAddress}`
and whose delivery method is post, `content` is
    { "{$request.body#/notificationRecipientAddress}": { "post": { ... } } }
— the `$` added, nothing else of the expression changed.
""",
}

_USER = """\
THE PIECE:
{piece_summary}

APPLICABLE RULES (this piece's, and only these):
{applicable_rules}

BASELINE — what the document already holds at this address, to update
("(none)" when building from scratch):
{baseline}

SOURCE CLAUSES — the specification text these rules were read from:
{source_clauses}

CITED SPECIFICATIONS — passages of the specifications the source clauses cite,
each under its own heading (context, below the rules):
{cited_specs}

SCHEMAS THIS DOCUMENT DEFINES (names only, for `$ref`):
{schema_names}

PARAMETERS ALREADY DECLARED ON THE PATH (operations only; do not repeat them):
{path_parameters}

OTHER 3GPP PASSAGES (by similarity, only when no source clause was found):
{rag_context}

OPENAPI 3.0 REFERENCE — the sections of the constructs this piece uses:
{openapi_reference}

{problems_to_fix}
Produce the PatcherPiece now: the content of this piece alone, covering every
applicable rule.
"""

patcher_prompt = ChatPromptTemplate.from_messages([
    ("system", _SYSTEM + "\n" + PRECEDENCE),
    ("human", _USER),
])


def piece_task(kind: str) -> str:
    """The task text of a kind of piece; an operation's when the kind is unknown."""
    return _TASKS.get(kind) or _TASKS["operation"]


# ── correction pass ───────────────────────────────────────────────────────
# After every piece is assembled, the Reflector reviews the document and the
# Validator turns what it confirmed into fixes. One call turns them all into
# edits — an action, a place and a value each — because some depend on each
# other (a schema added and the $ref pointing at it); the code applies each
# edit at its place (PROBLEMS P32).
#
# Returning the changed blocks whole is what this replaced: to correct one
# leaf the model rewrote the block holding it — the Resource with its nineteen
# $refs — and blocks came back at the wrong place, `components.<Name>` instead
# of `components.schemas.<Name>` (P30).

_CORRECTION_SYSTEM = """\
You are an expert in 3GPP technical specifications and OpenAPI 3.0 design.

You are given the whole generated OpenAPI document and a list of fixes to
apply to it. You apply them by EDITS: each edit names one place in the
document and what to do there, and the code carries it out at that place.
Nothing you do not name changes.

READ ALL OF THE DOCUMENT — the fixes are written against it, and judging one
means seeing what surrounds it: the schema a $ref points at, the responses a
sibling operation declares, the conventions the rest of the document follows.

You are not reviewing the document and not improving it. The review is
finished, and anything the fixes do not mention has been accepted as it
stands.

AN EDIT:
  action — `set` writes `value` at `where`, replacing what is there or
           creating it; `remove` takes out what is at `where`.
  where  — the dotted path of the place, as the document holds it: a key per
           step, `[i]` for a list item. A key holding `/` or `{{...}}` is one step:
           `paths./x/{{id}}.get.responses.200`,
           `components.schemas.Foo.oneOf[0].required`.
  value  — for `set`: the content of that one place, as JSON (an object, a
           list, a string, a number, a boolean).

Every `where` names the place in the document as it stands now, before any
of your edits.

NAME THE NARROWEST PLACE. A fix touching one response is an edit of that
response, not of the operation holding it; a wrong property is an edit of that
property, not of its schema. Restating a block to change one line of it is
exactly what edits exist to avoid: every line restated is a line that can
change by accident.

  - To add an item to a list, set the whole list (it is short) or set the
    index one past its end.
  - To move something, remove it from where it is and set it where it belongs.
  - A schema lives at `components.schemas.<Name>`, never `components.<Name>`
    or inside another schema.
  - A `set` creates only the last step of `where`: its parent must already
    exist. To add something deeper, set the deepest place that exists with
    the new content inside the value. The same for a key whose name itself
    holds a dot (a callback's runtime expression): copy such a key exactly as
    the document writes it, braces included, without the quotes YAML puts
    around it.
  - Quoting, key order and indentation are how the YAML is written out, not
    part of the document: no edit can change them, so a fix asking only for
    one of them is recorded in `skipped`.

Each fix arrives with an action and a place:
  change — the place exists and is wrong: `set` it to what the instruction says.
  add    — the place is missing: `set` it, in the shape the instruction gives.
  remove — the place exists and does not belong: `remove` it, and nothing else.

Removal is the one action that destroys work, so weigh what a fix would cost
against the problem it solves. Removing the place a fix names is right when the
place is itself what is wrong. It is wrong when the problem sits inside
something larger and the instruction points at the container: taking out an
operation to correct one of its responses, or a schema to correct one of its
properties, discards everything else that was right there. When a removal
would cost more than the problem is worth, do not perform it: record it in
`skipped` with the reason, and say what the narrower place would have been.

When a fix cannot be applied — the place is not where the fix says, or the
instruction contradicts the document — make no edit for it and record it in
`skipped`; a later round can revisit it.

The rules and reference material below are the same ones the document was
built from. Use them to write what a fix asks for, and follow the same
conventions that govern the rest of the document: a $ref stands alone, an
external $ref is copied verbatim, a composition keeps its shape.
"""

_CORRECTION_USER = """\
THE DOCUMENT AS IT STANDS — the complete OpenAPI built so far. The fixes below
were written against it, and your edits are applied to it:
{document_yaml}

FIXES TO APPLY — each names a place in the document above and what to do
there:
{fixes}

THE RULES THE DOCUMENT WAS BUILT FROM — the 3GPP requirements behind it, for
writing what a fix asks for:
{applicable_rules}

RULE TYPES — what each rule type defines and how it is written:
{rule_type_guide}

OPENAPI 3.0 REFERENCE — excerpts of the OpenAPI specification itself (may be
empty):
{openapi_reference}

NOW TURN THE FIXES INTO EDITS.
  - `edits`: one per place, the narrowest place each fix touches, in the order
    to apply them.
  - `applied` / `skipped`: which fixes you carried out, and which you did not
    and why.
"""

patcher_correction_prompt = ChatPromptTemplate.from_messages([
    ("system", _CORRECTION_SYSTEM + "\n" + PRECEDENCE),
    ("human", _CORRECTION_USER),
])


# ── servers pass ──────────────────────────────────────────────────────────
# Runs once per document, and only when no rule in the bank defines `servers`.
# Reading a specification for where a service is hosted is a judgement task:
# one service states a URI template, another says only that its address comes
# from a subscription, and a pattern written for the first shape answers the
# second with a sibling service's prefix — plausible and wrong. Hence an LLM
# over the URI clauses plus RAG, rather than a parser.

_SERVERS_SYSTEM = """\
You are an expert in 3GPP technical specifications and OpenAPI 3.0 design.

Determine the `servers` entry for ONE OpenAPI document: where the service it
describes is hosted.

A resource URI splits in two. The leading part locates the SERVICE and belongs
in `servers.url`; the trailing part identifies a RESOURCE and belongs in
`paths`. The specification itself marks the boundary in how it defines each URI
variable: one defined BY REFERENCE to another clause or document (wordings such
as "See clause 4.4.2 of TS 32.158") is infrastructure and belongs to the server,
while one explained in prose ("Identifier of the targeted resource") identifies
a resource and stays in the path. Cut after the last infrastructure variable.

The paths already generated for this document tell you WHICH service it is
about — a specification often defines several, each with its own server. Prefer
the resource URI whose trailing part matches one of those paths. Ignore URIs
belonging to other services, however similar.

Return url="" when the specification declares no server for this service. That
is a real case, not a failure: a notification sink hosted on the CONSUMER side,
whose address arrives through a subscription, states no server the producer
could name. Saying so is right; borrowing another service's prefix is not.

Ground every part of your answer in the passages given. Never invent a
hostname, a version, or a variable the specification does not name. Leave a
variable's `default` empty unless the text states a value.

Write `rationale` and `description` in English, whatever language the
specification is written in: both are carried into the published document —
`rationale` becomes the note explaining a placeholder to whoever opens the
YAML — and an OpenAPI document is read by an international audience. Keep the
rationale to a few sentences, and say plainly which passage settled the
question, or why the specification states no server.
"""

_SERVERS_USER = """\
PATHS ALREADY IN THIS DOCUMENT:
{document_paths}

RESOURCE URI CLAUSES FOUND IN THE SPECIFICATION:
{uri_clauses}

CITED SPECIFICATIONS — passages of the specifications those clauses cite,
each under its own heading:
{cited_specs}

3GPP CONTEXT (retrieved passages; may be empty):
{rag_context}

Produce the PatcherServerDecision now.
"""

patcher_servers_prompt = ChatPromptTemplate.from_messages([
    ("system", _SERVERS_SYSTEM + "\n" + PRECEDENCE),
    ("human", _SERVERS_USER),
])

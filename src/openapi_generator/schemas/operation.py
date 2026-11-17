"""
Pydantic models exchanged between nodes.

Field descriptions are deliberately verbose because they double as the schema
hint sent to the LLM via `llm.with_structured_output(...)`.
"""

from typing import Any, Dict, List, Literal

from pydantic import BaseModel, Field

Action = Literal["create", "update", "keep", "discard"]
Priority = Literal["high", "medium", "low"]
# The methods a rules bank emits — see schemas.rule_types.HTTP_METHODS, which
# says why head, options and trace are left out. Spelled as a Literal here
# because structured output shows a model the values it may return, and a model
# offered a method the bank never emits will eventually return one.
HttpMethod = Literal["get", "put", "post", "delete", "patch"]


class TargetOperation(BaseModel):
    """One unit of work for the per-operation loop.

    Identifies a single OpenAPI operation (path + HTTP method) that the
    Patcher will generate, modify, or leave alone — together with which
    rules from rules_bank justify it.
    """

    path: str = Field(
        description=(
            "OpenAPI path template, exactly as it should appear under "
            "`paths` in the final document (e.g. '/items', "
            "'/items/{itemId}'). Preserve "
            "braces around path variables."
        )
    )
    method: HttpMethod = Field(
        description="Lowercase HTTP method for this operation."
    )
    action: Action = Field(
        description=(
            "What the Patcher (or Assembler) must do with this (path, method):\n"
            "  'create'  — operation absent from the legacy; build from scratch.\n"
            "  'update'  — operation exists in the legacy but rules/spec require "
            "changes.\n"
            "  'keep'    — operation exists in the legacy and rules/spec confirm "
            "it as-is.\n"
            "  'discard' — operation exists in the legacy but rules/spec show "
            "it must be removed (e.g. deprecated in a later release). Assembler drops "
            "it from the final document; Patcher is not called."
        )
    )
    source_rule_ids: List[int] = Field(
        default_factory=list,
        description=(
            "Zero-based indices into rules_bank['rules'] for every rule "
            "that grounds this operation, of any type in "
            "schemas.rule_types.RULE_TYPES. Empty list is only acceptable "
            "for 'keep'."
        ),
    )
    priority: Priority = Field(
        default="medium",
        description=(
            "Execution priority. 'high' for operations whose schemas are "
            "referenced by others (process first so $refs resolve), "
            "'medium' for standard CRUD, 'low' for auxiliary endpoints."
        ),
    )
    rationale: str = Field(
        default="",
        description=(
            "One short sentence explaining why this operation was selected "
            "and the chosen action — useful for debugging the plan."
        ),
    )


class ExtractionPlan(BaseModel):
    """Planner output — the ordered list of operations the loop will process."""

    document_summary: str = Field(
        default="",
        description=(
            "One or two sentences summarizing what API surface this plan "
            "covers (e.g. 'CRUD for Managed Object Instances over the "
            "Provisioning MnS interface')."
        ),
    )
    operations_to_generate: List[TargetOperation] = Field(
        default_factory=list,
        description=(
            "Ordered list of every (path, method) the Patcher must process. "
            "Order matters: schemas referenced by other operations should "
            "come first so that $refs resolve incrementally. Do not include "
            "duplicates. Cover all rules in rules_bank — every rule index "
            "should appear in at least one operation's source_rule_ids."
        ),
    )
    probable_gaps: List[str] = Field(
        default_factory=list,
        description=(
            "Debug aid: spec section titles (or rule descriptions) that the "
            "Planner could not associate with any TargetOperation. Useful to "
            "spot 3GPP requirements that may have been dropped."
        ),
    )


class OperationFragment(BaseModel):
    """
    A self-contained OpenAPI fragment produced by the Patcher for one operation.
    Will be merged into the final document by the Assembler.
    """

    path: str
    method: str
    paths: Dict[str, Any] = Field(default_factory=dict)
    components: Dict[str, Any] = Field(default_factory=dict)


class ValidationVerdict(BaseModel):
    """Per-fragment verdict produced by the Validator (semantic stage 2)."""

    verdict: Literal["valid", "correction", "split", "discard"]
    instruction: str = ""
    new_missing_rules: List[str] = Field(default_factory=list)


class PatcherCorrectedDocument(BaseModel):
    """What the Patcher changed in the document, applying the Validator's fixes.

    Only what changed comes back. The fixes are applied together, in one call,
    because some depend on each other — a schema added and the $ref pointing at
    it — but what is RETURNED is just the parts they touched.

    Returning the whole document is what this replaced, and the reasons are
    worth keeping. A document rewritten end to end is rewritten by a model,
    and every untouched line it restates is a line it can quietly alter, drop
    or duplicate; the defences against that (merging key by key, stripping the
    model's own report out of the YAML, refusing removals nobody asked for)
    all existed to contain a rewrite nobody wanted. The cost also grew with
    the document, so the better the pipeline got at filling it, the closer the
    correction call came to its timeout — and past it, a round returned
    nothing at all.
    """

    paths: Dict[str, Any] = Field(
        default_factory=dict,
        description=(
            "Only the path items this correction changed, keyed by path — and "
            "within each, only the methods that changed. A path left out is "
            "left alone. Empty when no fix touched `paths`."
        ),
    )
    components: Dict[str, Any] = Field(
        default_factory=dict,
        description=(
            "Only the schemas this correction changed or added, under "
            "`schemas`. A schema left out is left alone. Empty when no fix "
            "touched `components`."
        ),
    )
    applied: List[str] = Field(
        default_factory=list,
        description="Dotted path of each fix applied.",
    )
    removed: List[str] = Field(
        default_factory=list,
        description=(
            "Dotted path of everything deliberately taken out of the document, "
            "one entry per place removed, naming exactly what went and nothing "
            "above it. A place left out of the returned blocks is kept unless "
            "it is listed here, so anything meant to disappear must be named."
        ),
    )
    skipped: List[str] = Field(
        default_factory=list,
        description=(
            "Fixes left unapplied, each with its reason — the place was not "
            "where the fix said, the instruction contradicted the document, or "
            "the removal would have cost more than the problem it solved."
        ),
    )


class ValidatorFix(BaseModel):
    """One change the Patcher must make to the document.

    The Reflector says what is wrong; this says what to do about it. Each fix
    names one place and one action, so the Patcher edits the document it
    already produced instead of generating it again — regenerating risks losing
    what was already right.
    """

    action: Literal["change", "add", "remove"] = Field(
        description=(
            "'change' to correct something present, 'add' to supply something "
            "missing, 'remove' to take out what does not belong."
        )
    )
    where: str = Field(
        description=(
            "Dotted path to the place to edit, e.g. "
            "'paths./x.post.responses.204'. For 'add', the path the new item "
            "will occupy once it exists."
        )
    )
    instruction: str = Field(
        description=(
            "What to do, precisely enough to act on without re-reading the "
            "analysis: the value to write, the field to drop, the shape to "
            "give what is added."
        )
    )
    rule_ids: List[int] = Field(
        default_factory=list,
        description="Rules this fix answers to, when any do.",
    )


class ValidatorVerdict(BaseModel):
    """The Validator's decision about the document, and the fixes it calls for."""

    fixes: List[ValidatorFix] = Field(
        default_factory=list,
        description="Every change to make, most important first.",
    )
    summary: str = Field(
        default="",
        description="One or two sentences on the state of the document.",
    )


class ReflectorIssue(BaseModel):
    """One thing the Reflector found wrong with, or missing from, a fragment.

    It states the problem, not the fix: turning this into an instruction the
    Patcher can act on is the Validator's job.
    """

    where: str = Field(
        description=(
            "Dotted path to the offending place, e.g. "
            "'paths./x.post.responses.204' or "
            "'components.schemas.Foo.properties.bar'. Name the fragment as a "
            "whole only for a problem belonging to no single part."
        )
    )
    problem: str = Field(description="What is wrong or missing, in one sentence.")
    severity: Literal["error", "warning"] = Field(
        default="error",
        description=(
            "'error' when the document is wrong — invalid OpenAPI, or "
            "contradicting a rule. 'warning' when it is valid but weaker than "
            "it should be, such as a response carrying no description."
        ),
    )
    rule_ids: List[int] = Field(
        default_factory=list,
        description="Indices of the rules bearing on this issue, when any do.",
    )


class ReflectorReview(BaseModel):
    """The Reflector's reading of one generated fragment.

    Two passes over the same fragment: each part on its own — does this
    parameter, this response, this schema hold up against the rule behind it —
    and then the fragment as a whole, where the questions are about coherence
    and completeness rather than about any single part.
    """

    issues: List[ReflectorIssue] = Field(
        default_factory=list,
        description="Everything wrong or missing, most serious first.",
    )
    unapplied_rule_ids: List[int] = Field(
        default_factory=list,
        description=(
            "Rules given to this operation that the fragment does not reflect "
            "anywhere. Empty when every rule was applied."
        ),
    )
    ungrounded: List[str] = Field(
        default_factory=list,
        description=(
            "Dotted paths to parts of the fragment that no rule and no legacy "
            "fragment accounts for — invented rather than derived."
        ),
    )
    summary: str = Field(
        default="",
        description="One or two sentences on the state of this fragment.",
    )


class PlannerPass1Verdict(BaseModel):
    """
    Verdict returned by the Planner Pass 1 (per legacy operation).

    The Planner looks at a single legacy (path, method), the candidate rules
    pre-filtered for it, plus 3GPP and OpenAPI-reference RAG chunks, and
    decides what to do with it in the final document.
    """

    action: Action = Field(
        description=(
            "'keep' if the legacy fragment already satisfies every relevant "
            "rule and the spec confirms it; 'update' if rules/spec require "
            "changes on top of the legacy; 'discard' if rules/spec indicate "
            "the operation must be removed (deprecated, replaced)."
        )
    )
    source_rule_ids: List[int] = Field(
        default_factory=list,
        description=(
            "Subset of the candidate rule indices that DO apply to this "
            "operation. Indices from the candidate table only; never invent."
        ),
    )
    rationale: str = Field(
        default="",
        description="One short sentence justifying the chosen action.",
    )


class PlannerPass2Op(BaseModel):
    """
    Pass 2 verdict for ONE group of residual rules.

    Two destinations are allowed:
      - 'new'    : the rules describe an operation that did NOT exist in the
                   legacy. The Planner emits a new TargetOperation with
                   action='create' using path/method/priority below.
      - 'attach' : the rules actually belong to an operation already in the
                   plan (typically a Pass-1 entry from the legacy). The
                   Planner appends `source_rule_ids` to that existing
                   operation; `attach_to_index` points at it.
    """

    destination: Literal["new", "attach"] = Field(
        description=(
            "'new' → emit a new TargetOperation with action='create'. "
            "'attach' → append source_rule_ids to operations_plan[attach_to_index]."
        )
    )
    path: str = Field(
        default="",
        description="Required when destination='new'; ignored otherwise.",
    )
    method: Literal["get", "put", "post", "delete", "patch", ""] = Field(
        default="",
        description="Required when destination='new'; ignored otherwise.",
    )
    attach_to_index: int = Field(
        default=-1,
        description=(
            "Required when destination='attach'. Zero-based index into the "
            "operations_plan list shown to the LLM."
        ),
    )
    source_rule_ids: List[int] = Field(
        default_factory=list,
        description=(
            "Subset of the candidate rule indices that truly apply to the "
            "chosen destination."
        ),
    )
    priority: Priority = Field(default="medium")
    rationale: str = Field(default="")


class PlannerSchemaAttachment(BaseModel):
    """
    Pass 2 Phase C verdict: which operations in the current plan should
    receive the rule indices that describe properties of one schema.

    The LLM sees the schema name, its grouped schema_property rules, and
    the current plan. It returns the indices of operations whose request
    body / response / parameters use that schema.
    """

    attach_to_indices: List[int] = Field(
        default_factory=list,
        description=(
            "Zero-based indices into operations_plan whose operations use "
            "this schema (e.g. via $ref in requestBody or responses). "
            "Empty list means no operation in the plan uses the schema — "
            "Planner records every rule index as a probable gap."
        ),
    )
    rationale: str = Field(default="")


class LoaderDocumentMetadata(BaseModel):
    """What a specification's cover page says about the document itself.

    Read by an LLM rather than parsed: the cover survives conversion from PDF
    or DOCX in whatever shape the converter produces — a Markdown table, a run
    of loose lines — so the values are stated plainly but never in a
    predictable position. Every field is optional; report only what the page
    actually says, and leave the rest empty rather than inventing it.
    """

    number: str = Field(
        default="",
        description=(
            "Specification number as printed: two digits, a dot, three digits. "
            "Digits and dot only."
        ),
    )
    version: str = Field(
        default="",
        description="Document version as printed: three numbers separated by dots. No leading 'V'.",
    )
    release: str = Field(
        default="", description="Release number alone: the N of '(Release N)'."
    )
    subject: str = Field(
        default="",
        description=(
            "What this document is about, in its own words — the title line "
            "naming the subject, not the organisation or the working group."
        ),
    )
    copyright: str = Field(
        default="",
        description=(
            "The copyright notice as one line, from the © through the rights "
            "reservation, exactly as worded."
        ),
    )
    service_title: str = Field(
        default="",
        description=(
            "How the document should name the service the target identifies: "
            "the full name the passages write for it, or the short name "
            "itself when they never write it out. Empty when no target was "
            "given, or when the target names no service this specification "
            "defines."
        ),
    )
    service_recognised: bool = Field(
        default=True,
        description=(
            "Whether the passages show this specification defining the "
            "service the target names. False when they do not — a target that "
            "belongs to another specification, or is misspelt, must not be "
            "answered with a plausible name. True when no target was given, "
            "since there is then nothing to contradict."
        ),
    )
    services_defined: List[str] = Field(
        default_factory=list,
        description=(
            "The services this specification defines, as the passages name "
            "them. Reported so a target that matches none can be answered "
            "with the alternatives instead of a guess."
        ),
    )


class PatcherServerVariable(BaseModel):
    """One variable of a Server Object's URL template."""

    name: str = Field(description="Variable name, matching a {placeholder} in the url.")
    default: str = Field(
        default="",
        description=(
            "Value the specification states for this variable. Empty when the "
            "normative text names the variable without giving a value — do not "
            "invent one."
        ),
    )
    description: str = Field(
        default="",
        description="How the specification defines the variable, in its own words.",
    )


class PatcherServerDecision(BaseModel):
    """Where the service described by this document is hosted.

    Produced by the servers pass, which reads the specification's URI clauses
    and RAG context — the generator owns this block rather than taking it from
    the rules bank. `url` empty means the specification declares no server for
    this service — a notification sink addressed through a subscription, say —
    and the caller falls back to a marked placeholder rather than a plausible
    guess.
    """

    url: str = Field(
        default="",
        description=(
            "Server URL template, e.g. '{Root}/SomeService/{Version}'. Include "
            "only the part that locates the service; anything identifying a "
            "resource belongs to paths, not here. Empty when the specification "
            "states no server for this document."
        ),
    )
    variables: List[PatcherServerVariable] = Field(
        default_factory=list,
        description="One entry per {placeholder} appearing in url.",
    )
    description: str = Field(
        default="",
        description="Short note on where the service is hosted, when the spec says.",
    )
    rationale: str = Field(
        default="",
        description="Which passage settled it, or why the spec states no server.",
    )


class PlannerUngroupedMapping(BaseModel):
    """
    Pass 2 epilogue: bulk-mapping for rules whose openapi_object did not
    expose a (path, method) so the deterministic grouping could not place
    them. One LLM call receives all ungrouped rules + the current plan and
    decides, per rule, the best attachment.
    """

    class Entry(BaseModel):
        rule_index: int = Field(description="Ungrouped rule index from the input list.")
        attach_to_index: int = Field(
            default=-1,
            description=(
                "Operation index in the plan to attach this rule to. Use -1 "
                "when no operation is a plausible fit (Planner records it as "
                "a probable gap)."
            ),
        )

    assignments: List[Entry] = Field(default_factory=list)

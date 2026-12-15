"""
Shared state for the OpenAPI generation graph.

Loop unit: one piece of the document (PROBLEMS P32) — a schema, a security
scheme, an operation, the parameters a path shares, or a callback. The graph
writes the pieces in order, one Patcher call each, and the code places each at
its address; the assembled document is then reviewed and corrected by edits.

Field ownership (which node writes what):
    spec_doc_path, rules_bank, legacy_openapi, openapi_target_path
                                          ← Loader inputs
    parsed_spec_sections                  ← Loader (parses spec markdown)
    operations_plan                       ← Planner
    current_op_idx, op_iteration_count    ← managed by Patcher/Assembler
    current_fragment                      ← Patcher
    reflected_fragment, fragment_reflection
                                          ← Reflector
    validation_errors, validator_op_reflection, validated_fragments_by_op
                                          ← Validator
    final_openapi, final_output_path      ← Assembler
    messages                              ← LangGraph (managed)
"""

from typing import Annotated, Any, Dict, List, Optional, TypedDict

from langgraph.graph.message import add_messages


class OpenAPIGenState(TypedDict, total=False):
    # ── Inputs ────────────────────────────────────────────────
    spec_doc_path: str                    # path to the 3GPP markdown spec (e.g. 28532-i00.md)
    rules_bank: Dict[str, Any]            # parsed rules_bank JSON for this spec
    legacy_openapi: Optional[Dict[str, Any]]   # parsed legacy OpenAPI YAML (optional)
    # Short name of the management service this document covers (e.g. ProvMnS).
    # A specification defines several and this document covers one, so the name
    # settles what info.title says. Empty when the run did not name one.
    target_mns: str
    # info.version chosen by the user (--info-version). Empty: the version on
    # the specification's cover, which is the specification's, not always the
    # one of the service's own OpenAPI document (PROBLEMS P46).
    info_version: str
    openapi_target_path: str             # where the final YAML will be saved

    # ── Loader output ─────────────────────────────────────────
    # Sections parsed from spec_doc_path: [{section_id, title, content}]
    parsed_spec_sections: List[Dict[str, Any]]
    # Qdrant collection holding this run's specification, created by the Loader
    # and dropped by the finish node. A run whose indexing fails stops in the
    # Loader, so a node never runs without it.
    spec_collection: str
    # What every search of the shared 3GPP corpus leaves out: the annexes of the
    # specification being generated, which hold its finished OpenAPI documents
    # (rag.retriever.target_annex_exclusion; PROBLEMS P24).
    rag_exclude: List[Dict[str, Any]]
    # Known errors of the rules bank for this specification, from the project's
    # document (utils.known_errors; PROBLEMS P40). [] when it has none.
    known_errors: List[Dict[str, Any]]

    # ── Planner output ────────────────────────────────────────
    # The pieces to write, ordered: schemas, security schemes, operations, the
    # parameters of each path, callbacks. Each item (schemas.operation.TargetOperation):
    #   {
    #     "kind": "schema" | "security" | "operation" | "path" | "callback",
    #     "name": "<schema, scheme or callback name>",   # empty otherwise
    #     "path": "/{className}={id}",                   # empty for schema/security
    #     "method": "put",                               # operation, callback
    #     "action": "create" | "update" | "keep" | "discard",
    #     "source_rule_ids": [int, ...],     # this piece's rules, indices into rules_bank["rules"]
    #     "priority": "high" | "medium" | "low",
    #   }
    operations_plan: List[Dict[str, Any]]
    # The whole ExtractionPlan dump, probable_gaps included: the rules the
    # Planner could not place on any operation. Declared because LangGraph
    # drops any update key the state does not declare — this one used to
    # vanish, and with it the only record of the rules lost before generation.
    extraction_plan: Dict[str, Any]

    # ── Per-operation loop control ────────────────────────────
    current_op_idx: int
    op_iteration_count: int

    # ── Patcher output (per operation) ────────────────────────
    # The current piece placed at its address by the code (utils.pieces):
    #   {
    #     "paths": {"<path>": {"<method>": {...}}},
    #     "components": {"schemas": {...}, "parameters": {...}, ...},
    #   }
    current_fragment: Dict[str, Any]

    # What the Patcher retrieved to write each operation, kept for the
    # Reflector: reviewing a fragment against a different context than the one
    # it was written from is how a sound fragment comes to look wrong.
    #   {"<method> <path>": {"rag_context": str, "openapi_reference": str}}
    op_context: Dict[str, Any]

    # ── Reflector output ──────────────────────────────────────
    reflected_fragment: Dict[str, Any]
    fragment_reflection: Dict[str, Any]   # Phase-2 completeness analysis (input to Validator stage 3)

    # ── Validator output ──────────────────────────────────────
    # validation_errors items:
    #   {"error_type": "correction"|"discard"|"split", "stage": str, "instruction": str, "ref": str}
    validation_errors: List[Dict[str, Any]]
    # Validator's final per-op instruction back to the Patcher on retry:
    validator_op_reflection: Dict[str, Any]
    # Compact summary of accepted fragments so far (for Reflector context):
    validated_fragments_by_op: Dict[str, Any]

    # ── Shape check (utils.document_shape) ────────────────────
    # Content the Assembler or the Patcher's correction kept out of the document
    # because it sat where OpenAPI 3.0 does not allow it:
    #   {"where": dotted path, "problem": the rule it breaks, "content": what came}
    # Accumulates until the Reflector reads it; the Reflector passes it on to the
    # Validator and clears it, so each error is reviewed once.
    shape_errors: List[Dict[str, Any]]

    # ── Assembler output ──────────────────────────────────────
    final_openapi: Dict[str, Any]         # accumulated full OpenAPI doc
    final_output_path: str                # written file path

    # ── LangGraph-managed conversation history (for streaming/UX) ─
    messages: Annotated[List[Dict[str, Any]], add_messages]

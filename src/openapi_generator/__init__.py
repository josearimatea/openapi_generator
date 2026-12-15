"""
OpenAPI generation pipeline: from a 3GPP specification and its rules bank to
the OpenAPI document of one management service (MnS).

Inputs:
    - the specification, as Markdown (e.g. 28532-i20.md);
    - rules_bank.json, the rules produced by the openapi_rulesbank repo;
    - the target MnS (e.g. ProvMnS): a specification defines several;
    - optionally, a legacy OpenAPI document to start from.

Context comes from Qdrant: this specification indexed in its own collection
for the run, the shared 3GPP corpus without it and without its annexes, and an
OpenAPI 3.0 reference collection.

Output: the OpenAPI YAML of the MnS, with an `x-ai-generation` block recording
how it was made.

The graph builds the document one piece at a time (a schema, an operation, a
callback...), each written by one Patcher call and placed by code; then it
reviews the whole document and corrects it by edits, for at most three rounds.
See graph/openapi_gen_graph.py and NODES.md.
"""

from openapi_generator.graph.openapi_gen_graph import build_openapi_gen_graph

__all__ = ["build_openapi_gen_graph"]

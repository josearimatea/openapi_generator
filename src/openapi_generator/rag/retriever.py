"""
Optional semantic retrieval from the 3GPP Qdrant collection.

Design:
  - If Qdrant is unreachable OR the collection does not exist, retrieval
    returns []. A run never gets that far: the Loader stops it at the start
    when a collection it reads is unavailable (nodes.loader._require_retrieval).
  - Two retrieval modes:
      * filters provided → vector similarity with metadata filter pinning
                           release/series/spec.
      * no filters       → plain vector similarity over the whole collection.

Both modes go through qdrant_3gpp_rag.retrieve, the search every repository
shares: hybrid (dense + BM25) when the collection holds the sparse vector, and
filter keys resolved against the payload's "metadata." prefix. No LLM-driven
SelfQuery here (llm is never passed).

The Retriever protocol below is what build_openapi_gen_graph(retriever=...)
accepts when callers want to plug a different vector store entirely.

The shared corpus indexes every specification with its annexes, and a 3GPP
specification's annex holds its finished OpenAPI documents — the very document
this pipeline generates. A node never reads the annex of the specification it
is generating (PROBLEMS P24): `target_annex_exclusion` names it from the
specification's file, and `excluding` passes it to the retriever as the
`exclude` of qdrant_3gpp_rag.retrieve. Annexes of other specifications stay: one
can be the only definition of a type this document imports.
"""

import inspect
import re
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Protocol

from openapi_generator.config import get_logger
from openapi_generator.config.settings import DEFAULT_RETRIEVE_K, QDRANT_COLLECTION
from openapi_generator.rag.qdrant_factory import collection_available, get_factory

logger = get_logger(__name__)


class Retriever(Protocol):
    """Minimal retriever contract — anything callable with this signature works."""

    def __call__(
        self,
        query: str,
        k: int = DEFAULT_RETRIEVE_K,
        filters: Optional[Dict[str, Any]] = None,
        exclude: Optional[List[Dict[str, Any]]] = None,
    ) -> List[str]: ...


# A 3GPP specification file is named <number>-<version>: "28532-i20",
# "36521-3-i20". The corpus stores the number as `spec_number`.
_SPEC_FILE = re.compile(r"^(\d{5}(?:-\d+)?)-[0-9a-z]\d{2}(?![0-9a-z])", re.IGNORECASE)


def target_annex_exclusion(spec_doc_path: str) -> List[Dict[str, Any]]:
    """The `exclude` that keeps the generated specification's annexes out.

    By number, not by file: another version of the same specification carries
    an annex with the same documents. Empty when the file name is not a 3GPP
    one — then there is no number to exclude by.
    """
    match = _SPEC_FILE.match(Path(spec_doc_path or "").stem)
    return [{"spec_number": match.group(1), "annex": True}] if match else []


def excluding(retriever: Optional[Callable], exclude: Optional[List[Dict[str, Any]]]):
    """`retriever` with `exclude` applied to every call.

    A retriever plugged in by the caller that takes no `exclude` is returned as
    it is, with a warning: what it searches is the caller's to filter.
    """
    if retriever is None or not exclude:
        return retriever
    try:
        params = inspect.signature(retriever).parameters.values()
    except (TypeError, ValueError):
        params = []
    if not any(p.name == "exclude" or p.kind is p.VAR_KEYWORD for p in params):
        logger.warning(
            "RAG → the retriever takes no 'exclude'; the generated specification's "
            "annex is not filtered out of what it returns"
        )
        return retriever

    def search(query: str, k: int = DEFAULT_RETRIEVE_K,
               filters: Optional[Dict[str, Any]] = None) -> List[str]:
        return retriever(query, k=k, filters=filters, exclude=exclude)

    return search


def _format_doc(doc: Any) -> str:
    md = getattr(doc, "metadata", None) or {}
    header = (
        f"release:     {md.get('release', 'unknown')}\n"
        f"series:      {md.get('series', 'unknown')}\n"
        f"spec:        {md.get('spec', 'unknown')}\n"
        f"chunk_index: {md.get('chunk_index', 'unknown')}\n\n"
    )
    return header + (doc.page_content or "").strip()


def get_relevant_chunks(
    query: str,
    k: int = DEFAULT_RETRIEVE_K,
    filters: Optional[Dict[str, Any]] = None,
    llm: Optional[Any] = None,
    exclude: Optional[List[Dict[str, Any]]] = None,
) -> List[str]:
    """
    Retrieve formatted 3GPP chunks for a query. Returns [] if RAG is unavailable.

    Args:
        query: natural-language search string.
        k: number of chunks to return.
        filters: optional metadata filter dict, e.g. {"release": "Rel-18"}.
        exclude: groups of metadata conditions to leave out, e.g.
             [{"spec_number": "28532", "annex": True}] (see target_annex_exclusion).
        llm: accepted for API uniformity with other retrievers, but ignored —
             this retriever never calls an LLM (no SelfQuery).
    """
    if not collection_available(QDRANT_COLLECTION):
        logger.info(
            f"RAG skipped: collection '{QDRANT_COLLECTION}' unavailable. "
            "Returning [] — node will proceed without context."
        )
        return []

    try:
        from qdrant_3gpp_rag import retrieve

        docs = retrieve(
            query, factory=get_factory(), collection_name=QDRANT_COLLECTION,
            k=k, filters=filters or None, exclude=exclude or None,
        ).docs
    except Exception as e:
        logger.warning(f"RAG query failed ({type(e).__name__}: {e}) — returning []")
        return []

    logger.info(f"RAG retrieved {len(docs)} chunks for query={query!r}")
    return [_format_doc(doc) for doc in docs]

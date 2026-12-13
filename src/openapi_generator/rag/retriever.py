"""
Semantic retrieval of 3GPP text, from two sources as openapi_rulesbank does it.

  - THIS specification — the one being generated — from its own collection,
    indexed by the Loader from the exact version processed, normative text
    only (rag.spec_index). Its annexes, which hold the finished OpenAPI
    documents, were never indexed.
  - The OTHER specifications, from the shared corpus: the first collection of
    GPP_CORPUS_COLLECTIONS that exists, with the specification being generated
    left out entirely (any version). The corpus may hold it in another release,
    whose text can contradict the one processed.

`two_source` searches both and marks where each passage comes from; it is what
the nodes use when no retriever is plugged in (`node_retriever`). It replaces a
single search of the 28-series collection that left out only the annex of the
specification (P24): the probe of 13/Dec showed that search answering mostly
from the specification itself, and the whole release, searched alone, answering
with other series — a PatchItem of TS 29.571 for ours (PROBLEMS P31).

A retriever plugged in by the caller (build_openapi_gen_graph(retriever=...))
searches the caller's own store: it is given `rag_exclude`, the annex of the
specification, through `excluding`, as before.

Every search goes through qdrant_3gpp_rag.retrieve, the search every repository
shares: hybrid (dense + BM25) when the collection holds the sparse vector, and
filter keys resolved against the payload's "metadata." prefix. No LLM here.
"""

import inspect
import re
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Protocol

from openapi_generator.config import get_logger
from openapi_generator.config.settings import DEFAULT_RETRIEVE_K, GPP_CORPUS_COLLECTIONS
from openapi_generator.rag import qdrant_factory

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


def corpus_collection() -> str:
    """The first collection of GPP_CORPUS_COLLECTIONS that exists, or ""."""
    for name in GPP_CORPUS_COLLECTIONS:
        if qdrant_factory.collection_available(name):
            return name
    return ""


def target_spec_number(spec_doc_path: str = "", rag_exclude: Optional[List[Dict[str, Any]]] = None) -> str:
    """The corpus spec_number of the specification being generated ("28532"), or ""."""
    for group in rag_exclude or target_annex_exclusion(spec_doc_path):
        if group.get("spec_number"):
            return str(group["spec_number"])
    return ""


def get_relevant_chunks(
    query: str,
    k: int = DEFAULT_RETRIEVE_K,
    filters: Optional[Dict[str, Any]] = None,
    llm: Optional[Any] = None,
    exclude: Optional[List[Dict[str, Any]]] = None,
) -> List[str]:
    """
    Retrieve formatted chunks of the shared corpus for a query. [] if unavailable.

    Args:
        query: natural-language search string.
        k: number of chunks to return.
        filters: optional metadata filter dict, e.g. {"spec_number": "32158"}.
        exclude: groups of metadata conditions to leave out, e.g.
             [{"spec_number": "28532"}].
        llm: accepted for API uniformity with other retrievers, but ignored —
             this retriever never calls an LLM (no SelfQuery).
    """
    collection = corpus_collection()
    if not collection:
        logger.info(
            f"RAG skipped: no corpus collection among {GPP_CORPUS_COLLECTIONS}. "
            "Returning [] — node will proceed without context."
        )
        return []

    try:
        from qdrant_3gpp_rag import retrieve

        docs = retrieve(
            query, factory=qdrant_factory.get_factory(), collection_name=collection,
            k=k, filters=filters or None, exclude=exclude or None,
        ).docs
    except Exception as e:
        logger.warning(f"RAG query failed ({type(e).__name__}: {e}) — returning []")
        return []

    logger.info(f"RAG retrieved {len(docs)} chunks from {collection} for query={query!r}")
    return [_format_doc(doc) for doc in docs]


def _ts(number: str) -> str:
    return f"TS {number[:2]}.{number[2:]}" if len(number) >= 5 else f"TS {number}"


def two_source(spec_collection: str, target_number: str) -> Callable[..., List[str]]:
    """A retriever over this specification and the other ones, each passage marked.

    For a query and k: k passages of this specification, from its own
    collection, then k // 2 (at least one) of the other specifications, from
    the corpus with this one left out. Fewer from the corpus because its
    passages are background and the probe of 13/Dec showed them noisier —
    other series, and types of the same name defined differently.

    No annex of any specification is read: the project's decision is to read
    normative text only — an annex holds a finished OpenAPI document, the
    generated specification's own being the answer (P24).

    Without its own collection, or without a number to leave out, it falls
    back to the corpus, annexes left out: leaving the whole specification out
    with nothing in its place would take its text away.
    """
    def search(query: str, k: int = DEFAULT_RETRIEVE_K,
               filters: Optional[Dict[str, Any]] = None) -> List[str]:
        from openapi_generator.rag.spec_index import spec_passages

        own = spec_passages(query, spec_collection, k=k) if spec_collection else []
        if not (spec_collection and target_number):
            return get_relevant_chunks(query, k=k, filters=filters, exclude=[{"annex": True}])
        name = _ts(target_number)
        marked = [f"[{name} — the specification being generated]\n{p.strip()}" for p in own]
        # No annex of any specification: the decision of the project is to
        # read normative text only (their annexes are finished OpenAPI files).
        others = get_relevant_chunks(query, k=max(1, k // 2), filters=filters,
                                     exclude=[{"spec_number": target_number}, {"annex": True}])
        marked += [f"[another 3GPP specification, background below the rules]\n{p}" for p in others]
        return marked

    return search


def node_retriever(state: dict, plugged: Optional[Callable] = None) -> Optional[Callable]:
    """The retriever a node searches with.

    The caller's, when one was plugged in, with the annex of this
    specification left out (`excluding`); otherwise `two_source`, over this
    run's own collection and the corpus.
    """
    if plugged is not None:
        return excluding(plugged, state.get("rag_exclude"))
    return two_source(
        state.get("spec_collection") or "",
        target_spec_number(state.get("spec_doc_path") or "", state.get("rag_exclude")),
    )

"""
Index the specification being processed into a collection that lasts one run.

The permanent collections hold the 3GPP corpus and the OpenAPI reference —
background knowledge, the same for every run. This one holds the document at
hand, and exists because some questions can only be answered from it: what the
specification calls the service it defines, where it says the service is
hosted. Those answers are stated once, in prose, somewhere among hundreds of
sections, and nothing about their position is predictable.

Searching the text for them directly does not work, and the ways it fails are
instructive. The short name a run is given appears mostly inside URI templates
and mapping tables, which identify the service without ever expanding it; the
full name appears in the prose of the clauses that define it, rarely in the
same sentence. A pattern tuned until it finds one specification's phrasing is
tuned to that specification, and the next one words it differently — which is
the failure that looks like success in testing.

So the document is indexed and queried by meaning, like any other corpus. The
collection is created per run under a unique name and dropped when the run
ends; nothing persists, and two runs never share one.

A run that raises never reaches the graph's finish node, and its caller never
learns the collection's name (PROBLEMS P23). So this module keeps the names it
created and has not dropped yet, for the process that created them:
`drop_live_spec_collections` removes them all — the CLI calls it whatever the
outcome, and it is registered to run when the process exits, for a host that
builds the graph itself.

What is indexed is the text the Loader has already reduced to normative
sections — no contents listing, no annexes. That matters more here than
anywhere else in the pipeline: a 3GPP specification closes with the finished
OpenAPI documents, and a similarity search for a service name would rank that
annex's `title:` line first of all. The generator would then retrieve its own
target and report it as a reading of the specification.
"""

import atexit
import uuid
from typing import Any, Dict, List, Set

from openapi_generator.config import get_logger
from openapi_generator.config.settings import (
    EMBEDDING_DIM,
    SPEC_CHUNK_OVERLAP,
    SPEC_CHUNK_SIZE,
    SPEC_COLLECTION_PREFIX,
    SPEC_RETRIEVE_CHUNKS,
)
from openapi_generator.rag.qdrant_factory import _get_qdrant_client, get_factory

logger = get_logger(__name__)

# Collections this process created and has not dropped yet.
_LIVE: Set[str] = set()


def _store(collection_name: str) -> Any:
    """A vector store bound to one of this run's collections, dense-only: they
    are created below with a dense vector only."""
    return get_factory().get_vector_store(collection_name, sparse_vector_name=None)


def _index_like_the_corpus(collection_name: str, doc_text: str) -> int:
    """Index the specification as the shared corpus and openapi_rulesbank do.

    qdrant_3gpp_rag cuts it one chunk per clause (or per part of a long one),
    tables kept whole, the heading path at the start of each chunk, and the
    clause, title, `defines` and `annex` in its metadata; ids come from the
    content, so an identical chunk is written once. The collection holds a BM25
    sparse vector beside the dense one, and a search fuses both rankings: the
    dense one alone missed exact names, and the splitter of 1000 characters
    with overlap returned the same clause three times (13/Dec, PROBLEMS P31).
    Annexes are left out — the annex of this specification is the document
    being generated.
    """
    from qdrant_3gpp_rag import index_segments
    from qdrant_3gpp_rag.spec_sections import chunk_spec_sections

    segments = chunk_spec_sections(doc_text, include_annexes=False)
    if not segments:
        return 0
    return index_segments(
        segments, factory=get_factory(), collection_name=collection_name,
        chunk_size=None, embedding_dim=EMBEDDING_DIM, hybrid=True,
    )


def index_spec_sections(sections: List[Dict[str, Any]], doc_text: str = "") -> str:
    """Index the specification into a fresh collection. Returns its name.

    With `doc_text` (the normative text the Loader read), as the corpus is
    indexed (_index_like_the_corpus); without it, the parsed sections, dense
    only, as before.

    Returns "" when Qdrant is unreachable or nothing could be indexed, and
    drops whatever it had created; the Loader then stops the run.
    """
    if not sections and not doc_text:
        return ""
    if doc_text:
        collection_name = f"{SPEC_COLLECTION_PREFIX}{uuid.uuid4().hex[:12]}"
        _LIVE.add(collection_name)   # from here on it is this process's to drop
        try:
            written = _index_like_the_corpus(collection_name, doc_text)
            if not written:
                drop_spec_collection(collection_name)
                return ""
            logger.info(f"Indexed {written} chunk(s), hybrid, into '{collection_name}'")
            return collection_name
        except Exception as e:
            logger.warning(f"Spec indexing failed ({type(e).__name__}: {e})")
            drop_spec_collection(collection_name)
            return ""

    from langchain_core.documents import Document
    from langchain_text_splitters import RecursiveCharacterTextSplitter
    from qdrant_client.models import Distance, VectorParams

    collection_name = f"{SPEC_COLLECTION_PREFIX}{uuid.uuid4().hex[:12]}"
    try:
        client = _get_qdrant_client()
        if client.collection_exists(collection_name):
            client.delete_collection(collection_name)
        client.create_collection(
            collection_name=collection_name,
            vectors_config={
                "text-dense": VectorParams(
                    size=EMBEDDING_DIM, distance=Distance.COSINE
                )
            },
        )
        _LIVE.add(collection_name)   # from here on it is this process's to drop

        # The title travels with the body of its own chunk. A clause names the
        # service in its heading as often as in its text, and a chunk carrying
        # only the text loses that.
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=SPEC_CHUNK_SIZE, chunk_overlap=SPEC_CHUNK_OVERLAP
        )
        documents: List[Any] = []
        for section in sections:
            title = (section.get("title") or "").strip()
            content = (section.get("content") or "").strip()
            if not content:
                continue
            for chunk in splitter.split_text(content):
                documents.append(
                    Document(
                        page_content=f"{title}\n\n{chunk}" if title else chunk,
                        metadata={
                            "section_id": section.get("section_id", ""),
                            "title": title,
                        },
                    )
                )

        if not documents:
            drop_spec_collection(collection_name)
            return ""

        _store(collection_name).add_documents(documents)

        logger.info(
            f"Indexed {len(documents)} chunk(s) from {len(sections)} section(s) "
            f"into '{collection_name}'"
        )
        return collection_name
    except Exception as e:
        logger.warning(f"Spec indexing failed ({type(e).__name__}: {e})")
        drop_spec_collection(collection_name)
        return ""


def spec_passages(
    query: str, collection_name: str, k: int = SPEC_RETRIEVE_CHUNKS
) -> List[str]:
    """Passages of this specification most relevant to `query`; [] without a collection."""
    if not collection_name or not query.strip():
        return []
    try:
        client = _get_qdrant_client()
        if not client.collection_exists(collection_name):
            logger.warning(
                f"Spec collection '{collection_name}' is gone — skipping spec RAG."
            )
            return []
        from qdrant_3gpp_rag import retrieve

        # Hybrid when the collection holds the sparse vector, with a stable order.
        docs = retrieve(query, factory=get_factory(), collection_name=collection_name, k=k).docs
        return [d.page_content for d in docs]
    except Exception as e:
        logger.warning(f"Spec search failed ({type(e).__name__}: {e})")
        return []


def search_spec(
    query: str, collection_name: str, k: int = SPEC_RETRIEVE_CHUNKS
) -> str:
    """Passages of this specification most relevant to `query`.

    Returns them joined for prompt injection, or "" when there is no
    collection to search — a caller then works with what it already has
    rather than failing.
    """
    return "\n\n---\n\n".join(spec_passages(query, collection_name, k))


def drop_spec_collection(collection_name: str) -> None:
    """Remove the run's collection. Never raises: cleanup must not fail a run."""
    if not collection_name:
        return
    try:
        client = _get_qdrant_client()
        if client.collection_exists(collection_name):
            client.delete_collection(collection_name)
            logger.info(f"Dropped spec collection '{collection_name}'")
        _LIVE.discard(collection_name)
    except Exception as e:
        logger.warning(f"Could not drop '{collection_name}' ({type(e).__name__}: {e})")


def drop_live_spec_collections() -> None:
    """Remove every collection this process created and has not dropped.

    What a run that raised leaves behind: the finish node never ran, and the
    caller does not know the name. Never raises.
    """
    for name in sorted(_LIVE):
        drop_spec_collection(name)


atexit.register(drop_live_spec_collections)

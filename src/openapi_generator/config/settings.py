"""
Settings — values pulled from .env, no side effects beyond load_dotenv().

The package is intended to be reusable: callers may override the LLM and the
retriever via build_openapi_gen_graph(llm=..., retriever=...). When nothing is
injected, these settings provide the defaults.

Filesystem paths live in `paths.py` and are re-exported here for convenience.
"""

import os
import time

from dotenv import load_dotenv

from .paths import *  # noqa: F401,F403 — re-export ROOT, DATA_DIR, TEST_*_PATH, etc.

load_dotenv()

# ── Run clock ─────────────────────────────────────────────────────
# Set when settings first load, which every run does before anything else, so
# how long a generation took needs no clock started or stopped by hand.
STARTED_AT = time.perf_counter()


def runtime_seconds() -> float:
    """Seconds since this run began."""
    return time.perf_counter() - STARTED_AT

# ── LLM ───────────────────────────────────────────────────────────
# Both providers speak the OpenAI chat-completions protocol, so the only
# difference is which key and base URL the client is built with. "openai"
# leaves the base URL unset and lets the SDK use its own default.
PROVIDER = os.getenv("OPENAPI_GEN_PROVIDER", "openai").strip().lower()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
OPENROUTER_BASE_URL = os.getenv(
    "OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1"
)
# OpenRouter attributes usage to an app when these are sent; both optional.
OPENROUTER_SITE_URL = os.getenv("OPENROUTER_SITE_URL", "")
OPENROUTER_APP_NAME = os.getenv("OPENROUTER_APP_NAME", "openapi-generator")

MODEL = os.getenv("OPENAPI_GEN_MODEL", "gpt-4.1-mini")
TEMPERATURE = float(os.getenv("OPENAPI_GEN_TEMPERATURE", "0"))
# "none" and empty both mean OMIT the reasoning parameter, letting the model do
# whatever it does by default. That is not the same as switching reasoning off:
# openapi_rulesbank measured the disable flag producing worse answers than
# leaving the parameter out, on the same prompt at temperature 0.
REASONING_EFFORT = os.getenv("OPENAPI_GEN_REASONING_EFFORT", "none").strip().lower()

# A node that hangs stalls the whole run, and a plan has one call per operation.
LLM_REQUEST_TIMEOUT = int(os.getenv("OPENAPI_GEN_LLM_TIMEOUT", "60"))
LLM_MAX_RETRIES = int(os.getenv("OPENAPI_GEN_LLM_MAX_RETRIES", "2"))

# ── Qdrant (RAG — optional) ───────────────────────────────────────
QDRANT_HOST = os.getenv("QDRANT_HOST", "localhost")
QDRANT_PORT = int(os.getenv("QDRANT_PORT", "6333"))
# The shared 3GPP corpus (PROBLEMS P31): the first of these that exists, as
# openapi_rulesbank's GPP_CORPUS_COLLECTIONS. The whole release comes first
# because a 28-series specification cites others — TS 32.158 for its URIs and
# its JSON Patch — that the 28-series subset does not hold. The specification
# being generated is never read from here: its text comes from its own
# collection, indexed by the Loader from the exact version (rag.retriever).
# Replaces QDRANT_COLLECTION, which named one collection only.
GPP_CORPUS_COLLECTIONS = [
    name.strip()
    for name in os.getenv("OPENAPI_GEN_CORPUS_COLLECTIONS", "3gpp_rel18_all,3gpp_rel18_28").split(",")
    if name.strip()
]
# Passages per cited specification, and how many cited specifications per piece.
CITED_SPEC_CHUNKS = int(os.getenv("OPENAPI_GEN_CITED_SPEC_CHUNKS", "3"))
CITED_SPECS_PER_PIECE = int(os.getenv("OPENAPI_GEN_CITED_SPECS_PER_PIECE", "3"))
OPENAPI_COLLECTION_NAME = os.getenv("OPENAPI_COLLECTION_NAME", "openapi_reference")

# ── Embeddings ────────────────────────────────────────────────────
# From qdrant_3gpp_rag, the single source for every repository: queries must use
# the model the shared collections were built with. (A light module: no torch.)
from qdrant_3gpp_rag.embedding_config import (  # noqa: E402
    DEFAULT_EMBEDDING_DIM as EMBEDDING_DIM,
    DEFAULT_EMBEDDING_MODEL as EMBEDDING_MODEL,
)

# ── Retrieval ─────────────────────────────────────────────────────
DEFAULT_RETRIEVE_K = 5
# The Patcher asks this collection for several OpenAPI constructs at once (see
# nodes.patcher._openapi_reference_query), so the budget is per-query rather
# than per-construct: 5 slots shared by 3+ constructs crowd each other out.
OPENAPI_REFERENCE_RETRIEVE_CHUNKS = int(
    os.getenv("OPENAPI_REFERENCE_RETRIEVE_CHUNKS", "10")
)
QDRANT_TIMEOUT = 30  # seconds — kept short so a down Qdrant fails fast

# ── Generated document ────────────────────────────────────────────
# OpenAPI version stamped on a document built from scratch. The 3GPP TS 28.532
# specs all declare 3.0.1, so a generated document matches its reference by
# default; override when targeting a different release.
OPENAPI_VERSION = os.getenv("OPENAPI_GEN_OPENAPI_VERSION", "3.0.1")

# ── Spec RAG (rag.spec_index) ─────────────────────────────────────
# The specification being processed is indexed into a collection of its own,
# created per run and dropped when the run ends. It answers what only this
# document can answer — the service's full name, where the service is hosted —
# which is stated in prose whose position no pattern can predict.
SPEC_COLLECTION_PREFIX = "spec_tmp_"
# Large enough that a clause is not split mid-definition, overlapped so a
# sentence spanning a boundary is still retrievable whole.
SPEC_CHUNK_SIZE = int(os.getenv("OPENAPI_GEN_SPEC_CHUNK_SIZE", "1000"))
SPEC_CHUNK_OVERLAP = int(os.getenv("OPENAPI_GEN_SPEC_CHUNK_OVERLAP", "200"))
SPEC_RETRIEVE_CHUNKS = int(os.getenv("OPENAPI_GEN_SPEC_RETRIEVE_CHUNKS", "8"))

# ── Section parsing (utils.parsers.parse_sections) ────────────────
# When True, drop sections whose title contains no 3+ letter word
# (cover-page tables in 3GPP specs render as titles like '+---+---+').
FILTER_SYMBOLIC_TITLES = True

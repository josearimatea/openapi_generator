"""
The specifications a clause cites, read from the shared corpus (PROBLEMS P31).

A clause of the specification being generated often settles a point by citing
another one: TS 28.532 defines its URI variables as "See clause 4.4.2 of TS
32.158", and the JSON Patch it uses is TS 32.158's. The pieces were written
from the citing clause alone, so what the cited text says never reached them.

As openapi_rulesbank does it (tools.rag_tools.search_cited_spec), with code
finding the citations instead of a model:

  - the citations are found in the text of the piece's source clauses
    ("TS 32.158 [15]" → `32158`, the corpus's `spec_number`);
  - each cited specification is searched alone — filter `spec_number`, and
    `annex: False`, the normative text only — asked with the words around the
    citation;
  - the corpus is the first collection of GPP_CORPUS_COLLECTIONS that exists;
  - the specification being generated is never searched here: its text comes
    from the Loader's sections, and the corpus may hold it in another release.

What comes back is context, under the rules: a rule of the bank is not changed
by what a cited passage says (see prompts.precedence).
"""

import re
from typing import Dict, List, Tuple

from openapi_generator.config import get_logger
from openapi_generator.config.settings import (
    CITED_SPEC_CHUNKS,
    CITED_SPECS_PER_PIECE,
    GPP_CORPUS_COLLECTIONS,
)

logger = get_logger(__name__)

# "TS 32.158", "TS 38.101-1"; the markdown of a grid table may break the line
# between "TS" and the number, and escapes nothing in it.
_CITATION = re.compile(r"\bTS\s+(\d{2})\.(\d{3})(-\d+)?\b")
# Table borders, quote marks and escapes the Markdown conversion leaves in.
_MARKUP = re.compile(r"[|>]+|\+[-=+]+\+|-{3,}|={3,}")
# Words taken on each side of a citation, as the question to the corpus.
_WINDOW = 160


def spec_number_of(citation: str) -> str:
    """The corpus `spec_number` of a cited specification, or "".

    "TS 32.158 [15]" → "32158"; "TS 38.101-1" → "38101-1". The same form as
    openapi_rulesbank's spec_number_of: the dots removed.
    """
    match = _CITATION.search(citation or "")
    return f"{match.group(1)}{match.group(2)}{match.group(3) or ''}" if match else ""


def _plain(text: str) -> str:
    # The escapes go without a trace ("\[15\]" is "[15]"); the borders leave a space.
    return " ".join(_MARKUP.sub(" ", (text or "").replace("\\", "")).split())


def cited_specs(text: str, target_number: str = "") -> List[Tuple[str, str]]:
    """The specifications `text` cites, in the order first cited, with a query each.

    Returns (spec_number, query) pairs. The query is the text around the first
    citation of that specification, with the table markup taken out: what the
    clause says about the cited text is the best question to ask it. The
    specification being generated (`target_number`) is left out, and at most
    CITED_SPECS_PER_PIECE specifications are returned.
    """
    plain = _plain(text)
    found: Dict[str, str] = {}
    for match in _CITATION.finditer(plain):
        number = f"{match.group(1)}{match.group(2)}{match.group(3) or ''}"
        if number == target_number or number in found:
            continue
        start, end = max(0, match.start() - _WINDOW), match.end() + _WINDOW
        found[number] = plain[start:end].strip()
        if len(found) >= CITED_SPECS_PER_PIECE:
            break
    return list(found.items())


def corpus_collection() -> str:
    """The first collection of GPP_CORPUS_COLLECTIONS that exists, or ""."""
    from openapi_generator.rag.qdrant_factory import collection_available

    for name in GPP_CORPUS_COLLECTIONS:
        if collection_available(name):
            return name
    return ""


def search_cited_spec(query: str, spec_number: str, k: int = CITED_SPEC_CHUNKS) -> List[str]:
    """Passages of one cited specification, its normative text only. [] when unavailable."""
    collection = corpus_collection()
    if not collection or not spec_number:
        if not collection:
            logger.warning(f"RAG → no corpus collection among {GPP_CORPUS_COLLECTIONS}; "
                           "cited specifications are not read")
        return []
    try:
        from qdrant_3gpp_rag import retrieve

        from openapi_generator.rag.qdrant_factory import get_factory
        docs = retrieve(
            query, factory=get_factory(), collection_name=collection, k=k,
            filters={"spec_number": spec_number, "annex": False},
        ).docs
    except Exception as e:
        logger.warning(f"RAG → search of TS {spec_number} failed ({type(e).__name__}: {e})")
        return []
    return [(doc.page_content or "").strip() for doc in docs or [] if doc.page_content]


def _ts(number: str) -> str:
    """'32158' → 'TS 32.158'; '38101-1' → 'TS 38.101-1'."""
    return f"TS {number[:2]}.{number[2:]}"


def cited_context(text: str, target_number: str, max_chars: int = 8000) -> Tuple[str, List[str]]:
    """The passages of every specification `text` cites, as one block, and their numbers.

    Each specification under its own heading, so a passage is never read as
    the generated specification's text. Cut at `max_chars`.
    """
    blocks: List[str] = []
    read: List[str] = []
    total = 0
    for number, query in cited_specs(text, target_number):
        passages = search_cited_spec(query, number)
        if not passages:
            continue
        block = f"§ From {_ts(number)}, cited by the source clauses:\n" + "\n\n".join(passages)
        if total + len(block) > max_chars:
            if not blocks:
                blocks.append(block[:max_chars] + "\n[… cut here]")
                read.append(number)
            break
        blocks.append(block)
        read.append(number)
        total += len(block)
    return "\n\n---\n\n".join(blocks), read

"""
What the review reads of the document: the API, without the generator's own record.

`x-ai-generation` is the generator's account of the run — cost, the rules left
out and why, the known errors applied. It is not part of the API and nothing in
it is reviewed: on 14/Dec the Reflector read the error-response choice recorded
there (P27) as a defect, and the Validator undid a sound decision by adding
`4XX`/`5XX` to every operation (PROBLEMS P41). So the review is shown the
document without it, and a problem or fix that names it is dropped in code.
"""

from typing import Any, Dict

GENERATOR_RECORD = "x-ai-generation"


def review_view(document: Dict[str, Any]) -> Dict[str, Any]:
    """The document as the review reads it: every key but the generator's record."""
    if not isinstance(document, dict) or GENERATOR_RECORD not in document:
        return document
    return {k: v for k, v in document.items() if k != GENERATOR_RECORD}


def is_generator_record(where: str) -> bool:
    """Whether a place is inside the generator's record."""
    return (where or "").strip().strip("'\"").startswith(GENERATOR_RECORD)

"""
Loader — deterministic but for one LLM call, on the cover page.

Responsibilities:
1. Parse the 3GPP markdown spec into sections (one per ``## `` header).
2. Seed final_openapi:
     - if legacy_openapi was provided in the state → start from a deep copy
       of it (preserves info / servers / paths / components), adding only the
       provenance extensions.
     - otherwise → start from an empty skeleton stamped with
       settings.OPENAPI_VERSION, filling info and externalDocs from the
       specification's cover page and the provenance from rules_bank.metadata.
   The cover states the document's number, version, subject and copyright, but
   a source arrives as PDF or DOCX and each converts that page to a different
   shape, so it is read by an LLM rather than matched against a pattern.
3. Initialize loop counters and the empty accumulators consumed by the
   per-operation loop.
4. Stop the run when retrieval is unavailable: the shared 3GPP corpus (when
   the default retriever is in use), the OpenAPI reference collection, or the
   index of this specification. A document written without that context looks
   like any other and is worse, so the run fails rather than degrading.
5. Name what every search of the shared corpus leaves out: the annexes of this
   specification, which hold its finished OpenAPI documents (rag_exclude).

Inputs (state):
    spec_doc_path       (str)         — path to the 3GPP markdown
    rules_bank          (dict|None)   — already-parsed rules bank JSON
    legacy_openapi      (dict|None)   — already-parsed legacy OpenAPI (optional)
    openapi_target_path (str)         — output YAML target (forwarded only)

Outputs (state):
    parsed_spec_sections      — list[{section_id, title, content}]
    current_op_idx            = 0
    op_iteration_count        = 0
    validated_fragments_by_op = {}
    validation_errors         = []
    final_openapi             — deep copy of legacy OR seeded skeleton
    spec_collection           — this run's index of the specification
    rag_exclude               — the annexes of this specification, by number
"""

import copy
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

from openapi_generator.config import get_logger
from openapi_generator.rag.spec_index import index_spec_sections
from openapi_generator.utils.parsers import normative_only, parse_sections

logger = get_logger(__name__)


class RetrievalUnavailable(RuntimeError):
    """A collection the run reads from is missing, or Qdrant is unreachable."""


def _require_retrieval(default_retriever: bool) -> None:
    """Stop the run before any work when a collection it reads is unavailable.

    Without them every node still runs and writes a document, only without the
    specification's text or the OpenAPI reference behind it; the log says
    "RAG skipped" and the result looks like any other. That is how a
    measurement gets contaminated unseen, so the run fails here instead.
    The shared corpus is checked only for the default retriever: a retriever
    plugged in by the caller searches the caller's own store.
    """
    from openapi_generator.config.settings import GPP_CORPUS_COLLECTIONS, OPENAPI_COLLECTION_NAME
    from openapi_generator.rag.qdrant_factory import collection_available
    from openapi_generator.rag.retriever import corpus_collection

    missing = [] if collection_available(OPENAPI_COLLECTION_NAME) else [OPENAPI_COLLECTION_NAME]
    if default_retriever and not corpus_collection():
        missing.append(" or ".join(GPP_CORPUS_COLLECTIONS))
    if missing:
        raise RetrievalUnavailable(
            f"Retrieval unavailable: collection(s) {', '.join(missing)} missing or Qdrant "
            "unreachable. The run stops rather than write the document without context."
        )


def _empty_skeleton() -> Dict[str, Any]:
    """An empty document with its top-level keys already in canonical order.

    The YAML is written without sorting, so insertion order is what a reader
    sees. Declaring the blocks here — even the ones filled in later, by the
    cover-page pass and by the Patcher's servers pass — keeps the output laid
    out the way a hand-written OpenAPI document is, instead of trailing
    `externalDocs` and `servers` after `components`.
    """
    from openapi_generator.config.settings import OPENAPI_VERSION

    return {
        # How this document was produced, ahead of the document itself: a
        # reader meets the machinery first and then an OpenAPI that reads
        # exactly like a hand-written one, rather than finding generator
        # bookkeeping wedged between `info` and the title it announces.
        "x-ai-generation": {},
        "openapi": OPENAPI_VERSION,
        "info": {},
        "externalDocs": {},
        "servers": [],
        "paths": {},
        "components": {"schemas": {}},
    }


def _document_blocks(
    cover_text: str,
    openapi_version: str,
    target: str = "",
    spec_collection: str = "",
    llm=None,
) -> Dict[str, Any]:
    """`info` and `externalDocs` values stated on the specification's cover.

    No rule covers these — they describe the document rather than the API — but
    the specification states them outright on its cover page, so they are read
    from there rather than left blank or invented. What the cover does not say
    is simply omitted.

    Takes the document as it is, not its normative text: the cover sits above
    the contents listing, which is exactly what the reduction to normative text
    drops.
    """
    from openapi_generator.utils.servers import document_metadata

    meta = document_metadata(cover_text, target, spec_collection, llm)
    if not meta:
        return {}

    # A target this specification does not define stops the run. Generating
    # anyway would title the document after a service that is not here and
    # produce something plausible and wrong; the services the specification
    # does define are named so the run can be corrected.
    if meta.get("service_unrecognised"):
        defined = meta.get("services_defined") or []
        raise ValueError(
            f"The specification does not define a service named "
            f"{meta['service_unrecognised']!r}. "
            + (
                f"It defines: {', '.join(defined)}."
                if defined
                else "No service name could be read from it."
            )
        )

    info: Dict[str, Any] = {}
    number, subject = meta.get("number"), meta.get("subject")
    # The title names the SERVICE this document describes, which is what a
    # published OpenAPI carries. The specification's own title is a fallback
    # for a run that named no target: better a document identified by the
    # specification it came from than one with no title at all.
    service = meta.get("service_title")
    if service:
        info["title"] = service
    elif number:
        info["title"] = f"TS {number}" + (f" {subject}" if subject else "")
    if meta.get("version"):
        info["version"] = meta["version"]

    described = service or (
        f"TS {number} {subject}" if number and subject else "the service"
    )
    description = f"OAS {openapi_version} definition of {described}"
    if meta.get("copyright"):
        description += f" {meta['copyright']}"
    info["description"] = description

    blocks: Dict[str, Any] = {"info": info}
    if meta.get("external_docs_url"):
        external = {"url": meta["external_docs_url"]}
        if meta.get("external_docs_description"):
            external["description"] = meta["external_docs_description"]
        blocks["externalDocs"] = external
    return blocks


def _provenance(rules_bank: Optional[Dict[str, Any]]) -> Dict[str, Any]:
    """How this document was produced, as one `x-ai-generation` block.

    Kept as a single extension at the top of the document rather than a spread
    of `x-` keys inside `info`: the generation record is about the file, not
    about the API it describes, and `info` then reads like the specification's
    own — title, version and description where a reader expects them. Gathered
    under one key, the machinery can be skipped over, or dropped, without
    touching the rest.

    Two stages are recorded because they are genuinely separate: the rules bank
    was produced by openapi_rulesbank, possibly by another model on another
    day, and this generation consumed it. A single `model` field would suggest
    one model did both.
    """
    from openapi_generator.config.settings import MODEL

    provenance: Dict[str, Any] = {
        "generator": "openapi_generator",
        "model": MODEL,
        "generated-at": datetime.now().astimezone().isoformat(),
    }

    meta = (rules_bank or {}).get("metadata") or {}
    if meta:
        bank: Dict[str, Any] = {}
        if meta.get("source_document"):
            bank["source-document"] = Path(meta["source_document"]).name
        if meta.get("generated_at"):
            bank["generated-at"] = meta["generated_at"]
        if meta.get("model"):
            bank["model"] = meta["model"]
        if meta.get("total_rules") is not None:
            bank["total-rules"] = meta["total_rules"]
        # What the bank declares it could not finish — references it never
        # completed, rules asked for and never created — so the document says
        # what it was NOT built from (P16).
        from openapi_generator.utils.bank_gaps import bank_gap_report
        bank.update(bank_gap_report(rules_bank or {}))
        if bank:
            provenance["rules-bank"] = bank
    return provenance


def _set_info_version(info: Dict[str, Any], info_version: str) -> None:
    """Write the version the user chose, when there is one."""
    chosen = (info_version or "").strip()
    if not chosen:
        return
    if info.get("version") and str(info["version"]) != chosen:
        logger.info(f"Loader → info.version {chosen!r} chosen by the user, "
                    f"in place of {str(info['version'])!r}")
    else:
        logger.info(f"Loader → info.version {chosen!r} chosen by the user")
    info["version"] = chosen


def _seed_final_openapi(
    legacy_openapi: Optional[Dict[str, Any]],
    rules_bank: Optional[Dict[str, Any]],
    cover_text: str = "",
    target: str = "",
    spec_collection: str = "",
    llm=None,
    info_version: str = "",
) -> Dict[str, Any]:
    """Decide whether to start from the legacy spec or an empty skeleton.

    `info_version`, when given, is the info.version the user chose
    (--info-version) and is written over whatever the cover or the legacy
    document says. Without it the cover's version stays: the specification's
    version, which is not always the one of the service's own OpenAPI document
    (PROBLEMS P46).
    """
    if legacy_openapi:
        logger.info(
            "Loader → seeding final_openapi from legacy "
            f"({len(legacy_openapi.get('paths') or {})} path(s), "
            f"{len(((legacy_openapi.get('components') or {}).get('schemas') or {}))} schema(s))"
        )
        seeded = copy.deepcopy(legacy_openapi)
        # The legacy document keeps its own `info` untouched, unless the user
        # chose the version; only how this run was produced is added, and it
        # goes above the document rather than inside it.
        _set_info_version(seeded.setdefault("info", {}), info_version)
        return {"x-ai-generation": _provenance(rules_bank), **seeded}

    skeleton = _empty_skeleton()
    blocks = (
        _document_blocks(cover_text, skeleton["openapi"], target, spec_collection, llm)
        if cover_text else {}
    )
    skeleton["x-ai-generation"] = _provenance(rules_bank)
    skeleton["info"] = blocks.get("info", {})
    _set_info_version(skeleton["info"], info_version)
    if blocks.get("externalDocs"):
        skeleton["externalDocs"] = blocks["externalDocs"]
    logger.info(
        "Loader → no legacy provided; starting from empty skeleton "
        f"(cover-page metadata: {bool(blocks)}; "
        f"title: {skeleton['info'].get('title', '(none)')!r})"
    )
    return skeleton


def loader_node(state: dict, llm=None, retriever=None) -> Dict[str, Any]:
    # retriever is not searched here, only checked for (see _require_retrieval);
    # llm is used only to read the cover page (see _document_blocks) — the rest
    # of this node is deterministic.
    _require_retrieval(default_retriever=retriever is None)

    from openapi_generator.rag.retriever import target_annex_exclusion

    spec_path = state.get("spec_doc_path", "")
    rag_exclude = target_annex_exclusion(spec_path)
    if rag_exclude:
        logger.info(f"Loader → RAG leaves out the annexes of TS {rag_exclude[0]['spec_number']}")
    else:
        logger.warning(
            f"Loader → no specification number in the file name {Path(spec_path).name!r}; "
            "the shared corpus is searched with its annexes"
        )
    parsed_sections: List[Dict[str, Any]] = []
    spec_text = ""
    cover_text = ""

    if spec_path:
        p = Path(spec_path)
        if p.exists():
            try:
                # The cover page is read from the document as it is, and
                # everything else from its normative text. The two cannot be
                # the same string: `normative_only` drops the contents listing
                # along with the annexes, and the cover sits above the
                # listing — so reducing first would take the cover with it and
                # leave the document without a version or a copyright.
                raw = p.read_text(encoding="utf-8")
                cover_text = raw
                spec_text = text = normative_only(raw)
                parsed_sections, excluded = parse_sections(text)
                logger.info(
                    f"Loader → parsed {len(parsed_sections)} sections from {p.name} "
                    f"(excluded {len(excluded)} symbolic-title section(s))"
                )
            except Exception as e:
                logger.error(f"Loader → failed to read spec at {p}: {e}", exc_info=True)
        else:
            logger.warning(f"Loader → spec_doc_path does not exist: {spec_path}")
    else:
        logger.warning("Loader → no spec_doc_path provided")

    rules_bank = state.get("rules_bank")
    legacy_openapi = state.get("legacy_openapi")

    rules_count = len((rules_bank or {}).get("rules") or [])
    logger.info(
        f"Loader → rules_bank: {rules_count} rule(s); "
        f"legacy_openapi: {'present' if legacy_openapi else 'absent'}"
    )

    # Index this specification before anything reads it. Some questions can
    # only be answered from the document at hand — what it calls the service,
    # where it says the service is hosted — and they are answered by meaning
    # rather than by pattern. The collection lasts this run; the finish node
    # drops it when the document is final.
    spec_collection = (index_spec_sections(parsed_sections, spec_text)
                       if parsed_sections else "")
    if parsed_sections and not spec_collection:
        raise RetrievalUnavailable(
            "Retrieval unavailable: the specification could not be indexed. The run "
            "stops rather than write the document without its text."
        )

    # The bank's known errors for this specification, always read (P40).
    from openapi_generator.utils.known_errors import load_known_errors
    known_errors = load_known_errors(rag_exclude[0]["spec_number"] if rag_exclude else "",
                                     state.get("target_mns", ""))

    return {
        "parsed_spec_sections": parsed_sections,
        "spec_collection": spec_collection,
        "rag_exclude": rag_exclude,
        "known_errors": known_errors,
        "current_op_idx": 0,
        "op_iteration_count": 0,
        "validated_fragments_by_op": {},
        "validation_errors": [],
        "final_openapi": _seed_final_openapi(
            legacy_openapi,
            rules_bank,
            cover_text,
            state.get("target_mns", ""),
            spec_collection,
            llm,
            state.get("info_version", ""),
        ),
    }

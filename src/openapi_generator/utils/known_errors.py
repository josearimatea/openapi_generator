"""
Known errors of the rules bank, corrected from a project document (PROBLEMS P40).

The precedence (errata > bank > specification > legacy > conventions) orders
DECISIONS — choices between valid forms. A known error is not a choice: it is
something the project's decisions have already judged wrong, with evidence (a
decision of openapi_analysis or openapi_rulesbank, the normative text, the
published YAML). Correcting it does not go over the precedence.

The entries are data, one document per specification, versioned with the
project in known_errors/ (data/inputs/ is not versioned), chosen by the number
of the specification being generated and always read: the user passes nothing.
The code is generic; nothing here names a schema.

A specification defines several management services, so every entry names the
one(s) it belongs to in `mns` (a name or a list), and only the entries of the
service being generated are used. An entry without `mns` is NOT used: it is
left out with a warning, so that no entry applies to every service by mistake
(PROBLEMS P45). A run that names no service uses none.

  - applied after the Patcher has placed every piece, before the review, and
    again after every round of corrections, so no edit brings an error back;
  - the Validator writes no fix at a place an entry corrects;
  - what each entry did is recorded in x-ai-generation.known-errors, and the
    finish node checks the document follows every entry.

Other problems of the bank go through the user's errata (P28), and nothing is
corrected from the specification alone (decided 13/Dec).
"""

import copy
from pathlib import Path
from typing import Any, Dict, List, Optional

import yaml

from openapi_generator.config import get_logger
from openapi_generator.config.paths import KNOWN_ERRORS_DIR

logger = get_logger(__name__)

ACTIONS = ("remove_value", "remove", "set")


def known_errors_path(spec_number: str, directory: Optional[str] = None) -> Path:
    return Path(directory or KNOWN_ERRORS_DIR) / f"ts_{spec_number}.yaml"


def _entry_services(entry: Dict[str, Any]) -> List[str]:
    """The services an entry names in `mns`, lower-cased; [] when it names none."""
    named = entry.get("mns")
    if isinstance(named, str):
        named = [named]
    if not isinstance(named, list):
        return []
    return [str(name).strip().lower() for name in named if str(name).strip()]


def load_known_errors(
    spec_number: str, mns: str = "", directory: Optional[str] = None
) -> List[Dict[str, Any]]:
    """The entries of one specification for one service; [] when there are none.

    An entry missing `id`, `where`, a known `action`, or its evidence is left
    out with a warning: an entry only counts with the evidence behind it. So is
    an entry that names no service in `mns`. An entry of another service is
    left out quietly (counted in the log): it is right, just not for this run.
    The service is compared without case, as --target is typed.
    """
    if not spec_number:
        return []
    target = (mns or "").strip().lower()
    if not target:
        logger.info("Known errors → no target service given; none used")
        return []
    path = known_errors_path(spec_number, directory)
    if not path.exists():
        logger.info(f"Known errors → none recorded for TS {spec_number} ({path.name})")
        return []
    document = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    if str(document.get("spec_number", "")) != spec_number:
        logger.warning(f"Known errors → {path.name} is for spec {document.get('spec_number')!r}, "
                       f"not {spec_number}; not used")
        return []
    entries = []
    other_services = 0
    for entry in document.get("entries") or []:
        if not (isinstance(entry, dict) and entry.get("id") and entry.get("where")
                and entry.get("action") in ACTIONS and entry.get("evidence")):
            logger.warning(f"Known errors → entry left out (needs id, where, action, evidence): {entry}")
            continue
        services = _entry_services(entry)
        if not services:
            logger.warning(f"Known errors → entry {entry['id']!r} left out: it names no "
                           f"service in `mns`, so it is not known to whom it applies")
            continue
        if target not in services:
            other_services += 1
            continue
        entries.append(entry)
    logger.info(f"Known errors → {len(entries)} entr{'y' if len(entries) == 1 else 'ies'} "
                f"for TS {spec_number}, {mns.strip()}"
                + (f" ({other_services} of other services not used)" if other_services else ""))
    return entries


def _place(document: Dict[str, Any], where: str):
    from openapi_generator.nodes.patcher import _locate  # the edits' own resolver

    return _locate(document, [s for s in where.split(".") if s])


def _follows(document: Dict[str, Any], entry: Dict[str, Any]) -> Optional[bool]:
    """Whether the document follows the entry; None when its place does not exist."""
    action, where = entry["action"], entry["where"]
    found = _place(document, where)
    if action == "remove_value":
        if found is None:
            # No list left at all: nothing holds the value.
            parent = _place(document, where.rsplit(".", 1)[0]) if "." in where else None
            return True if parent is not None else None
        parent, key = found
        values = parent[key]
        return not (isinstance(values, list) and entry.get("value") in values)
    if action == "remove":
        return found is None
    if found is None:
        return None
    parent, key = found
    return parent[key] == entry.get("value")


def apply_known_errors(document: Dict[str, Any], entries: List[Dict[str, Any]]) -> List[Dict[str, str]]:
    """Apply every entry to `document`, in place. Returns what each one did.

    Each result is {id, where, result}: `applied` (the document changed),
    `followed` (it already held the correction), or `place not found` (the
    document has no such place — recorded, never forced).
    """
    report = []
    for entry in entries:
        action, where = entry["action"], entry["where"]
        found = _place(document, where)
        result = "followed"
        if action == "remove_value":
            if found is None:
                result = "followed" if _follows(document, entry) else "place not found"
            else:
                parent, key = found
                values = parent[key]
                if isinstance(values, list) and entry.get("value") in values:
                    kept = [v for v in values if v != entry.get("value")]
                    if kept:
                        parent[key] = kept
                    else:
                        # OpenAPI 3.0 needs at least one name in `required`.
                        parent.pop(key)
                    result = "applied"
        elif action == "remove":
            if found is not None:
                parent, key = found
                parent.pop(key)
                result = "applied"
        elif action == "set":
            if found is not None:
                parent, key = found
                if parent[key] != entry.get("value"):
                    parent[key] = copy.deepcopy(entry.get("value"))
                    result = "applied"
            else:
                from openapi_generator.nodes.patcher import _set_at
                result = ("applied" if _set_at(document, where, copy.deepcopy(entry.get("value")))
                          else "place not found")
        log = logger.warning if result == "place not found" else logger.info
        log(f"Known errors → {entry['id']} at {where}: {result}")
        report.append({"id": entry["id"], "where": where, "result": result})
    return report


def record(document: Dict[str, Any], report: List[Dict[str, str]]) -> None:
    """Write the report into x-ai-generation.known-errors (a copy of the block)."""
    if not report:
        return
    generation = dict(document.get("x-ai-generation") or {})
    previous = {item["id"]: item for item in generation.get("known-errors") or []}
    for item in report:
        # A later pass that found it already done does not erase that it was applied.
        if not (item["result"] == "followed" and previous.get(item["id"], {}).get("result") == "applied"):
            previous[item["id"]] = item
    generation["known-errors"] = list(previous.values())
    document["x-ai-generation"] = generation


def not_followed(document: Dict[str, Any], entries: List[Dict[str, Any]]) -> List[str]:
    """The ids of the entries the document does not follow (place missing included)."""
    return [entry["id"] for entry in entries if not _follows(document, entry)]


def _bare_where(where: str) -> str:
    return ".".join(s.strip().strip("'\"") for s in (where or "").split(".") if s.strip())


def corrects(entries: List[Dict[str, Any]], where: str) -> Optional[str]:
    """The id of the entry that corrects the place `where` (or a place inside it), or None."""
    place = _bare_where(where)
    for entry in entries:
        target = _bare_where(entry["where"])
        if place == target or place.startswith(target + ".") or place.startswith(target + "["):
            return entry["id"]
    return None


def rule_place(rule: Dict[str, Any]) -> str:
    """The dotted place a rule addresses: its object, then its field."""
    mapping = rule.get("openapi_mapping") or {}
    obj = mapping.get("openapi_object") or ""
    if obj.startswith("components/"):
        obj = obj.replace("/", ".")
    field = mapping.get("openapi_field") or ""
    return f"{obj}.{field}" if field else obj


def rule_correction(entries: List[Dict[str, Any]], rule: Dict[str, Any]) -> Optional[str]:
    """What a known error says about the place a rule addresses, for the prompt; None if nothing.

    A rule the bank got wrong is still shown, with the decision beside it, so
    every node writes the place as the decision says rather than as the rule's
    text says — also when it rewrites the place in another shape (P41).
    """
    if not entries:
        return None
    entry_id = corrects(entries, rule_place(rule))
    if entry_id is None:
        return None
    entry = next(e for e in entries if e["id"] == entry_id)
    action, value = entry.get("action"), entry.get("value")
    what = {
        "remove_value": f"`{value}` does not belong in this list, in this schema or in any "
                        f"alternative a rewrite gives it",
        "remove": "this place is absent",
        "set": f"this place is {value!r}",
    }.get(action, f"{action} {value!r}")
    return (f"KNOWN ERROR OF THE RULES BANK ({entry_id}), decided with evidence: {what}. "
            "Follow this, not the rule's text.")

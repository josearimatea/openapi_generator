"""Does the review loop undo its own corrections, or make new problems with them? (P41)

In the runs of 25/nov and 13/dez the correction loop changed the same places back
and forth (the PUT and PATCH operationId, PatchItem.from, the json-patch schema)
and stopped at the round limit without converging. This runs the REAL graph —
Loader, Planner, one Patcher call per piece, then Reflector -> Validator ->
Patcher corrections, real prompts and LLM — over the rules of those places only:
PUT (without its callbacks), PATCH, the path parameters, and the schemas PatchItem,
PatchOperation and Resource. The rest of the bank is left out, so the review does
not ask for pieces this run does not build.

Run it with LOG_LEVEL=DEBUG, so the log keeps what each fix asked for and why:

    LOG_LEVEL=DEBUG uv run python tests/investigation/review_loop_provmns.py \
        > data/outputs/logs/review_loop_provmns_<date>.log 2>&1

After every correction round it reports what the review confirmed, what the
Validator asked for and what changed in the document, and at the end three
findings: (A) a correction after which a structural problem appears that was not
there before; (B) a place whose value changes and later returns to an earlier
one, or is removed and comes back; (C) a field a rule of the bank defines that a
correction removed. Makes real LLM calls.
"""

import json
import os
import sys
from datetime import datetime
from typing import Any, Dict, List

from openapi_generator.config.llm_config import usage_tracker
from openapi_generator.graph.openapi_gen_graph import build_openapi_gen_graph
from openapi_generator.nodes.reflector import _structural_checks
from openapi_generator.rag.spec_index import drop_live_spec_collections

SPEC = "data/inputs/3gpp/28532-i20.md"
BANK = "data/inputs/rules/ProvMnS/rules_bank_28532-i20_full_20261118_201117.json"
TARGET = "ProvMnS"
PATH = "paths./{className}={id}"
# The rules kept: by the address the bank gives each one.
KEEP_OBJECTS = (
    "components/schemas/PatchItem",
    "components/schemas/PatchOperation",
    "components/schemas/Resource",
)


def _kept(rule: Dict[str, Any]) -> bool:
    obj = (rule.get("openapi_mapping") or {}).get("openapi_object", "")
    if obj in KEEP_OBJECTS or obj == PATH:
        return True
    if obj.startswith(f"{PATH}.put.callbacks"):
        return False
    return obj.startswith((f"{PATH}.put", f"{PATH}.patch"))


def _leaves(node: Any, at: str = "") -> Dict[str, Any]:
    """Every value of the document by its dotted place; lists by position."""
    if isinstance(node, dict):
        out: Dict[str, Any] = {}
        for key, value in node.items():
            out.update(_leaves(value, f"{at}.{key}" if at else str(key)))
        return out or {at: {}}
    if isinstance(node, list):
        out = {}
        for i, value in enumerate(node):
            out.update(_leaves(value, f"{at}[{i}]"))
        return out or {at: []}
    return {at: node}


def _rule_places(rules: List[Dict[str, Any]]) -> List[str]:
    """Where each kept rule puts its value, as a dotted prefix."""
    places = []
    for rule in rules:
        m = rule.get("openapi_mapping") or {}
        obj = m.get("openapi_object", "").replace("/", ".")
        field = m.get("openapi_field", "")
        places.append(f"{obj}.{field}" if field else obj)
    return places


def main() -> None:
    bank = json.load(open(BANK))
    rules = [r for r in bank["rules"] if _kept(r)]
    bank = {**bank, "rules": rules}
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    out = os.path.abspath(f"data/outputs/test_review_loop/review_loop_{stamp}.yaml")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    print(f"rules kept: {len(rules)} of the bank; output {out}")

    state = {
        "spec_doc_path": os.path.abspath(SPEC),
        "rules_bank": bank,
        "legacy_openapi": None,
        "target_mns": TARGET,
        "openapi_target_path": out,
        "messages": [],
    }

    rounds: List[Dict[str, Any]] = []
    document: Dict[str, Any] = {}
    in_review = False
    try:
        for update in build_openapi_gen_graph().stream(
                state, stream_mode="updates", config={"recursion_limit": 500}):
            for node, change in update.items():
                change = change or {}
                if node == "reflector":
                    in_review = True
                    rounds.append({"problems": (change.get("fragment_reflection") or {})
                                   .get("problems") or [],
                                   "before": document})
                elif node == "validator":
                    rounds[-1]["fixes"] = change.get("validation_errors") or []
                if "final_openapi" in change and change["final_openapi"] is not None:
                    document = json.loads(json.dumps(change["final_openapi"]))
                    if in_review and node == "patcher" and rounds:
                        rounds[-1]["after"] = document
    finally:
        drop_live_spec_collections()

    places = _rule_places(rules)
    history: Dict[str, List[Any]] = {}
    finding_a, finding_c = [], []
    for n, r in enumerate(rounds, 1):
        print("\n" + "=" * 78 + f"\nREVIEW {n}")
        for p in r["problems"]:
            print(f"  problem [{p.get('severity', '')}] {p.get('where', '')}: "
                  f"{p.get('problem') or p.get('description') or p}")
        for f in r.get("fixes", []):
            print(f"  fix {f.get('action', '')} {f.get('ref', '')}: {f.get('instruction', '')}")
        if "after" not in r:
            print("  (no correction followed: the loop ended here)")
            continue
        before, after = _leaves(r["before"]), _leaves(r["after"])
        for place in sorted(set(before) | set(after)):
            old, new = before.get(place, "<absent>"), after.get(place, "<absent>")
            if old != new:
                print(f"  changed {place}: {old!r} -> {new!r}")
                history.setdefault(place, [old]).append(new)
                if new == "<absent>" and any(place == q or place.startswith(q + ".")
                                             for q in places):
                    finding_c.append((n, place, old))
        known = {(p["where"], p["problem"]) for p in _structural_checks(r["before"])}
        for p in _structural_checks(r["after"]):
            if (p["where"], p["problem"]) not in known:
                print(f"  NEW structural problem after correction {n}: {p['where']}: {p['problem']}")
                finding_a.append((n, p["where"], p["problem"]))

    finding_b = {place: values for place, values in history.items()
                 if len(values) > 2 and len(set(map(repr, values))) < len(values)}
    print("\n" + "=" * 78 + "\nFINDINGS")
    print(f"review rounds: {len(rounds)}; corrections applied: "
          f"{sum('after' in r for r in rounds)}; fixes left at the end: "
          f"{len(rounds[-1].get('fixes', [])) if rounds else 0}")
    print(f"(A) a correction made a new structural problem: {len(finding_a)}")
    for item in finding_a:
        print(f"    round {item[0]}: {item[1]}: {item[2]}")
    print(f"(B) a place that changed and came back to an earlier value: {len(finding_b)}")
    for place, values in finding_b.items():
        print(f"    {place}: {' -> '.join(map(repr, values))}")
    print(f"(C) a field a rule defines, removed by a correction: {len(finding_c)}")
    for item in finding_c:
        print(f"    round {item[0]}: {item[1]} (was {item[2]!r})")
    usage = usage_tracker.as_dict()
    print(f"\n{usage['llm_calls']} LLM call(s), US$ {usage['cost_usd']:.4f}")


if __name__ == "__main__":
    sys.exit(main())

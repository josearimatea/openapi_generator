"""
Investigation (P41): the two changes of 13/Dec against the `PatchItem.from` cascade, alone and repeated.

  A. Reflector, first pass over the PATCH part: the guide to the rule types
     without and with the sentence on conditions ("a condition on when a
     property appears describes it; only a rule addressed to allOf/oneOf/anyOf
     makes a composition"). Everything else as the code now is.
  B. Validator, given the complaint the review loop confirmed (com2, round 3):
     the code of commit 9143031 (no rules, no guide) against the code now (the
     rules of the places and the guide to their types).

The document comes from the real graph stopped before the review, as in
reflector_patch_pass.py, with the json-patch media types already an array.

    LOG_LEVEL=DEBUG uv run python tests/investigation/guide_and_validator.py \
        <old src dir> [N] > data/outputs/logs/guide_and_validator_<date>.log 2>&1
"""

import importlib.util
import json
import os
import re
import sys
from collections import Counter
from datetime import datetime
from typing import Any, Dict, List

sys.path.insert(0, os.path.dirname(__file__))
from reflector_patch_pass import _built_state, _inputs, _json_patch_fixed, _kind  # noqa: E402

from openapi_generator.config.llm_config import get_llm, usage_tracker  # noqa: E402
from openapi_generator.nodes import validator  # noqa: E402
from openapi_generator.nodes.patcher import RULE_TYPE_GUIDE  # noqa: E402
from openapi_generator.nodes.reflector import document_rag_context, invoke_structured  # noqa: E402
from openapi_generator.nodes.validator import _document_yaml, _format_problems  # noqa: E402
from openapi_generator.prompts.reflector_prompts import reflector_parts_prompt  # noqa: E402
from openapi_generator.rag.spec_index import drop_live_spec_collections  # noqa: E402
from openapi_generator.schemas.operation import ReflectorReview, ValidatorVerdict  # noqa: E402

SENTENCE = re.compile(r" A rule for properties\.<name> is met.*?makes a schema a composition\.", re.S)
COMPLAINT = {
    "where": "components.schemas.PatchItem.properties.from",
    "severity": "error",
    "problem": ("The PatchItem schema defines `from` as an unrestricted property, but rule 31 "
                "states that `from` is present only for `copy` and `move` operations; the "
                "document therefore permits `from` for other PatchOperation values."),
}


def _old_validator_prompt(old_src: str):
    path = os.path.join(old_src, "openapi_generator", "prompts", "validator_prompts.py")
    spec = importlib.util.spec_from_file_location("old_validator_prompts", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.validator_prompt


def _fix_kind(fixes: List[Dict[str, Any]]) -> List[str]:
    """What a verdict does to PatchItem, read from its instructions."""
    if not fixes:
        return ["no fix"]
    text = " ".join(f"{f.get('action')} {f.get('where') or f.get('ref')} {f.get('instruction')}"
                    for f in fixes)
    kinds = []
    if re.search(r"\b(oneOf|anyOf|allOf|discriminator|if/then|if-then)\b", text):
        kinds.append("restructure into a composition")
    if re.search(r"\bremove\b.*\bfrom\b", text, re.I | re.S):
        kinds.append("removes from")
    if "composition" in " ".join(kinds) and "PatchOperation" not in text:
        kinds.append("op without the PatchOperation $ref")
    return kinds or ["other"]


def main() -> None:
    old_src = sys.argv[1]
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 10
    try:
        state = _built_state()
    finally:
        drop_live_spec_collections()
    built = usage_tracker.as_dict()
    print(f"construction: {built['llm_calls']} call(s), US$ {built['cost_usd']:.4f}")
    document = _json_patch_fixed(state["final_openapi"])
    llm = get_llm()
    results: Dict[str, List[Any]] = {}

    # ── A. Reflector, PATCH part, guide without / with the sentence ─────────
    old_guide = SENTENCE.sub("", RULE_TYPE_GUIDE)
    assert old_guide != RULE_TYPE_GUIDE, "the sentence is not in the guide"
    base = _inputs(state, document)
    chain = reflector_parts_prompt | llm.with_structured_output(
        ReflectorReview, method="function_calling")
    for name, guide in (("guide without", old_guide), ("guide with", RULE_TYPE_GUIDE)):
        for i in range(n):
            try:
                issues = [x.model_dump() for x in invoke_structured(
                    chain, {**base, "rule_type_guide": guide}, "probe PATCH pass").issues]
            except Exception as e:
                issues = [{"where": "", "problem": f"CALL FAILED: {e}"}]
            results.setdefault(f"A {name}", []).append(issues)
            print(f"\n--- A | {name} | #{i + 1}")
            for x in issues:
                print(f"  [{_kind(x)}] {x.get('where')}: {x.get('problem')}")

    # ── B. Validator, given the complaint about `from` ──────────────────────
    vstate = {**state, "final_openapi": document,
              "fragment_reflection": {"problems": [COMPLAINT], "summary": "", "confirmed": True}}
    rules = (state.get("rules_bank") or {}).get("rules") or []
    _, reference = document_rag_context(document, rules, state.get("operations_plan") or [],
                                        retriever=None)
    old_chain = _old_validator_prompt(old_src) | llm.with_structured_output(
        ValidatorVerdict, method="function_calling")
    for i in range(n):
        try:
            verdict = invoke_structured(old_chain, {
                "document_yaml": _document_yaml(document),
                "confirmed_problems": _format_problems([COMPLAINT]),
                "unapplied_rules": "(none)", "ungrounded": "(none)",
                "reflector_summary": "(none)", "shape_errors": "(none)",
                "openapi_reference": reference or "(no OpenAPI reference)",
            }, "probe Validator (old)")
            fixes = [{"action": f.action, "where": f.where, "instruction": f.instruction}
                     for f in verdict.fixes]
        except Exception as e:
            fixes = [{"action": "?", "where": "", "instruction": f"CALL FAILED: {e}"}]
        results.setdefault("B old code", []).append(fixes)
        print(f"\n--- B | old code | #{i + 1} | {_fix_kind(fixes)}")
        for f in fixes:
            print(f"  {f['action']} {f['where']}: {f['instruction']}")
    for i in range(n):
        out = validator.validator_node(vstate, llm=llm)
        fixes = [{"action": e.get("action"), "where": e.get("ref"),
                  "instruction": e.get("instruction")} for e in out["validation_errors"]]
        results.setdefault("B new code", []).append(fixes)
        print(f"\n--- B | new code | #{i + 1} | {_fix_kind(fixes)}")
        for f in fixes:
            print(f"  {f['action']} {f['where']}: {f['instruction']}")

    print("\n" + "=" * 78 + "\nRATES")
    for name in ("A guide without", "A guide with"):
        calls = results[name]
        kinds = Counter(k for issues in calls for k in {_kind(x) for x in issues})
        print(f"{name:16} ({len(calls)} calls): "
              + ", ".join(f"{k} {v}" for k, v in sorted(kinds.items())))
    for name in ("B old code", "B new code"):
        calls = results[name]
        kinds = Counter(k for fixes in calls for k in _fix_kind(fixes))
        print(f"{name:16} ({len(calls)} calls): "
              + ", ".join(f"{k} {v}" for k, v in sorted(kinds.items())))

    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    dump = f"data/outputs/logs/guide_and_validator_{stamp}.json"
    json.dump({"document": document, "results": results}, open(dump, "w"), indent=1, default=str)
    total = usage_tracker.as_dict()
    print(f"\nresults: {dump}\ntotal: {total['llm_calls']} LLM call(s), US$ {total['cost_usd']:.4f}")


if __name__ == "__main__":
    main()

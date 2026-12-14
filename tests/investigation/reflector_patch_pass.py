"""
Investigation (P41): the Reflector's first pass over the PATCH part, alone and repeated.

The review-loop probe showed the complaint against `PatchItem.from` (rule
"present only for copy and move") born in this one call, three times in twelve
reviews with the changes of 13/Dec and never in eight without. A whole probe
costs ~40 calls and varies in everything at once; this calls only that pass,
on one fixed document, N times per variant, so its rate and its text can be
read:

    slice  old — the operation alone;   new — with the path's `parameters`
    prompt old — commit 9143031;         new — PATH PARAMETERS + operationId lines

The document comes from the real graph (Loader, Planner, Patcher, Assembler,
with the LLM), stopped before the review: the Reflector is replaced by a
function that keeps the state. It is reviewed as built, and once more with the
two json-patch media types already corrected to an array of PatchItem, as they
stood in the rounds where the complaint appeared.

    LOG_LEVEL=DEBUG uv run python tests/investigation/reflector_patch_pass.py \
        <old src dir> [N] > data/outputs/logs/reflector_patch_pass_<date>.log 2>&1

<old src dir> holds the `openapi_generator` package of commit 9143031, whose
prompts module gives the old prompt.
"""

import copy
import importlib.util
import json
import os
import re
import sys
from collections import Counter
from datetime import datetime
from typing import Any, Dict, List

import yaml

sys.path.insert(0, os.path.dirname(__file__))
from review_loop_provmns import BANK, SPEC, TARGET, _kept  # noqa: E402

from openapi_generator.config.llm_config import get_llm, usage_tracker  # noqa: E402
from openapi_generator.graph import openapi_gen_graph  # noqa: E402
from openapi_generator.nodes import reflector  # noqa: E402
from openapi_generator.nodes.reflector import (  # noqa: E402
    RULE_TYPE_GUIDE, _as_declared_gaps, _as_rule_gaps, _build_rules_block, _format_problems,
    _invented_schema_candidates, _operation_rule_ids, _serialisation_checks, _shape_candidates,
    _slice_for, _structural_checks, _validity_candidates, declared_incomplete_refs,
    document_rag_context, invoke_structured)
from openapi_generator.prompts.reflector_prompts import reflector_parts_prompt  # noqa: E402
from openapi_generator.rag.spec_index import drop_live_spec_collections  # noqa: E402
from openapi_generator.schemas.operation import ReflectorReview  # noqa: E402
from openapi_generator.utils.composition_check import (  # noqa: E402
    composition_check, keyword_property_problems)

PATH, METHOD = "/{className}={id}", "patch"


class _Stop(Exception):
    pass


def _built_state() -> Dict[str, Any]:
    """Run the graph up to the review and return the state it reached."""
    bank = json.load(open(BANK))
    bank = {**bank, "rules": [r for r in bank["rules"] if _kept(r)]}
    captured: Dict[str, Any] = {}

    def keep(state, llm=None, retriever=None):
        captured.update(copy.deepcopy(dict(state)))
        raise _Stop()

    original = openapi_gen_graph.reflector_node
    openapi_gen_graph.reflector_node = keep
    out = os.path.abspath("data/outputs/test_review_loop/reflector_patch_pass.yaml")
    try:
        openapi_gen_graph.build_openapi_gen_graph().invoke({
            "spec_doc_path": os.path.abspath(SPEC), "rules_bank": bank,
            "legacy_openapi": None, "target_mns": TARGET,
            "openapi_target_path": out, "messages": [],
        }, config={"recursion_limit": 500})
    except _Stop:
        pass
    finally:
        openapi_gen_graph.reflector_node = original
    return captured


def _old_prompt(old_src: str):
    path = os.path.join(old_src, "openapi_generator", "prompts", "reflector_prompts.py")
    spec = importlib.util.spec_from_file_location("old_reflector_prompts", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.reflector_parts_prompt


def _without_path_parameters(part_yaml: str) -> str:
    part = yaml.safe_load(part_yaml)
    for item in (part.get("paths") or {}).values():
        item.pop("parameters", None)
    return yaml.dump(part, sort_keys=False, allow_unicode=True, default_flow_style=False)


def _json_patch_fixed(document: Dict[str, Any]) -> Dict[str, Any]:
    fixed = copy.deepcopy(document)
    content = ((((fixed["paths"][PATH][METHOD]).get("requestBody") or {}).get("content")) or {})
    for media, body in content.items():
        if "json-patch" in media:
            body["schema"] = {"type": "array",
                              "items": {"$ref": "#/components/schemas/PatchItem"}}
    return fixed


def _inputs(state: Dict[str, Any], document: Dict[str, Any]) -> Dict[str, Any]:
    """The first-pass inputs for the PATCH part, built as reflector_node builds them."""
    bank = state["rules_bank"]
    rules = bank.get("rules") or []
    plan = state.get("operations_plan") or []
    legacy = state.get("legacy_openapi")
    structural = (_as_rule_gaps(_as_declared_gaps(_structural_checks(document), bank),
                                bank, legacy)
                  + _invented_schema_candidates(document, bank, legacy)
                  + composition_check(document, bank)[0]
                  + keyword_property_problems(document, bank)
                  + _serialisation_checks(document, rules)
                  + _validity_candidates(document) + _shape_candidates([]))
    op = next(o for o in plan if (o.get("kind") or "operation") == "operation"
              and o.get("path") == PATH and (o.get("method") or "").lower() == METHOD)
    gaps = declared_incomplete_refs(bank)
    op_rules, _ = _build_rules_block(rules, _operation_rule_ids(plan, op, document, len(rules)),
                                     gaps)
    spec_context, reference = document_rag_context(document, rules, plan, retriever=None)
    kept = (state.get("op_context") or {}).get(f"{METHOD} {PATH}") or {}
    return {
        "operation": f"{METHOD.upper()} {PATH}",
        "document_yaml": _slice_for(document, PATH, METHOD),
        "rules_by_operation": op_rules,
        "rule_type_guide": RULE_TYPE_GUIDE,
        "structural_report": _format_problems(
            [p for p in structural if PATH in p["where"] or not p["where"].startswith("paths")]),
        "rag_context": kept.get("rag_context") or spec_context or "(no 3GPP context)",
        "openapi_reference": kept.get("openapi_reference") or reference
        or "(no OpenAPI reference)",
    }


_FROM_31 = re.compile(r"\bfrom\b.*\b(copy|move)\b|\b(copy|move)\b.*\bfrom\b", re.I | re.S)


def _kind(issue: Dict[str, Any]) -> str:
    where, text = issue.get("where") or "", issue.get("problem") or ""
    if "PatchItem" in where and _FROM_31.search(text):
        return "PatchItem.from (copy/move)"
    if where.endswith("PatchItem.required") or ("PatchItem" in where and "value" in text
                                                 and "required" in text):
        return "PatchItem.required value (known error)"
    if "parameter" in text.lower() and "path" in text.lower():
        return "path parameters"
    if "json-patch" in where:
        return "json-patch schema"
    if "operationId" in where or "operationId" in text:
        return "operationId"
    return "other"


def main() -> None:
    old_src = sys.argv[1]
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 5
    try:
        state = _built_state()
    finally:
        drop_live_spec_collections()
    built = usage_tracker.as_dict()
    print(f"construction: {built.get('llm_calls')} call(s), US$ {built.get('cost_usd', 0):.4f}")

    document = state["final_openapi"]
    print("PatchItem as built:\n" + yaml.dump(document["components"]["schemas"].get("PatchItem"),
                                              sort_keys=False))
    prompts = {"old": _old_prompt(old_src), "new": reflector_parts_prompt}
    llm = get_llm()
    results: List[Dict[str, Any]] = []
    for doc_name, doc in (("as built", document), ("json-patch fixed", _json_patch_fixed(document))):
        base = _inputs(state, doc)
        for slice_name in ("old", "new"):
            for prompt_name in ("old", "new"):
                inputs = dict(base)
                if slice_name == "old":
                    inputs["document_yaml"] = _without_path_parameters(base["document_yaml"])
                chain = prompts[prompt_name] | llm.with_structured_output(
                    ReflectorReview, method="function_calling")
                for i in range(n):
                    try:
                        review = invoke_structured(chain, inputs, "probe PATCH pass")
                        issues = [x.model_dump() for x in review.issues]
                    except Exception as e:
                        issues = [{"where": "", "problem": f"CALL FAILED: {e}"}]
                    results.append({"doc": doc_name, "slice": slice_name,
                                    "prompt": prompt_name, "i": i, "issues": issues})
                    print(f"\n--- {doc_name} | slice {slice_name} | prompt {prompt_name} | #{i + 1}")
                    for x in issues:
                        print(f"  [{_kind(x)}] {x.get('where')}: {x.get('problem')}")

    print("\n" + "=" * 78 + "\nRATES (calls with at least one issue of the kind)")
    for doc_name in ("as built", "json-patch fixed"):
        for slice_name in ("old", "new"):
            for prompt_name in ("old", "new"):
                calls = [r for r in results if (r["doc"], r["slice"], r["prompt"])
                         == (doc_name, slice_name, prompt_name)]
                kinds = Counter(k for r in calls for k in {_kind(x) for x in r["issues"]})
                print(f"{doc_name:17} slice {slice_name:3} prompt {prompt_name:3} "
                      f"({len(calls)} calls): " + ", ".join(f"{k} {v}" for k, v in sorted(kinds.items())))

    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    dump = f"data/outputs/logs/reflector_patch_pass_{stamp}.json"
    json.dump({"document": document, "results": results}, open(dump, "w"), indent=1)
    print(f"\nresults: {dump}")
    total = usage_tracker.as_dict()
    print(f"total: {total.get('llm_calls')} LLM call(s), US$ {total.get('cost_usd', 0):.4f}")


if __name__ == "__main__":
    main()

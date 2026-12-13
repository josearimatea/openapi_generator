"""How a rule reaches the prompt: its references (P34) and its bank verdict (P39)."""

import json
from pathlib import Path

import pytest

from openapi_generator.nodes.patcher import _build_rules_block, _rule_score, _rule_verdict

ROOT = Path(__file__).resolve().parents[2]
BANK_1811 = ROOT / "data/inputs/rules/ProvMnS/rules_bank_28532-i20_full_20261118_201117.json"


def _body_rule(**more):
    rule = {"rule_type": "request_body", "source_name": "notifyX", "rule_text": "The body.",
            "openapi_mapping": {"openapi_object": "paths./x.put.callbacks.n.post.requestBody",
                                "openapi_field": "content", "openapi_value": "application/json",
                                "references": [{"file": "", "schema_name": "NotifyX"}]}}
    rule.update(more)
    return rule


# ── P34: the schema a rule names only in `references` ─────────────────────

def test_a_rule_carries_the_schema_it_names_in_references():
    block, _ = _build_rules_block([_body_rule()], [0])
    assert "references : '#/components/schemas/NotifyX'" in block


def test_an_external_reference_keeps_its_file():
    rule = _body_rule()
    rule["openapi_mapping"]["references"] = [
        {"file": "TS28623_ComDefs.yaml", "schema_name": "Float"},
        {"file": "TS28623_ComDefs.yaml", "schema_name": "Float"},   # said twice, written once
    ]
    block, _ = _build_rules_block([rule], [0])
    assert "references : 'TS28623_ComDefs.yaml#/components/schemas/Float'\n" in block + "\n"


def test_a_rule_without_references_has_no_line():
    rule = _body_rule()
    rule["openapi_mapping"]["references"] = []
    block, _ = _build_rules_block([rule], [0])
    assert "references" not in block


def test_the_request_bodies_of_18_nov_reach_the_prompt_with_their_schema():
    if not BANK_1811.exists():
        pytest.skip("the bank of 18/Nov is not here")
    rules = json.loads(BANK_1811.read_text(encoding="utf-8"))["rules"]
    bodies = [i for i, r in enumerate(rules) if r.get("rule_type") == "request_body"]
    assert len(bodies) == 11
    for i in bodies:
        block, _ = _build_rules_block(rules, [i])
        names = [r["schema_name"] for r in rules[i]["openapi_mapping"]["references"]]
        assert names and all(f"/components/schemas/{n}'" in block for n in names), i
    block, _ = _build_rules_block(rules, [i for i in bodies if rules[i]["source_name"] == "notifyMOICreation"])
    assert "'#/components/schemas/NotifyMoiCreation'" in block


# ── P39: no rule is dropped by its score ──────────────────────────────────

def test_a_rejected_rule_goes_to_review_with_its_score_and_never_away():
    rule = _body_rule(validation_passed=False, discard_suggestion=True, reflection_flagged=True,
                      reflector_score=0.1, reflection_reasoning="It is in the table.",
                      validation_notes="Force-included at max attempts. Failed: not in the clause")
    assert _rule_verdict(rule) == ("review", "not in the clause")
    block, buckets = _build_rules_block([rule], [0])
    assert buckets == {"ok": [], "review": [0]}
    assert "status     : DISPUTED" in block
    assert "objection  : not in the clause" in block
    assert "defence    : It is in the table." in block
    assert "bank score : 0.10" in block
    assert "suggested discarding it" in block


def test_an_approved_rule_is_validated_whatever_its_score():
    rule = _body_rule(validation_passed=True, reflector_score=0.0, reflection_flagged=True)
    block, buckets = _build_rules_block([rule], [0])
    assert buckets == {"ok": [0], "review": []}
    assert "VALIDATED" in block and "score" not in block


@pytest.mark.parametrize("rule, score", [
    ({"reflector_score": 0.25}, 0.25),                    # what the bank writes
    ({"reflection_confidence": 0.9}, 0.9),                # what older banks wrote
    ({"reflector_score": 0.4, "reflection_confidence": 0.9}, 0.4),
    ({"reflection_confidence": None}, None),
    ({}, None),
])
def test_the_score_is_read_from_the_field_the_bank_writes(rule, score):
    assert _rule_score(rule) == score

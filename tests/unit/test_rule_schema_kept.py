"""A schema a rule defines is never reported as unreferenced, nor removed by a correction (P47)."""

import pytest

from openapi_generator.nodes import patcher, reflector
from openapi_generator.schemas.operation import PatcherCorrectionEdits, PatcherEdit
from tests.unit._fakes import FakeLLM

BANK = {"rules": [{
    "rule_type": "schema_property", "rule_text": "The enumeration shall contain a and b.",
    "openapi_mapping": {"openapi_object": "components/schemas/Kinds", "openapi_field": "enum",
                        "openapi_value": "[a, b]"}}]}


def _document():
    # Kinds is defined by the rule and referenced by nothing; Stray has no rule.
    return {"paths": {}, "components": {"schemas": {
        "Kinds": {"type": "string", "enum": ["a", "b"]},
        "Stray": {"type": "object"}}}}


@pytest.fixture(autouse=True)
def no_rag(monkeypatch):
    monkeypatch.setattr(reflector, "document_rag_context", lambda *a, **k: ("", ""))


def test_the_unreferenced_candidate_is_dropped_for_a_schema_a_rule_defines():
    candidates = reflector._without_unreferenced_rule_schemas(
        reflector._structural_checks(_document()), BANK)
    wheres = [c["where"] for c in candidates]
    assert "components.schemas.Kinds" not in wheres
    assert "components.schemas.Stray" in wheres


def test_other_candidates_at_a_rule_schema_are_kept():
    problems = [{"where": "components.schemas.Kinds", "problem": "something else"}]
    assert reflector._without_unreferenced_rule_schemas(problems, BANK) == problems


def _correct(edits):
    answer = PatcherCorrectionEdits(edits=edits, applied=[e.where for e in edits])
    state = {"final_openapi": _document(), "rules_bank": BANK,
             "validation_errors": [{"action": "remove", "ref": "components.schemas.Kinds",
                                    "instruction": "x"}]}
    return patcher.patcher_node(state, llm=FakeLLM(answer))["final_openapi"]


def test_the_removal_of_a_schema_a_rule_defines_is_undone(caplog):
    with caplog.at_level("WARNING"):
        out = _correct([PatcherEdit(action="remove", where="components.schemas.Kinds")])
    assert out["components"]["schemas"]["Kinds"] == _document()["components"]["schemas"]["Kinds"]
    assert "removal of components.schemas.Kinds undone" in caplog.text


def test_the_removal_of_a_schema_without_a_rule_goes_through():
    out = _correct([PatcherEdit(action="remove", where="components.schemas.Stray")])
    assert "Stray" not in out["components"]["schemas"]


def test_an_edit_inside_a_rule_schema_still_goes_through():
    out = _correct([PatcherEdit(action="set", where="components.schemas.Kinds.description",
                                value="The kinds.")])
    assert out["components"]["schemas"]["Kinds"]["description"] == "The kinds."

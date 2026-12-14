"""The review reads the API, not the generator's record; left-out rules carry the decision (P41, P27)."""

import pytest

from openapi_generator.nodes import reflector, validator
from openapi_generator.nodes.patcher import _build_rules_block
from openapi_generator.schemas.operation import ReflectorReview, ValidatorFix, ValidatorVerdict
from openapi_generator.utils.review_view import is_generator_record, review_view
from tests.unit._fakes import FakeLLM

RECORD = {"error-responses": ["[rule 1] paths./x.get.responses.4XX: left out"]}


@pytest.fixture(autouse=True)
def no_rag(monkeypatch):
    monkeypatch.setattr(reflector, "document_rag_context", lambda *a, **k: ("", ""))


def _doc():
    return {"paths": {"/x": {"get": {"responses": {"200": {"description": "ok"},
                                                   "default": {"description": "error"}}}}},
            "x-ai-generation": RECORD}


def test_the_view_leaves_the_record_out_and_the_document_untouched():
    doc = _doc()
    assert "x-ai-generation" not in review_view(doc)
    assert doc["x-ai-generation"] == RECORD


def test_the_places_of_the_record():
    assert is_generator_record("x-ai-generation.error-responses")
    assert is_generator_record("'x-ai-generation'")
    assert not is_generator_record("paths./x.get.responses.4XX")


def test_the_reflector_neither_sees_nor_confirms_the_record():
    review = ReflectorReview(issues=[
        {"where": "x-ai-generation.error-responses", "problem": "rules ask for 4XX",
         "severity": "warning"}], summary="s")
    llm = FakeLLM(review)
    out = reflector.reflector_node({"final_openapi": _doc()}, llm=llm)
    assert out["fragment_reflection"]["problems"] == []
    assert all("left out" not in prompt for prompt in llm.prompts)


def test_the_validator_drops_a_fix_to_the_record():
    verdict = ValidatorVerdict(fixes=[
        ValidatorFix(action="change", where="x-ai-generation.error-responses", instruction="x"),
        ValidatorFix(action="change", where="paths./x.get.responses.200", instruction="y")])
    llm = FakeLLM(verdict)
    out = validator.validator_node(
        {"final_openapi": _doc(),
         "fragment_reflection": {"problems": [{"where": "paths./x", "problem": "p"}]}}, llm=llm)
    assert [e["ref"] for e in out["validation_errors"]] == ["paths./x.get.responses.200"]
    assert "left out" not in llm.prompts[0]


def _response(code):
    return {"rule_type": "response", "rule_text": f"{code} error.",
            "openapi_mapping": {"openapi_object": "paths./x.get.responses",
                                "openapi_field": code, "openapi_value": "ErrorResponse"}}


def test_a_rule_left_out_by_the_error_response_choice_carries_the_decision():
    rules = [_response("default"), _response("4XX"), _response("5XX")]
    block, _ = _build_rules_block(rules, [0, 1, 2])
    assert block.count("decision   : LEFT OUT BY THE GENERATOR") == 2
    assert "[0]" in block.split("decision")[0]

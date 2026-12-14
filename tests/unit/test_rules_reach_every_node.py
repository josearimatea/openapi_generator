"""The Validator and the Patcher's correction read the rules as the others do (P41).

The Reflector and the Patcher's construction had the rules and the guide to
their types; the Validator had neither, and the correction had no guide. A fix
written without them filled what it rewrote from nothing.
"""

import pytest

from openapi_generator.nodes import patcher, reflector, validator
from openapi_generator.schemas.operation import (
    PatcherCorrectionEdits, ValidatorFix, ValidatorVerdict)
from openapi_generator.schemas.rule_types import format_for_prompt
from tests.unit._fakes import FakeLLM

RULE = {"rule_type": "schema_property",
        "rule_text": "The PatchItem op attribute is a PatchOperation.",
        "openapi_mapping": {"openapi_object": "components/schemas/PatchItem",
                            "openapi_field": "properties.op",
                            "openapi_value": "#/components/schemas/PatchOperation",
                            "references": []}}


@pytest.fixture(autouse=True)
def no_rag(monkeypatch):
    monkeypatch.setattr(reflector, "document_rag_context", lambda *a, **k: ("", ""))


def _state():
    return {
        "final_openapi": {"paths": {}, "components": {"schemas": {
            "PatchItem": {"type": "object", "properties": {"op": {"type": "string"}}}}}},
        "rules_bank": {"rules": [RULE]},
        "operations_plan": [{"kind": "schema", "name": "PatchItem", "source_rule_ids": [0]}],
        "fragment_reflection": {"problems": [{"where": "components.schemas.PatchItem",
                                              "problem": "x"}]},
        "validation_errors": [{"action": "change", "ref": "components.schemas.PatchItem",
                               "instruction": "x"}],
    }


def test_the_validator_reads_the_rules_and_the_guide():
    llm = FakeLLM(ValidatorVerdict(fixes=[
        ValidatorFix(action="change", where="components.schemas.PatchItem", instruction="x")]))
    validator.validator_node(_state(), llm=llm)
    prompt = llm.prompts[0]
    assert "The PatchItem op attribute is a PatchOperation." in prompt
    assert "schema_property" in prompt and "RULE TYPES" in prompt


def test_the_correction_reads_the_guide():
    llm = FakeLLM(PatcherCorrectionEdits(edits=[], applied=[]))
    patcher.patcher_node(_state(), llm=llm)
    assert "RULE TYPES" in llm.prompts[0] and "schema_property" in llm.prompts[0]


def test_the_guide_says_a_condition_on_a_property_is_no_composition():
    guide = format_for_prompt(["schema_property"])
    assert "does not ask for the schema to be restructured" in guide
    assert "Only a rule whose openapi_field is allOf, oneOf or anyOf" in guide


# ── Which rules: those of the places a round touches ─────────────────────

from openapi_generator.nodes.reflector import _cited_rule_ids, rule_ids_for_places  # noqa: E402

_PLAN = [
    {"kind": "path", "path": "/x/{id}", "source_rule_ids": [0]},
    {"kind": "operation", "path": "/x/{id}", "method": "patch", "source_rule_ids": [1]},
    {"kind": "operation", "path": "/x/{id}", "method": "put", "source_rule_ids": [2]},
    {"kind": "callback", "path": "/x/{id}", "method": "put", "source_rule_ids": [3]},
    {"kind": "schema", "name": "PatchItem", "source_rule_ids": [4, 5]},
    {"kind": "schema", "name": "PatchOperation", "source_rule_ids": [6]},
    {"kind": "schema", "name": "Notification", "source_rule_ids": [7]},
    {"kind": "schema", "name": "Other", "source_rule_ids": [8]},
]
_DOC = {
    "paths": {"/x/{id}": {
        "parameters": [{"name": "id", "in": "path"}],
        "patch": {"requestBody": {"content": {"application/json-patch+json": {"schema": {
            "type": "array", "items": {"$ref": "#/components/schemas/PatchItem"}}}}}},
        "put": {"responses": {"201": {"description": "ok"}},
                "callbacks": {"n": {"{$request.body#/u}": {"post": {"requestBody": {"content": {
                    "application/json": {"schema": {"$ref": "#/components/schemas/Notification"}}}}}}}}},
    }},
    "components": {"schemas": {
        "PatchItem": {"properties": {"op": {"$ref": "#/components/schemas/PatchOperation"}}},
        "PatchOperation": {"enum": ["add"]}, "Notification": {}, "Other": {}}},
}


def _ids(place, cited=()):
    return rule_ids_for_places(_PLAN, _DOC, [place], list(cited), 9)


def test_a_schema_brings_its_rules_and_those_of_the_schemas_it_reaches():
    assert _ids("components.schemas.PatchItem.properties.from") == ([4, 5, 6], [])


def test_an_operation_brings_its_path_and_the_schemas_it_reaches():
    assert _ids("paths./x/{id}.patch.requestBody.content.application/json-patch+json.schema") \
        == ([0, 1, 4, 5, 6], [])


def test_outside_its_callbacks_an_operation_leaves_them_out():
    assert _ids("paths./x/{id}.put.responses.201") == ([0, 2], [])


def test_inside_a_callback_the_operation_comes_whole():
    ids, _ = _ids("paths./x/{id}.put.callbacks.n")
    assert {2, 3, 7} <= set(ids)


def test_the_path_itself_brings_only_its_own_rules():
    assert _ids("paths./x/{id}.parameters") == ([0], [])


def test_a_place_naming_two_operations_brings_both():
    ids, unplaced = _ids("paths./x/{id}.put.operationId and paths./x/{id}.patch.operationId")
    assert {1, 2} <= set(ids) and unplaced == []


def test_the_top_level_has_no_rule_and_cited_rules_come_along():
    assert _ids("servers", cited=[8]) == ([8], [])


def test_a_place_that_is_no_address_is_set_apart():
    assert _ids("the document as a whole") == ([], ["the document as a whole"])


def test_rule_numbers_cited_in_a_text():
    assert _cited_rule_ids("rule 31 and rules 4 and 5; rule [14]") == [31, 4, 5, 14]


def test_the_validator_gets_only_the_rules_of_the_places():
    state = _state()
    state["rules_bank"] = {"rules": [RULE, {**RULE, "rule_text": "A rule of another schema."}]}
    state["operations_plan"] = [{"kind": "schema", "name": "PatchItem", "source_rule_ids": [0]},
                                {"kind": "schema", "name": "Other", "source_rule_ids": [1]}]
    llm = FakeLLM(ValidatorVerdict(fixes=[]))
    validator.validator_node(state, llm=llm)
    assert "The PatchItem op attribute is a PatchOperation." in llm.prompts[0]
    assert "A rule of another schema." not in llm.prompts[0]

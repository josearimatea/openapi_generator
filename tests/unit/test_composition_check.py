"""A oneOf / anyOf is checked against the way its rules describe it (P29)."""

import copy
import json
from pathlib import Path

import pytest
import yaml

from openapi_generator.prompts.patcher_prompts import patcher_prompt, piece_task
from openapi_generator.utils.composition_check import composition_check, split_members

ROOT = Path(__file__).resolve().parents[2]
OFFICIAL = ROOT / "data/inputs/official/ProvMnS/rel_18_TS28532_ProvMnS.yaml"
BANK_1811 = (ROOT.parent / "openapi_rulesbank/data/outputs/rules_bank/ProvMnS/Final_rules"
             / "rules_bank_28532-i20_full_20261118_201117.json")


def _rule(schema, field, value):
    return {"rule_type": "schema_property", "source_name": schema,
            "openapi_mapping": {"openapi_object": f"components/schemas/{schema}",
                                "openapi_field": field, "openapi_value": value}}


BANK = {"rules": [
    _rule("Thing", "oneOf", "[object, anyOf: [$ref: 'A.yaml#/x', $ref: 'B.yaml#/y']]"),
    _rule("Thing", "anyOf", "[$ref: 'A.yaml#/x', $ref: 'B.yaml#/y']"),
    _rule("Thing", "properties.id", "string"),
    _rule("Thing", "required", "[id]"),
]}
NESTED = {"anyOf": [{"$ref": "A.yaml#/x"}, {"$ref": "B.yaml#/y"}]}
RIGHT = {"oneOf": [{"type": "object", "properties": {"id": {"type": "string"}}, "required": ["id"]},
                   NESTED]}
WRONG = {"type": "object", "properties": {"id": {"type": "string"}}, "required": ["id"],
         "oneOf": [{"type": "object"}, NESTED], "anyOf": NESTED["anyOf"]}


def _doc(schema):
    return {"components": {"schemas": {"Thing": schema}}}


def test_members_are_split_at_the_top_level_only():
    assert split_members("[object, anyOf: [$ref: 'a,b', $ref: 'c']]") == \
        ["object", "anyOf: [$ref: 'a,b', $ref: 'c']"]
    assert split_members("[integer, $ref: 'X']") == ["integer", "$ref: 'X'"]


def test_the_composition_built_as_its_rules_say_passes():
    assert composition_check(_doc(RIGHT), BANK) == ([], [])


def test_content_beside_the_composition_is_reported():
    problems, _ = composition_check(_doc(WRONG), BANK)
    texts = [p["problem"] for p in problems]
    assert len(texts) == 2 and all(t.startswith("COMPOSITION MISASSEMBLED") for t in texts)
    assert "properties, required written beside the oneOf of Thing" in texts[0]
    assert "the anyOf of Thing is written beside its oneOf" in texts[1]


def test_two_inline_objects_are_recorded_not_guessed():
    bank = {"rules": [_rule("Level", "oneOf", "[object, object]"),
                      _rule("Level", "properties.up", "string")]}
    document = {"components": {"schemas": {"Level": {
        "oneOf": [{"type": "object"}, {"type": "object"}], "properties": {"up": {"type": "string"}}}}}}
    assert composition_check(document, bank) == ([], ["Level"])


def test_a_composition_of_types_alone_has_nothing_to_place():
    bank = {"rules": [_rule("Value", "oneOf", "[integer, $ref: 'X.yaml#/v']")]}
    document = {"components": {"schemas": {"Value": {"oneOf": [{"type": "integer"}, {"$ref": "X.yaml#/v"}]}}}}
    assert composition_check(document, bank) == ([], [])


def test_the_patcher_is_taught_the_form():
    task = piece_task("schema")
    assert "belong INSIDE its `object` member" in task
    assert "the rules of TS 28.532's Resource" in task
    assert "belong INSIDE" not in piece_task("operation")   # only a schema piece needs it
    # The example adds no template variable.
    assert "type" not in patcher_prompt.input_variables


def test_the_official_resource_passes_and_its_misassembly_is_caught():
    if not (OFFICIAL.exists() and BANK_1811.exists()):
        pytest.skip("the official document or the bank of 18/Nov is not here")
    document = yaml.safe_load(OFFICIAL.read_text(encoding="utf-8"))
    bank = json.loads(BANK_1811.read_text(encoding="utf-8"))
    assert composition_check(document, bank) == ([], [])

    wrong = copy.deepcopy(document)
    obj, nested = wrong["components"]["schemas"]["Resource"]["oneOf"]
    wrong["components"]["schemas"]["Resource"] = {
        "type": "object", **{k: v for k, v in obj.items() if k != "type"},
        "oneOf": [{"type": "object"}, nested], "anyOf": nested["anyOf"]}
    problems, _ = composition_check(wrong, bank)
    assert {p["where"] for p in problems} == {"components.schemas.Resource"} and len(problems) == 2


def test_a_schema_keyword_written_as_a_property_is_reported():
    from openapi_generator.utils.composition_check import keyword_property_problems
    bank = {"rules": [_rule("Thing", "oneOf", "[object, $ref: 'A.yaml#/x']"),
                      _rule("Thing", "additionalProperties", "array of object"),
                      _rule("Thing", "properties.id", "string")]}
    document = {"components": {"schemas": {"Thing": {"oneOf": [
        {"type": "object", "properties": {"id": {"type": "string"},
                                          "additionalProperties": {"type": "array"}}},
        {"$ref": "A.yaml#/x"}]}}}}
    problems = keyword_property_problems(document, bank)
    assert [p["where"] for p in problems] == [
        "components.schemas.Thing.oneOf[0].properties.additionalProperties"]
    assert problems[0]["problem"].startswith("SCHEMA KEYWORD WRITTEN AS A PROPERTY")


def test_a_real_property_named_like_a_keyword_is_left_alone():
    from openapi_generator.utils.composition_check import keyword_property_problems
    bank = {"rules": [_rule("Thing", "required", "[items]"),
                      _rule("Thing", "properties.items", "array of string")]}
    document = {"components": {"schemas": {"Thing": {
        "type": "object", "properties": {"items": {"type": "array"}}, "required": ["items"]}}}}
    assert keyword_property_problems(document, bank) == []

"""The gaps the rules bank declares reach the document and the review (P16, P7),
and a parameter's stated serialisation is checked (P11)."""

import json
from pathlib import Path

import pytest
import yaml

from openapi_generator.nodes.loader import _provenance
from openapi_generator.nodes.patcher import _build_rules_block
from openapi_generator.nodes.reflector import _as_declared_gaps, _serialisation_checks
from openapi_generator.utils.bank_gaps import (
    bank_gap_report,
    declared_gap_types,
    declared_incomplete_refs,
)

ROOT = Path(__file__).resolve().parents[2]
BANK_0911 = ROOT.parent / "openapi_rulesbank/docs/run_provmns_20261109/banco.json"


def _rule(section, rule_type, name, obj, field, value):
    return {"section_id": section, "rule_type": rule_type, "source_name": name,
            "validation_passed": True,
            "openapi_mapping": {"openapi_object": obj, "openapi_field": field,
                                "openapi_value": value}}


def _bank():
    rules = [
        _rule("1", "schema_property", "Item", "components/schemas/Item", "type", "object"),
        _rule("2", "response", "updateItem", "paths./items/{id}.patch.responses", "default",
              "oneOf: [$ref: '#/components/schemas/ErrA', $ref: '#/components/schemas/ErrB', "
              "$ref: '#/components/schemas/Item']"),
        _rule("3", "query_parameter", "fields", "paths./items/{id}.get",
              "parameters[in=query,name=fields]", "array of string; style: form; explode: false"),
    ]
    entry = {"section_id": "2", "rule_type": "response", "source_name": "updateItem",
             "openapi_object": "paths./items/{id}.patch.responses", "openapi_field": "default",
             "reason": "$ref to 'ErrA' not completed: no section stated whether 'ErrA' is "
                       "local or imported."}
    return {"rules": rules, "metadata": {
        "rules_never_completed": [entry],
        "unresolved_missing": [{"section": "7", "request": "a 404 response", "origin": "asked_not_created"}],
    }}


def test_every_undefined_type_of_an_incomplete_rule_is_a_declared_gap():
    gaps = declared_incomplete_refs(_bank())
    assert list(gaps) == [1]
    # ErrB is undefined too though the reason names only ErrA; Item is defined.
    assert gaps[1]["types"] == ["ErrA", "ErrB"]
    assert declared_gap_types(_bank()) == {"ErrA": [1], "ErrB": [1]}


def test_the_rule_carries_the_gap_into_the_prompt():
    bank = _bank()
    block, _ = _build_rules_block(bank["rules"], [1], declared_incomplete_refs(bank))
    assert "DECLARED BY THE RULES BANK" in block
    assert "do not define ErrA, ErrB" in block


def test_the_review_reads_a_declared_gap_as_one():
    candidates = [{"where": "paths./items/{id}.patch.responses.default",
                   "problem": "#/components/schemas/ErrB names a schema this document does not define"},
                  {"where": "x", "problem": "#/components/schemas/Other names a schema this "
                                            "document does not define"}]
    out = _as_declared_gaps(candidates, _bank())
    assert "DECLARED GAP" in out[0]["problem"] and "rules [1]" in out[0]["problem"]
    assert out[1] == candidates[1]


def test_the_document_records_what_the_bank_did_not_finish():
    bank = _bank()
    report = bank_gap_report(bank)
    assert report["rules-never-completed"][0].startswith(
        "[section 2] paths./items/{id}.patch.responses.default: $ref to 'ErrA'")
    assert report["unresolved-missing"] == [
        "section: 7; request: a 404 response; origin: asked_not_created"]
    bank["metadata"]["source_document"] = "spec.md"
    assert _provenance(bank)["rules-bank"]["rules-never-completed"] == report["rules-never-completed"]
    assert bank_gap_report({"metadata": {}}) == {}


def test_the_bank_of_09_nov_declares_eight_rules_and_two_types_on_the_patch():
    if not BANK_0911.exists():
        pytest.skip("the rulesbank's run of 09/Nov is not here")
    bank = json.loads(BANK_0911.read_text(encoding="utf-8"))
    gaps = declared_incomplete_refs(bank)
    assert len(gaps) == len(bank["metadata"]["rules_never_completed"]) == 8
    patch_default = [g for i, g in gaps.items()
                     if bank["rules"][i]["openapi_mapping"]["openapi_object"].endswith(".patch.responses")]
    assert patch_default and set(patch_default[0]["types"]) == {"ErrorResponseDefault", "ErrorResponsePatch"}


def _document(param):
    return {"paths": {"/items/{id}": {"get": {"parameters": [param],
                                              "responses": {"200": {"description": "ok"}}}}}}


def test_an_omitted_field_that_means_something_else_is_reported():
    # The rule states explode: false; omitted, explode defaults to true for form.
    problems = _serialisation_checks(
        _document({"name": "fields", "in": "query", "schema": {"type": "array"}}), _bank()["rules"])
    assert [p["where"] for p in problems] == ["paths./items/{id}.get.parameters[0]"]
    text = problems[0]["problem"]
    assert text.startswith("SERIALISATION DIFFERS FROM ITS RULE — nothing was changed.")
    assert "explode: true (not written; the OpenAPI default)" in text
    assert "style:" not in text.split("means", 1)[1]   # form is the default, and what the rule states


def test_a_written_value_that_contradicts_the_rule_is_reported():
    param = {"name": "fields", "in": "query", "style": "spaceDelimited", "explode": False,
             "schema": {"type": "array"}}
    problems = _serialisation_checks(_document(param), _bank()["rules"])
    assert "style: spaceDelimited" in problems[0]["problem"]


def test_omitting_the_default_the_rule_states_is_the_same_contract():
    bank = _bank()
    bank["rules"][2]["openapi_mapping"]["openapi_value"] = "Scope; style: form; explode: true"
    param = {"name": "fields", "in": "query", "schema": {"type": "string"}}
    assert _serialisation_checks(_document(param), bank["rules"]) == []


def test_a_serialisation_as_stated_passes():
    param = {"name": "fields", "in": "query", "style": "form", "explode": False,
             "schema": {"type": "array"}}
    assert _serialisation_checks(_document(param), _bank()["rules"]) == []


def test_the_official_document_matches_every_serialisation_the_bank_states():
    official = ROOT / "data/inputs/official/ProvMnS/rel_18_TS28532_ProvMnS.yaml"
    if not (BANK_0911.exists() and official.exists()):
        pytest.skip("the bank of 09/Nov or the official document is not here")
    bank = json.loads(BANK_0911.read_text(encoding="utf-8"))
    document = yaml.safe_load(official.read_text(encoding="utf-8"))
    assert _serialisation_checks(document, bank["rules"]) == []


def test_the_guide_says_what_an_empty_required_means():
    from openapi_generator.schemas.rule_types import RULE_TYPES
    guidance = RULE_TYPES["schema_property"].guidance
    assert "A `required` whose list is empty ([])" in guidance
    assert "write no `required` at all" in guidance
    assert "sits beside `properties`, never inside it" in guidance

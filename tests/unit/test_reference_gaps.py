"""The generator defines only the schemas a rule targets (P7, P3): a $ref to a
type no rule defines stays without a target and is recorded, and a schema no
rule defines is reported as invented."""

import json
from pathlib import Path

import pytest
import yaml

from openapi_generator.nodes.assembler import _write_final_yaml
from openapi_generator.nodes.reflector import _as_declared_gaps, _as_rule_gaps, _invented_schema_candidates
from openapi_generator.prompts.patcher_prompts import _SYSTEM as PATCHER_SYSTEM
from openapi_generator.utils.reference_gaps import (
    invented_schemas,
    unresolved_reference_report,
    unresolved_references,
)

ROOT = Path(__file__).resolve().parents[2]
RUN_2009 = ROOT / "data/outputs/test_pipeline/provmns_20260920_184338.yaml"
BANK_1509 = ROOT / "data/inputs/rules/ProvMnS/rules_bank_28532-i20_full_20260915_214107.json"
OFFICIAL = ROOT / "data/inputs/official/ProvMnS/rel_18_TS28532_ProvMnS.yaml"
BANK_1811 = (ROOT.parent / "openapi_rulesbank/data/outputs/rules_bank/ProvMnS/Final_rules"
             / "rules_bank_28532-i20_full_20261118_201117.json")


def _bank(*names):
    return {"rules": [{"rule_type": "schema_property", "source_name": n,
                       "openapi_mapping": {"openapi_object": f"components/schemas/{n}",
                                           "openapi_field": "type", "openapi_value": "object"}}
                      for n in names]}


def _document(**schemas):
    return {"paths": {"/items": {"get": {"responses": {
        "200": {"content": {"application/json": {"schema": {"$ref": "#/components/schemas/Item"}}}},
        "default": {"content": {"application/json": {"schema": {"$ref": "#/components/schemas/Error"}}}},
    }}}}, "components": {"schemas": schemas}}


def test_a_reference_without_target_says_whether_a_rule_defines_it():
    gaps = unresolved_references(_document(), _bank("Item"))
    assert gaps["Item"]["has_rule"] is True
    assert gaps["Error"]["has_rule"] is False
    assert gaps["Error"]["where"] == ["paths./items.get.responses.default.content.application/json.schema"]


def test_the_report_lists_each_reference_once():
    lines = unresolved_reference_report(_document(Item={"type": "object"}), _bank("Item"))
    assert len(lines) == 1 and lines[0].startswith("#/components/schemas/Error — referenced at")
    assert "no rule of the rules bank defines it" in lines[0]


def test_a_schema_no_rule_defines_is_invented_unless_the_legacy_has_it():
    document = _document(Item={"type": "object"}, Error={"type": "object"}, Old={"type": "string"})
    legacy = {"components": {"schemas": {"Old": {"type": "string"}}}}
    assert invented_schemas(document, _bank("Item"), legacy) == ["Error"]
    candidates = _invented_schema_candidates(document, _bank("Item"), legacy)
    assert [c["where"] for c in candidates] == ["components.schemas.Error"]
    assert candidates[0]["problem"].startswith("SCHEMA WITHOUT A RULE")


def test_the_review_is_told_to_leave_a_reference_no_rule_backs():
    candidates = [
        {"where": "a", "problem": "#/components/schemas/Error names a schema this document does not define"},
        {"where": "b", "problem": "#/components/schemas/Item names a schema this document does not define"},
    ]
    out = _as_rule_gaps(candidates, _bank("Item"))
    assert "NO RULE DEFINES IT" in out[0]["problem"] and "do not define Error" in out[0]["problem"]
    assert out[1] == candidates[1]          # a rule defines Item: it was lost, bring it back


def test_a_declared_gap_is_not_marked_twice():
    bank = {"rules": [{"rule_type": "response", "section_id": "2", "source_name": "op",
                       "openapi_mapping": {"openapi_object": "paths./items.get.responses",
                                           "openapi_field": "default",
                                           "openapi_value": "$ref: '#/components/schemas/Error'"}}],
            "metadata": {"rules_never_completed": [
                {"section_id": "2", "rule_type": "response", "source_name": "op",
                 "openapi_object": "paths./items.get.responses", "openapi_field": "default",
                 "reason": "origin not stated"}]}}
    candidate = [{"where": "a", "problem": "#/components/schemas/Error names a schema this "
                                          "document does not define"}]
    out = _as_rule_gaps(_as_declared_gaps(candidate, bank), bank)
    assert "DECLARED GAP" in out[0]["problem"] and "NO RULE DEFINES IT" not in out[0]["problem"]


def test_the_patcher_defines_only_what_a_rule_targets():
    assert "or when this operation references it" not in PATCHER_SYSTEM
    assert "Never define a schema that no rule given to you targets" in PATCHER_SYSTEM


def test_the_written_document_records_its_unresolved_references(tmp_path):
    document = {"openapi": "3.0.1", "info": {"title": "t", "version": "1"},
                "x-ai-generation": {"generator": "openapi_generator"}, **_document(Item={"type": "object"})}
    out = _write_final_yaml(document, str(tmp_path / "out.yaml"), _bank("Item"))
    written = yaml.safe_load(Path(out).read_text(encoding="utf-8"))
    assert written["x-ai-generation"]["unresolved-references"][0].startswith("#/components/schemas/Error")
    assert "unresolved-references" not in document["x-ai-generation"]   # the state is not touched


def test_the_run_of_20_sep_invented_the_seven_imported_types():
    if not (RUN_2009.exists() and BANK_1509.exists()):
        pytest.skip("the run of 20/Sep or its bank is not here")
    document = yaml.safe_load(RUN_2009.read_text(encoding="utf-8"))
    bank = json.loads(BANK_1509.read_text(encoding="utf-8"))
    assert invented_schemas(document, bank) == [
        "AttributeValueChangeSet", "ErrorResponse", "ErrorResponseDefault", "ErrorResponseGet",
        "ErrorResponsePatch", "Filter", "Uri"]


def test_the_official_document_has_nothing_invented_nor_unresolved_for_the_bank_of_18_nov():
    if not (OFFICIAL.exists() and BANK_1811.exists()):
        pytest.skip("the official document or the bank of 18/Nov is not here")
    document = yaml.safe_load(OFFICIAL.read_text(encoding="utf-8"))
    bank = json.loads(BANK_1811.read_text(encoding="utf-8"))
    assert invented_schemas(document, bank) == []
    assert unresolved_reference_report(document, bank) == []

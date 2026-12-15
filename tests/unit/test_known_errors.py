"""Known errors of the rules bank, corrected from the project's document (P40)."""

import pytest

from openapi_generator.graph.openapi_gen_graph import finish_node
from openapi_generator.nodes import assembler, validator
from openapi_generator.schemas.operation import ValidatorFix, ValidatorVerdict
from openapi_generator.utils import known_errors as known
from tests.unit._fakes import FakeLLM

@pytest.fixture(autouse=True)
def no_rag(monkeypatch):
    from openapi_generator.nodes import reflector
    monkeypatch.setattr(reflector, "document_rag_context", lambda *a, **k: ("", ""))


ENTRY = {"id": "patchitem-required-value", "where": "components.schemas.PatchItem.required",
         "action": "remove_value", "value": "value", "evidence": {"decided_by": "x"}}


def _doc(required):
    return {"paths": {}, "components": {"schemas": {
        "PatchItem": {"type": "object", "properties": {"op": {}, "path": {}, "value": {}},
                      "required": required}}}}


def test_the_project_document_of_28532_holds_the_two_entries():
    entries = known.load_known_errors("28532", "ProvMnS")
    assert [e["where"] for e in entries] == ["components.schemas.MoiChange.required",
                                             "components.schemas.PatchItem.required"]
    assert all(e["action"] == "remove_value" and e["value"] == "value" for e in entries)
    assert all(e["evidence"]["decided_by"] and e["evidence"]["normative"] for e in entries)


def test_a_specification_without_a_document_has_no_entries(tmp_path):
    assert known.load_known_errors("99999", "ProvMnS", str(tmp_path)) == []
    assert known.load_known_errors("", "ProvMnS") == []


def test_an_entry_without_evidence_is_left_out(tmp_path):
    (tmp_path / "ts_12345.yaml").write_text(
        'spec_number: "12345"\nentries:\n  - {id: a, mns: ProvMnS, where: x.y, action: remove}\n',
        encoding="utf-8")
    assert known.load_known_errors("12345", "ProvMnS", str(tmp_path)) == []


def test_the_entries_of_another_service_are_not_used():
    assert known.load_known_errors("28532", "PerfMnS") == []


def test_the_service_is_compared_without_case():
    assert len(known.load_known_errors("28532", "provmns")) == 2


def test_a_run_without_a_service_uses_no_entry():
    assert known.load_known_errors("28532", "") == []


def _one_entry(tmp_path, mns_line):
    (tmp_path / "ts_12345.yaml").write_text(
        'spec_number: "12345"\nentries:\n'
        '  - id: a\n' + mns_line +
        '    where: x.y\n    action: remove\n    evidence: {decided_by: d}\n', encoding="utf-8")


def test_an_entry_without_mns_is_not_used(tmp_path, caplog):
    _one_entry(tmp_path, "")
    with caplog.at_level("WARNING"):
        assert known.load_known_errors("12345", "ProvMnS", str(tmp_path)) == []
    assert "names no service" in caplog.text


def test_an_entry_may_name_several_services(tmp_path):
    _one_entry(tmp_path, "    mns: [ProvMnS, PerfMnS]\n")
    assert [e["id"] for e in known.load_known_errors("12345", "PerfMnS", str(tmp_path))] == ["a"]
    assert [e["id"] for e in known.load_known_errors("12345", "ProvMnS", str(tmp_path))] == ["a"]
    assert known.load_known_errors("12345", "HeartbeatNtf", str(tmp_path)) == []


def test_the_entry_is_applied_and_recorded():
    doc = _doc(["op", "path", "value"])
    report = known.apply_known_errors(doc, [ENTRY])
    assert doc["components"]["schemas"]["PatchItem"]["required"] == ["op", "path"]
    assert report == [{"id": ENTRY["id"], "where": ENTRY["where"], "result": "applied"}]
    known.record(doc, report)
    # A later pass finds it done; the record still says it was applied.
    known.record(doc, known.apply_known_errors(doc, [ENTRY]))
    assert doc["x-ai-generation"]["known-errors"] == report
    assert known.not_followed(doc, [ENTRY]) == []


def test_a_list_left_empty_goes_away():
    doc = _doc(["value"])
    known.apply_known_errors(doc, [ENTRY])
    assert "required" not in doc["components"]["schemas"]["PatchItem"]
    assert known.not_followed(doc, [ENTRY]) == []


def test_an_entry_whose_place_does_not_exist_is_recorded_not_applied():
    doc = {"paths": {}, "components": {"schemas": {}}}
    report = known.apply_known_errors(doc, [ENTRY])
    assert report[0]["result"] == "place not found"
    assert doc == {"paths": {}, "components": {"schemas": {}}}
    assert known.not_followed(doc, [ENTRY]) == [ENTRY["id"]]


def test_without_entries_nothing_changes():
    doc = _doc(["op", "path", "value"])
    assert known.apply_known_errors(doc, []) == []
    assert doc == _doc(["op", "path", "value"])


@pytest.mark.parametrize("where, hit", [
    ("components.schemas.PatchItem.required", True),
    ("components.schemas.PatchItem.required[2]", True),
    ("components.schemas.'PatchItem'.required", True),
    ("components.schemas.PatchItem.properties.value", False),
    ("components.schemas.PatchItemX.required", False),
])
def test_the_place_an_entry_corrects(where, hit):
    assert (known.corrects([ENTRY], where) == ENTRY["id"]) is hit


def test_the_assembler_applies_the_entries_after_the_last_piece():
    plan = [{"kind": "schema", "name": "PatchItem", "action": "create"}]
    fragment = {"components": _doc(["op", "path", "value"])["components"]}
    out = assembler.assembler_node({"operations_plan": plan, "current_op_idx": 0,
                                    "current_fragment": fragment, "final_openapi": {},
                                    "known_errors": [ENTRY]})
    assert out["final_openapi"]["components"]["schemas"]["PatchItem"]["required"] == ["op", "path"]
    assert out["final_openapi"]["x-ai-generation"]["known-errors"][0]["result"] == "applied"


def test_the_validator_does_not_ask_a_corrected_place_back():
    verdict = ValidatorVerdict(fixes=[
        ValidatorFix(action="add", where="components.schemas.PatchItem.required",
                     instruction="Add value back, rule 92 says so"),
        ValidatorFix(action="change", where="paths./x.get.responses.200", instruction="Fix it"),
    ])
    out = validator.validator_node(
        {"final_openapi": _doc(["op", "path"]), "known_errors": [ENTRY],
         "fragment_reflection": {"problems": [{"where": "x", "problem": "y"}]}},
        llm=FakeLLM(verdict))
    assert [e["ref"] for e in out["validation_errors"]] == ["paths./x.get.responses.200"]


def test_the_finish_node_checks_the_document_follows_every_entry(caplog):
    finish_node({"final_openapi": _doc(["op", "path", "value"]), "known_errors": [ENTRY]})
    assert "does not follow known error(s)" in caplog.text


# ── The rules block carries the correction next to the rule (P41) ────────

RULE_REQUIRED = {"rule_type": "schema_property", "rule_text": "op, path and value are mandatory.",
                 "openapi_mapping": {"openapi_object": "components/schemas/PatchItem",
                                     "openapi_field": "required",
                                     "openapi_value": "[op, path, value]"}}
RULE_FROM = {"rule_type": "schema_property", "rule_text": "from is a string.",
             "openapi_mapping": {"openapi_object": "components/schemas/PatchItem",
                                 "openapi_field": "properties.from", "openapi_value": "string"}}


def test_the_rule_a_known_error_corrects_is_marked_and_no_other():
    assert known.rule_correction([ENTRY], RULE_REQUIRED).startswith(
        "KNOWN ERROR OF THE RULES BANK (patchitem-required-value)")
    assert known.rule_correction([ENTRY], RULE_FROM) is None
    assert known.rule_correction([], RULE_REQUIRED) is None


def test_the_rules_block_shows_the_correction():
    from openapi_generator.nodes.patcher import _build_rules_block
    block, _ = _build_rules_block([RULE_REQUIRED, RULE_FROM], [0, 1], {}, [ENTRY])
    assert block.count("correction : KNOWN ERROR") == 1
    assert "`value` does not belong in this list" in block


def test_the_validator_reads_the_correction():
    verdict = ValidatorVerdict(fixes=[])
    llm = FakeLLM(verdict)
    validator.validator_node({
        "final_openapi": _doc(["op", "path"]), "known_errors": [ENTRY],
        "rules_bank": {"rules": [RULE_REQUIRED]},
        "operations_plan": [{"kind": "schema", "name": "PatchItem", "source_rule_ids": [0]}],
        "fragment_reflection": {"problems": [{"where": "components.schemas.PatchItem",
                                              "problem": "x"}]}}, llm=llm)
    assert "KNOWN ERROR OF THE RULES BANK (patchitem-required-value)" in llm.prompts[0]

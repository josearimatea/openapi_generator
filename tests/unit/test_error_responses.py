"""The document carries the error response that counts as right in each case (P27)."""

import json
from pathlib import Path

import pytest

from openapi_generator.nodes import planner
from openapi_generator.utils.error_responses import (
    error_response_report,
    select_error_responses,
)
from tests.unit._fakes import FakeLLM

ROOT = Path(__file__).resolve().parents[2]
BANK_1811 = (ROOT.parent / "openapi_rulesbank/data/outputs/rules_bank/ProvMnS/Final_rules"
             / "rules_bank_28532-i20_full_20261118_201117.json")

ERR = "$ref: 'Common.yaml#/components/schemas/ErrorResponse'"


def _resp(code, value=ERR, obj="paths./items/{id}.get.responses"):
    return {"rule_type": "response", "source_name": "getItem",
            "openapi_mapping": {"openapi_object": obj, "openapi_field": code,
                                "openapi_value": value}}


def _left_out(*codes, **kw):
    rules = [_resp(c, **kw) for c in codes]
    return {rules[i]["openapi_mapping"]["openapi_field"] for i in select_error_responses(rules)}


def test_only_default_is_written():
    assert _left_out("200", "default") == set()


def test_both_ranges_without_default_are_written():
    assert _left_out("4XX", "5XX") == set()


def test_default_with_both_ranges_keeps_the_default():
    assert _left_out("default", "4XX", "5XX") == {"4XX", "5XX"}


def test_default_with_one_range_keeps_the_default():
    assert _left_out("default", "4XX") == {"4XX"}
    assert _left_out("5XX", "default") == {"5XX"}


def test_a_lone_range_is_written_as_the_bank_gave_it():
    assert _left_out("4XX") == set()
    assert _left_out("200", "5XX") == set()


def test_ranges_of_different_values_without_default_are_written():
    rules = [_resp("4XX"), _resp("5XX", value="$ref: '#/components/schemas/Other'")]
    assert select_error_responses(rules) == {}


def test_a_repeated_code_or_another_range_leaves_the_operation_as_written():
    assert _left_out("default", "4XX", "4XX", "5XX") == set()
    assert _left_out("default", "3XX", "4XX", "5XX") == set()


def test_operations_and_callbacks_are_chosen_apart():
    callback = "paths./items/{id}.put.callbacks.onChange.post.responses"
    rules = [_resp("default", obj="paths./items/{id}.put.responses"),
             _resp("4XX", obj="paths./items/{id}.put.responses"),
             _resp("4XX", obj=callback), _resp("5XX", obj=callback)]
    assert set(select_error_responses(rules)) == {1}


def test_the_code_is_read_whatever_its_case():
    assert _left_out("default", "4xx", "5xx") == {"4xx", "5xx"}


def test_the_report_says_where_and_why():
    rules = [_resp("default"), _resp("4XX"), _resp("5XX")]
    lines = error_response_report(select_error_responses(rules))
    assert lines[0].startswith("[rule 1] paths./items/{id}.get.responses.4XX: left out "
                               "(default + 4XX + 5XX)")


def test_the_planner_never_places_a_rule_left_out(monkeypatch):
    monkeypatch.setattr(planner, "_openapi_rag", lambda query: "")
    op = {"rule_type": "path_operation", "source_name": "getItem",
          "openapi_mapping": {"openapi_object": "paths./items/{id}", "openapi_field": "get"}}
    rules = [op, _resp("200", value="$ref: '#/components/schemas/Item'"),
             _resp("default"), _resp("4XX"), _resp("5XX")]
    out = planner.planner_node(
        {"rules_bank": {"rules": rules},
         "final_openapi": {"x-ai-generation": {"generator": "openapi_generator"}, "paths": {}}},
        llm=FakeLLM(None), retriever=lambda q, k=4: [],
    )
    placed = {i for op in out["operations_plan"] for i in op["source_rule_ids"]}
    assert placed == {0, 1, 2}
    assert out["extraction_plan"]["probable_gaps"] == []
    generation = out["final_openapi"]["x-ai-generation"]
    assert [line.split(":")[0] for line in generation["error-responses"]] == ["[rule 3] paths./items/{id}.get.responses.4XX",
                                                                               "[rule 4] paths./items/{id}.get.responses.5XX"]
    assert "unplaced-rules" not in generation


def test_the_bank_of_18_nov_keeps_default_on_the_methods_and_ranges_on_the_callbacks():
    if not BANK_1811.exists():
        pytest.skip("the rulesbank's run of 18/Nov is not here")
    rules = json.loads(BANK_1811.read_text(encoding="utf-8"))["rules"]
    left_out = select_error_responses(rules)
    where = sorted(item["where"].replace("paths./{className}={id}.", "") for item in left_out.values())
    assert where == [f"{m}.responses.{c}" for m in ("delete", "get", "patch", "put")
                     for c in ("4XX", "5XX")]
    assert all("callbacks" not in item["where"] for item in left_out.values())

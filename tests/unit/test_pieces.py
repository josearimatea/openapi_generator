"""One piece per call, placed by the code (P32): the plan is made by address,
each call sees only its piece, and a correction is a list of edits."""

import json
from pathlib import Path

import pytest

from openapi_generator.nodes import assembler, patcher, planner, reflector
from openapi_generator.nodes.patcher import _set_at, _source_clauses
from openapi_generator.schemas.operation import PatcherCorrectionEdits, PatcherEdit, PatcherPiece
from openapi_generator.tools import rag_tools
from openapi_generator.utils.pieces import place
from tests.unit._fakes import FakeLLM

ROOT = Path(__file__).resolve().parents[2]
BANK_1811 = ROOT / "data/inputs/rules/ProvMnS/rules_bank_28532-i20_full_20261118_201117.json"


@pytest.fixture(autouse=True)
def no_rag(monkeypatch):
    monkeypatch.setattr(planner, "_openapi_rag", lambda query: "")
    monkeypatch.setattr(rag_tools, "search_openapi_reference", lambda query, k=4: "")
    monkeypatch.setattr(reflector, "document_rag_context", lambda *a, **k: ("", ""))


def _schema_rule(name, field, value, section="5.1 Type " + "X"):
    return {"rule_type": "schema_property", "source_name": name, "section_id": section.split()[0],
            "section_title": section, "rule_text": f"{name} {field}",
            "openapi_mapping": {"openapi_object": f"components/schemas/{name}",
                                "openapi_field": field, "openapi_value": value}}


# ── The plan ──────────────────────────────────────────────────────────────

def test_a_name_with_dash_and_dot_is_grouped():
    assert planner._rule_group_key(_schema_rule("resources-nrNrm", "type", "object")) == \
        "schema:resources-nrNrm"
    assert planner._rule_group_key(_schema_rule("a.b", "type", "object")) == "schema:a.b"


def test_a_callback_is_keyed_by_its_operation_and_name():
    rule = {"rule_type": "response", "source_name": "notifyX",
            "openapi_mapping": {"openapi_object": "paths./x.put.callbacks.notifyX.post.responses",
                                "openapi_field": "204"}}
    assert planner._rule_group_key(rule) == "callback:/x:put:notifyX"
    rule["openapi_mapping"]["openapi_object"] = "paths./x.callbacks.notifyX"
    assert planner._rule_group_key(rule) == "callback:/x::notifyX"


def test_the_bank_of_18_nov_becomes_pieces_by_address():
    if not BANK_1811.exists():
        pytest.skip("the bank of 18/Nov is not here")
    bank = json.loads(BANK_1811.read_text(encoding="utf-8"))
    out = planner.planner_node({"rules_bank": bank, "final_openapi": {}},
                               llm=FakeLLM(None), retriever=lambda q, k=4: [])
    plan = out["operations_plan"]
    kinds = [p["kind"] for p in plan]
    # Types first, then the operations, the path's parameters, the callbacks.
    assert kinds == sorted(kinds, key=["schema", "security", "operation", "path", "callback"].index)
    assert sorted(p["method"] for p in plan if p["kind"] == "operation") == \
        ["delete", "get", "patch", "put"]
    assert [p["path"] for p in plan if p["kind"] == "path"] == ["/{className}={id}"]
    callbacks = [p for p in plan if p["kind"] == "callback"]
    assert {p["method"] for p in callbacks} == {"put"} and len(callbacks) == 5
    assert {"NotifyEvent", "MoiChange", "Resource"} <= {p["name"] for p in plan if p["kind"] == "schema"}
    # Every rule is on exactly one piece, apart from those the error-response choice left out.
    placed = [rid for p in plan for rid in p["source_rule_ids"]]
    assert len(placed) == len(set(placed))
    assert out["extraction_plan"]["probable_gaps"] == []
    left_out = out["final_openapi"]["x-ai-generation"]["error-responses"]
    assert len(placed) + len(left_out) == len(bank["rules"])


def test_a_callback_with_no_operation_is_a_gap():
    rule = {"rule_type": "callback", "source_name": "notifyX",
            "openapi_mapping": {"openapi_object": "paths./x.put.callbacks.notifyX",
                                "openapi_field": "post"}}
    out = planner.planner_node({"rules_bank": {"rules": [rule]}, "final_openapi": {}},
                               llm=FakeLLM(None), retriever=lambda q, k=4: [])
    assert out["operations_plan"] == []
    assert "callback notifyX" in out["extraction_plan"]["probable_gaps"][0]


# ── Where a piece goes ────────────────────────────────────────────────────

def test_the_code_places_each_piece():
    fragment, aside = place({"kind": "schema", "name": "Foo"}, {"type": "object"})
    assert fragment["components"] == {"schemas": {"Foo": {"type": "object"}}} and not aside

    fragment, aside = place({"kind": "operation", "path": "/x", "method": "put"},
                            {"responses": {}, "callbacks": {"n": {}}})
    assert fragment["paths"] == {"/x": {"put": {"responses": {}}}}
    assert aside[0]["where"] == "paths./x.put.callbacks" and aside[0]["content"] == {"n": {}}

    fragment, aside = place({"kind": "callback", "path": "/x", "method": "put", "name": "n"},
                            {"{$request.body#/a}": {"post": {}}})
    assert fragment["paths"] == {"/x": {"put": {"callbacks": {"n": {"{$request.body#/a}": {"post": {}}}}}}}

    fragment, aside = place({"kind": "path", "path": "/x"}, {"parameters": [{"name": "id"}], "get": {}})
    assert fragment["paths"] == {"/x": {"parameters": [{"name": "id"}]}}
    assert [a["where"] for a in aside] == ["paths./x.get"]


# ── What one call sees ────────────────────────────────────────────────────

# Numbered in the Loader's own sequence, as the parser does: not the bank's.
SECTIONS = [{"section_id": "7", "title": "5.1 Type Foo", "content": "Foo is a thing with a bar."},
            {"section_id": "8", "title": "5.2 Type Other", "content": "Unrelated text."}]


def test_the_source_clauses_are_those_of_the_rules_by_clause_number():
    # The bank numbers sections in its own sequence too: its id 8 is not ours.
    rules = [dict(_schema_rule("Foo", "type", "object", "5.1 Type Foo"), section_id="8")]
    text, ids = _source_clauses(rules, [0], SECTIONS)
    assert ids == ["5.1"] and "Foo is a thing" in text and "Unrelated" not in text


def test_the_bank_of_18_nov_finds_each_rules_own_clause():
    if not BANK_1811.exists():
        pytest.skip("the bank of 18/Nov is not here")
    from openapi_generator.utils.parsers import normative_only, parse_sections
    spec = ROOT / "data/inputs/3gpp/28532-i20.md"
    if not spec.exists():
        pytest.skip("TS 28.532 is not here")
    sections, _ = parse_sections(normative_only(spec.read_text(encoding="utf-8")))
    rules = json.loads(BANK_1811.read_text(encoding="utf-8"))["rules"]
    for i, rule in enumerate(rules):
        text, found = _source_clauses(rules, [i], sections)
        assert text.startswith("§ " + rule["section_title"].strip()), rule["section_title"]


def _state(rules, plan, **more):
    return {"rules_bank": {"rules": rules}, "operations_plan": plan, "current_op_idx": 0,
            "parsed_spec_sections": SECTIONS, **more}


def test_a_schema_call_sees_its_rules_and_clauses_and_returns_only_the_schema():
    rules = [_schema_rule("Foo", "properties.bar", "string", "5.1 Type Foo"),
             _schema_rule("Other", "type", "object", "5.2 Type Other")]
    plan = [{"kind": "schema", "name": "Foo", "source_rule_ids": [0], "action": "create"},
            {"kind": "schema", "name": "Other", "source_rule_ids": [1], "action": "create"}]
    llm = FakeLLM(PatcherPiece(content={"type": "object", "properties": {"bar": {"type": "string"}}}))
    out = patcher.patcher_node(_state(rules, plan), llm=llm, retriever=lambda q, k=4: ["x"])
    assert out["current_fragment"]["components"] == {
        "schemas": {"Foo": {"type": "object", "properties": {"bar": {"type": "string"}}}}}
    prompt = llm.prompts[0]
    assert llm.calls == 1
    assert "Foo is a thing" in prompt and "Unrelated text" not in prompt
    assert "Other" in prompt.split("SCHEMAS THIS DOCUMENT DEFINES")[1].splitlines()[1]
    assert "[1]" not in prompt.split("APPLICABLE RULES")[1].split("BASELINE")[0]


def test_a_piece_that_fails_its_check_is_written_once_more():
    rules = [_schema_rule("Foo", "type", "object", "5.1 Type Foo")]
    plan = [{"kind": "schema", "name": "Foo", "source_rule_ids": [0], "action": "create"}]
    # The name written around the content, and a keyword inside properties.
    llm = FakeLLM(PatcherPiece(content={"Foo": {"type": "object"}}))
    patcher.patcher_node(_state(rules, plan), llm=llm)
    assert llm.calls == 2
    assert "YOUR PREVIOUS ANSWER FOR THIS PIECE WAS WRONG" in llm.prompts[1]
    assert "components.schemas.Foo.Foo" in llm.prompts[1]


def test_an_operation_is_told_the_parameters_its_path_declares():
    rules = [{"rule_type": "path_operation", "source_name": "getX",
              "openapi_mapping": {"openapi_object": "paths./x/{id}", "openapi_field": "get"}},
             {"rule_type": "path_parameter", "source_name": "id",
              "openapi_mapping": {"openapi_object": "paths./x/{id}",
                                  "openapi_field": "parameters[in=path,name=id]"}}]
    plan = [{"kind": "operation", "path": "/x/{id}", "method": "get", "source_rule_ids": [0],
             "action": "create"},
            {"kind": "path", "path": "/x/{id}", "source_rule_ids": [1], "action": "create"}]
    llm = FakeLLM(PatcherPiece(content={"responses": {"200": {"description": "ok"}}}))
    out = patcher.patcher_node(_state(rules, plan), llm=llm, retriever=lambda q, k=4: [])
    assert "parameters[in=path,name=id] (id)" in llm.prompts[0]
    assert out["current_fragment"]["paths"] == {"/x/{id}": {"get": {"responses": {"200": {"description": "ok"}}}}}


def test_a_schema_piece_replaces_what_was_at_its_name():
    state = {"operations_plan": [{"kind": "schema", "name": "Foo"}], "current_op_idx": 0,
             "final_openapi": {"paths": {}, "components": {"schemas": {"Foo": {"type": "string"}}}},
             "current_fragment": {"components": {"schemas": {"Foo": {"type": "object"}}}}}
    out = assembler.assembler_node(state)
    assert out["final_openapi"]["components"]["schemas"]["Foo"] == {"type": "object"}


# ── The review of an operation keeps the rules of its pieces ─────────────

def test_the_review_of_an_operation_gets_the_rules_of_its_pieces():
    document = {"paths": {"/x": {"put": {"responses": {"200": {"content": {"application/json": {
        "schema": {"$ref": "#/components/schemas/Foo"}}}}}}}},
        "components": {"schemas": {"Foo": {"type": "object"}, "Bar": {"type": "object"}}}}
    op = {"kind": "operation", "path": "/x", "method": "put", "source_rule_ids": [0]}
    plan = [{"kind": "schema", "name": "Foo", "source_rule_ids": [1]},
            {"kind": "schema", "name": "Bar", "source_rule_ids": [2]}, op,
            {"kind": "path", "path": "/x", "source_rule_ids": [3]},
            {"kind": "callback", "path": "/x", "method": "put", "name": "n", "source_rule_ids": [4]}]
    assert reflector._operation_rule_ids(plan, op, document, 5) == [1, 0, 3, 4]


# ── Correction by edits ───────────────────────────────────────────────────

def test_an_edit_sets_its_place_and_creates_what_is_missing():
    doc = {"paths": {"/x": {"get": {"parameters": [{"name": "a"}], "responses": {}}}}}
    assert _set_at(doc, "paths./x.get.responses.404", {"description": "gone"})
    assert _set_at(doc, "paths./x.get.parameters[1]", {"name": "b"})        # one past the end
    assert _set_at(doc, "paths./x.get.parameters[0].name", "z")
    assert not _set_at(doc, "components.schemas.New", {"type": "string"})   # two new steps
    doc["components"] = {"schemas": {}}
    assert _set_at(doc, "components.schemas.New", {"type": "string"})
    assert not _set_at(doc, "paths./x.get.parameters[5]", {})
    # Half a key holding a dot: refused rather than guessed.
    assert not _set_at(doc, "paths./x.get.callbacks.n.{$request.body#/a}.post", {})
    # Deeper than one new step: refused. An expression the document does not
    # hold, written without braces, would otherwise leave an empty `$request` key.
    doc["paths"]["/x"]["get"]["callbacks"] = {"n": {"{$request.body#/a}": {"post": {}}}}
    assert not _set_at(doc, "paths./x.get.callbacks.n.$request.body#/b.post.requestBody", {})
    assert doc["paths"]["/x"]["get"]["callbacks"] == {"n": {"{$request.body#/a}": {"post": {}}}}
    assert _set_at(doc, "paths./x.get.callbacks.n.{$request.body#/a}.post.requestBody", {"required": True})
    assert doc["paths"]["/x"]["get"]["parameters"] == [{"name": "z"}, {"name": "b"}]
    assert doc["paths"]["/x"]["get"]["responses"] == {"404": {"description": "gone"}}
    assert doc["components"]["schemas"]["New"] == {"type": "string"}


@pytest.mark.parametrize("written", [
    "'{$request.body#/a}'",       # as the YAML shows the key (run of 25/Nov, round 1)
    '"{$request.body#/a}"',
    "$request.body#/a",           # without its braces (round 3)
])
def test_an_edit_finds_a_key_written_with_quotes_or_without_braces(written):
    """P36: the Validator writes the place as it reads it in the YAML."""
    doc = {"paths": {"/x": {"put": {"callbacks": {"n": {
        "{$request.body#/a}": {"post": {"requestBody": {"content": {}}}}}}}}}}
    base = f"paths./x.put.callbacks.n.{written}.post"
    assert _set_at(doc, f"{base}.requestBody.required", True)
    assert _set_at(doc, f"{base}.responses", {"204": {"description": "ok"}})
    callback = doc["paths"]["/x"]["put"]["callbacks"]["n"]
    assert list(callback) == ["{$request.body#/a}"]           # no `$request`, no quoted twin
    assert callback["{$request.body#/a}"]["post"]["requestBody"]["required"] is True
    assert patcher._locate(doc, f"{base}.responses.204".split(".")) is not None


def test_a_new_key_written_with_quotes_is_created_without_them():
    doc = {"paths": {"/x": {"get": {"responses": {}}}}}
    assert _set_at(doc, "paths./x.get.responses.'4XX'", {"description": "client error"})
    assert doc["paths"]["/x"]["get"]["responses"] == {"4XX": {"description": "client error"}}


def test_a_step_matching_two_keys_once_bare_is_not_guessed():
    doc = {"m": {"{a}": 1, "a": 2}}
    assert patcher._locate(doc, ["m", "'a'"]) == (doc["m"], "a")      # exact once unquoted
    assert patcher._locate(doc, ["m", "{a}"]) == (doc["m"], "{a}")    # exact
    doc = {"m": {"{a}": 1, "'a'": 2}}
    assert patcher._locate(doc, ["m", "a"]) is None                   # two keys are `a` bare


def test_the_correction_moves_a_schema_by_two_edits_and_touches_nothing_else():
    big = {"type": "object", "properties": {f"p{i}": {"type": "string"} for i in range(19)}}
    document = {"paths": {}, "components": {"schemas": {
        "Big": big, "Host": {"type": "object", "properties": {"Inner": {"type": "string"}}}}}}
    answer = PatcherCorrectionEdits(edits=[
        PatcherEdit(action="set", where="components.schemas.Inner", value={"type": "string"}),
        PatcherEdit(action="remove", where="components.schemas.Host.properties.Inner"),
        PatcherEdit(action="set", where="components.Wrong", value={"type": "object"}),
    ])
    state = {"final_openapi": document,
             "validation_errors": [{"action": "change", "ref": "components.schemas.Host", "instruction": "i"}]}
    out = patcher.patcher_node(state, llm=FakeLLM(answer))
    schemas = out["final_openapi"]["components"]["schemas"]
    assert schemas["Big"] == big
    assert schemas["Inner"] == {"type": "string"} and schemas["Host"]["properties"] == {}
    # A schema set at components.<Name> is kept out, as the shape check does.
    assert "Wrong" not in out["final_openapi"]["components"]
    assert [e["where"] for e in out["shape_errors"]] == ["components.Wrong"]

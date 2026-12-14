"""operationId: named once by the Patcher, settled by code, never renamed by a review (P41)."""

import pytest

from openapi_generator.nodes import assembler, patcher, reflector, validator
from openapi_generator.schemas.operation import (
    PatcherCorrectionEdits, PatcherEdit, ValidatorFix, ValidatorVerdict)
from openapi_generator.utils.operation_ids import (
    is_operation_id_place, operation_ids, restore_operation_ids, settle_operation_ids, upper_camel)
from tests.unit._fakes import FakeLLM


@pytest.fixture(autouse=True)
def no_rag(monkeypatch):
    monkeypatch.setattr(reflector, "document_rag_context", lambda *a, **k: ("", ""))


def _doc(**ops):
    """ops: 'path method' -> operationId (None for an operation without one)."""
    paths = {}
    for key, name in ops.items():
        path, method = key.split()
        op = {"responses": {"200": {"description": "ok"}}}
        if name is not None:
            op["operationId"] = name
        paths.setdefault(path, {})[method] = op
    return {"paths": paths}


def _id(doc, path, method):
    return doc["paths"][path][method].get("operationId")


@pytest.mark.parametrize("name, camel", [
    ("modifyMOIAttributes", "ModifyMOIAttributes"),
    ("get-nf_instance", "GetNfInstance"),
    ("UpdateIndSubsc", "UpdateIndSubsc"),
    ("", ""),
])
def test_upper_camel_raises_each_word_and_keeps_the_rest(name, camel):
    assert upper_camel(name) == camel


def test_a_name_shared_by_two_methods_gets_the_method_appended():
    doc = _doc(**{"/x put": "modifyMOIAttributes", "/x patch": "modifyMOIAttributes",
                  "/y get": "getMOIAttributes"})
    changes = settle_operation_ids(doc)
    assert _id(doc, "/x", "put") == "ModifyMOIAttributesPut"
    assert _id(doc, "/x", "patch") == "ModifyMOIAttributesPatch"
    assert _id(doc, "/y", "get") == "GetMOIAttributes"
    assert len(changes) == 3


def test_the_same_method_on_two_paths_is_told_apart_by_the_path():
    doc = _doc(**{"/a/{id} get": "read", "/b get": "read"})
    settle_operation_ids(doc)
    names = {_id(doc, "/a/{id}", "get"), _id(doc, "/b", "get")}
    assert len(names) == 2 and all(n.startswith("ReadGet") for n in names)


def test_an_operation_without_an_id_is_left_without():
    doc = _doc(**{"/x get": None, "/x put": "putIt"})
    settle_operation_ids(doc)
    assert "operationId" not in doc["paths"]["/x"]["get"]
    assert _id(doc, "/x", "put") == "PutIt"


def test_settling_twice_changes_nothing_the_second_time():
    doc = _doc(**{"/x put": "modify", "/x patch": "modify"})
    settle_operation_ids(doc)
    assert settle_operation_ids(doc) == []


def test_an_edited_or_removed_name_is_put_back():
    doc = _doc(**{"/x put": "ModifyPut", "/x patch": "ModifyPatch"})
    before = operation_ids(doc)
    doc["paths"]["/x"]["put"]["operationId"] = "SomethingElse"
    del doc["paths"]["/x"]["patch"]["operationId"]
    restored = restore_operation_ids(doc, before)
    assert _id(doc, "/x", "put") == "ModifyPut" and _id(doc, "/x", "patch") == "ModifyPatch"
    assert len(restored) == 2


@pytest.mark.parametrize("where, hit", [
    ("paths./x.put.operationId", True),
    ("'paths./x.put.operationId'", True),
    ("paths./x.put", False),
    ("components.schemas.operationIdList", False),
])
def test_the_place_of_an_operation_id(where, hit):
    assert is_operation_id_place(where) is hit


def test_the_assembler_settles_the_names_when_a_piece_comes_in():
    final = _doc(**{"/x put": "ModifyMOIAttributes"})
    fragment = _doc(**{"/x patch": "modifyMOIAttributes"})
    plan = [{"kind": "operation", "path": "/x", "method": "patch", "action": "create"}]
    out = assembler.assembler_node({"operations_plan": plan, "current_op_idx": 0,
                                    "current_fragment": fragment, "final_openapi": final})
    doc = out["final_openapi"]
    assert _id(doc, "/x", "put") == "ModifyMOIAttributesPut"
    assert _id(doc, "/x", "patch") == "ModifyMOIAttributesPatch"


def test_the_validator_does_not_ask_for_a_rename():
    verdict = ValidatorVerdict(fixes=[
        ValidatorFix(action="change", where="paths./x.put.operationId", instruction="Rename it"),
        ValidatorFix(action="change", where="paths./x.put.responses.200", instruction="Fix it"),
    ])
    out = validator.validator_node(
        {"final_openapi": _doc(**{"/x put": "ModifyPut"}),
         "fragment_reflection": {"problems": [{"where": "x", "problem": "y"}]}},
        llm=FakeLLM(verdict))
    assert [e["ref"] for e in out["validation_errors"]] == ["paths./x.put.responses.200"]


def test_a_correction_that_rewrites_an_operation_keeps_its_name():
    new_op = {"operationId": "renamedByTheModel", "responses": {"204": {"description": "done"}}}
    answer = PatcherCorrectionEdits(
        edits=[PatcherEdit(action="set", where="paths./x.put", value=new_op)],
        applied=["paths./x.put"])
    state = {"final_openapi": _doc(**{"/x put": "ModifyPut"}),
             "validation_errors": [{"action": "change", "ref": "paths./x.put", "instruction": "x"}]}
    out = patcher.patcher_node(state, llm=FakeLLM(answer))
    op = out["final_openapi"]["paths"]["/x"]["put"]
    assert op["operationId"] == "ModifyPut"
    assert op["responses"] == {"204": {"description": "done"}}

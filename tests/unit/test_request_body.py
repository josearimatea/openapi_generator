"""`requestBody.required` is completed by code when a piece is placed (P35)."""

import copy

import pytest

from openapi_generator.nodes import patcher
from openapi_generator.schemas.operation import PatcherPiece
from openapi_generator.tools import rag_tools
from openapi_generator.utils.request_body import body_declared_optional, complete_body_required
from tests.unit._fakes import FakeLLM


@pytest.fixture(autouse=True)
def no_rag(monkeypatch):
    monkeypatch.setattr(rag_tools, "search_openapi_reference", lambda query, k=4: "")


def test_a_body_without_required_gets_it_first():
    node = {"requestBody": {"content": {"application/json": {}}}}
    assert complete_body_required(node) == ["requestBody"]
    assert list(node["requestBody"]) == ["required", "content"]
    assert node["requestBody"]["required"] is True


def test_a_written_required_and_a_reference_are_left_as_they_are():
    node = {"a": {"requestBody": {"required": False, "content": {}}},
            "b": {"requestBody": {"$ref": "#/components/requestBodies/X"}}}
    assert complete_body_required(node) == []
    assert node["a"]["requestBody"]["required"] is False
    assert node["b"]["requestBody"] == {"$ref": "#/components/requestBodies/X"}


def test_a_property_called_request_body_is_a_schema_and_is_left_alone():
    node = {"schema": {"properties": {"requestBody": {"type": "object"}}}}
    assert complete_body_required(node) == []


def test_a_rule_says_the_body_is_optional_only_in_its_mapping():
    optional = {"openapi_mapping": {"openapi_object": "paths./x.post.requestBody",
                                    "openapi_field": "required", "openapi_value": "false"}}
    prose = {"rule_text": "The body carries optionally commentSystem.",
             "openapi_mapping": {"openapi_object": "paths./x.post.requestBody",
                                 "openapi_field": "content", "openapi_value": "application/json"}}
    assert body_declared_optional([optional], [0])
    assert not body_declared_optional([prose], [0])


def _callback_state(rules):
    plan = [{"kind": "callback", "path": "/x", "method": "put", "name": "notifyX",
             "source_rule_ids": list(range(len(rules))), "action": "create"}]
    return {"rules_bank": {"rules": rules}, "operations_plan": plan, "current_op_idx": 0}


BODY_RULE = {"rule_type": "request_body", "source_name": "notifyX",
             "openapi_mapping": {"openapi_object": "paths./x.put.callbacks.notifyX.post.requestBody",
                                 "openapi_field": "content", "openapi_value": "application/json"}}
CALLBACK = {"{$request.body#/a}": {"post": {
    "requestBody": {"content": {"application/json": {"schema": {"$ref": "#/components/schemas/X"}}}},
    "responses": {"204": {"description": "ok"}}}}}


def test_the_patcher_completes_the_body_of_a_callback():
    out = patcher.patcher_node(_callback_state([BODY_RULE]),
                               llm=FakeLLM(PatcherPiece(content=copy.deepcopy(CALLBACK))),
                               retriever=lambda q, k=4: [])
    body = out["current_fragment"]["paths"]["/x"]["put"]["callbacks"]["notifyX"][
        "{$request.body#/a}"]["post"]["requestBody"]
    assert body["required"] is True


def test_the_patcher_leaves_a_body_a_rule_calls_optional():
    optional = {"rule_type": "request_body", "source_name": "notifyX",
                "openapi_mapping": {"openapi_object": "paths./x.put.callbacks.notifyX.post.requestBody",
                                    "openapi_field": "required", "openapi_value": False}}
    out = patcher.patcher_node(_callback_state([BODY_RULE, optional]),
                               llm=FakeLLM(PatcherPiece(content=copy.deepcopy(CALLBACK))),
                               retriever=lambda q, k=4: [])
    body = out["current_fragment"]["paths"]["/x"]["put"]["callbacks"]["notifyX"][
        "{$request.body#/a}"]["post"]["requestBody"]
    assert "required" not in body

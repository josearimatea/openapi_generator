"""What the Reflector is given: the path's parameters, and the known errors (P41)."""

import yaml

from openapi_generator.nodes import reflector
from openapi_generator.nodes.reflector import _schemas_reached_by, _slice_for, _without_known_errors
from openapi_generator.prompts.reflector_prompts import reflector_parts_prompt
from openapi_generator.schemas.operation import ReflectorReview
from tests.unit._fakes import FakeLLM

ENTRY = {"id": "patchitem-required-value", "where": "components.schemas.PatchItem.required",
         "action": "remove_value", "value": "value", "evidence": {"decided_by": "x"}}


def _doc():
    return {
        "paths": {"/items/{id}": {
            "parameters": [{"name": "id", "in": "path", "required": True,
                            "schema": {"$ref": "#/components/schemas/Id"}}],
            "get": {"responses": {"200": {"description": "ok"}}},
        }},
        "components": {"schemas": {
            "Id": {"type": "string"},
            "PatchItem": {"type": "object", "required": ["op", "path"]},
        }},
    }


def test_the_part_of_an_operation_holds_its_path_parameters():
    part = yaml.safe_load(_slice_for(_doc(), "/items/{id}", "get"))
    assert part["paths"]["/items/{id}"]["parameters"][0]["name"] == "id"
    assert "get" in part["paths"]["/items/{id}"]


def test_a_schema_a_path_parameter_reaches_comes_along():
    assert "Id" in _schemas_reached_by(_doc(), "/items/{id}", "get")


def test_the_prompt_says_an_operation_inherits_the_path_parameters():
    text = reflector_parts_prompt.messages[0].prompt.template
    assert "PATH PARAMETERS" in text


def test_a_problem_at_a_place_a_known_error_corrects_is_dropped():
    problems = [{"where": "components.schemas.PatchItem.required", "problem": "value missing"},
                {"where": "paths./items/{id}.get", "problem": "other"}]
    kept = _without_known_errors(problems, [ENTRY], "confirmed")
    assert [p["where"] for p in kept] == ["paths./items/{id}.get"]
    assert _without_known_errors(problems, [], "confirmed") == problems


def test_the_reflector_does_not_confirm_a_known_error(monkeypatch):
    monkeypatch.setattr(reflector, "document_rag_context", lambda *a, **k: ("", ""))
    review = ReflectorReview(issues=[
        {"where": "components.schemas.PatchItem.required", "problem": "rule 34 asks for value",
         "severity": "error"},
    ], summary="s")
    out = reflector.reflector_node({"final_openapi": _doc(), "known_errors": [ENTRY]},
                                   llm=FakeLLM(review))
    assert out["fragment_reflection"]["problems"] == []

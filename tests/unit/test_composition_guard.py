"""A correction never writes a schema's own keys beside its oneOf/anyOf (P41, 14/Dec)."""

import pytest

from openapi_generator.nodes import patcher, reflector
from openapi_generator.schemas.operation import PatcherCorrectionEdits, PatcherEdit
from openapi_generator.schemas.rule_types import format_for_prompt
from tests.unit._fakes import FakeLLM


def _rule(field, value):
    return {"rule_type": "schema_property", "rule_text": f"{field}.",
            "openapi_mapping": {"openapi_object": "components/schemas/Resource",
                                "openapi_field": field, "openapi_value": value}}


BANK = {"rules": [
    _rule("oneOf", "[object, anyOf: [$ref: 'A.yaml#/components/schemas/a']]"),
    _rule("properties.id", "string"),
    _rule("required", "[id]"),
]}


def _resource(required_inside=True):
    member = {"type": "object", "properties": {"id": {"type": "string"}}}
    if required_inside:
        member["required"] = ["id"]
    schema = {"oneOf": [member, {"anyOf": [{"$ref": "A.yaml#/components/schemas/a"}]}]}
    if not required_inside:
        schema["required"] = ["id"]
    return {"paths": {}, "components": {"schemas": {"Resource": schema}}}


@pytest.fixture(autouse=True)
def no_rag(monkeypatch):
    monkeypatch.setattr(reflector, "document_rag_context", lambda *a, **k: ("", ""))


def _correct(document, edits):
    answer = PatcherCorrectionEdits(edits=edits, applied=[e.where for e in edits])
    state = {"final_openapi": document, "rules_bank": BANK,
             "validation_errors": [{"action": "change", "ref": "components.schemas.Resource",
                                    "instruction": "x"}]}
    return patcher.patcher_node(state, llm=FakeLLM(answer))["final_openapi"]


def test_an_edit_that_puts_required_beside_the_oneof_is_undone():
    out = _correct(_resource(), [PatcherEdit(action="set", where="components.schemas.Resource.required",
                                             value=["id"])])
    assert out["components"]["schemas"]["Resource"] == _resource()["components"]["schemas"]["Resource"]


def test_an_edit_that_moves_it_inside_goes_through():
    out = _correct(_resource(required_inside=False), [
        PatcherEdit(action="remove", where="components.schemas.Resource.required"),
        PatcherEdit(action="set", where="components.schemas.Resource.oneOf[0].required", value=["id"])])
    assert out["components"]["schemas"]["Resource"] == _resource()["components"]["schemas"]["Resource"]


def test_the_guide_places_own_keys_inside_the_object_member():
    guide = format_for_prompt(["schema_property"])
    assert "are the content of that object member and are written inside it" in guide

"""The shape check keeps out what sits where OpenAPI 3.0 does not allow it, and
the error travels to the review that can put it back (P10)."""

from pathlib import Path

import pytest
import yaml

from openapi_generator.nodes import assembler, patcher, reflector, validator
from openapi_generator.schemas.operation import PatcherCorrectionEdits, PatcherEdit, ReflectorReview
from openapi_generator.utils.document_shape import check_components_shape, check_paths_shape
from tests.unit._fakes import FakeLLM

ROOT = Path(__file__).resolve().parents[2]


def _misplaced_paths():
    """The shapes the 20/Sep 19:41 run published, under neutral names."""
    return {
        "components": {"schemas": {"Item": {"type": "object"}}},   # a path called components
        "/items/{id}": {
            "parameters": [{"name": "id", "in": "path", "required": True,
                            "schema": {"type": "string"}}],
            "onItemDeleted": {"post": {}},                         # a callback name as a key
            "put": {
                "components": {"schemas": {"Change": {"type": "object"}}},
                "requestBody": {
                    "content": {"application/json": {"schema": {"$ref": "#/components/schemas/Item"}}},
                    "responses": {"200": {"description": "ok"}},   # responses inside a body
                },
                "responses": {"200": {"description": "ok"}, "ok": {"description": "?"}},
                "callbacks": {"onChange": {"{$request.body#/address}": {
                    "post": {"responses": {"204": {"description": "received"}},
                             "components": {}}}}},
            },
        },
    }


def test_each_misplacement_comes_back_as_an_error_with_its_content():
    paths = _misplaced_paths()
    errors = check_paths_shape(paths)
    where = sorted(e["where"] for e in errors)
    assert where == sorted([
        "paths.components",
        "paths./items/{id}.onItemDeleted",
        "paths./items/{id}.put.components",
        "paths./items/{id}.put.requestBody.responses",
        "paths./items/{id}.put.responses.ok",
        "paths./items/{id}.put.callbacks.onChange.{$request.body#/address}.post.components",
    ])
    by_where = {e["where"]: e for e in errors}
    assert by_where["paths.components"]["content"] == {"schemas": {"Item": {"type": "object"}}}
    # What belongs stays.
    put = paths["/items/{id}"]["put"]
    assert set(put) == {"requestBody", "responses", "callbacks"}
    assert set(put["responses"]) == {"200"}
    assert paths["/items/{id}"]["parameters"][0]["name"] == "id"


def test_a_schema_directly_under_components_is_kept_out():
    components = {"schemas": {"A": {"type": "string"}}, "Change": {"type": "object"},
                  "x-note": "extensions are allowed"}
    errors = check_components_shape(components)
    assert [e["where"] for e in errors] == ["components.Change"]
    assert components == {"schemas": {"A": {"type": "string"}}, "x-note": "extensions are allowed"}


@pytest.mark.parametrize("name", [
    "data/inputs/official/ProvMnS/rel_18_TS28532_ProvMnS.yaml",
    "data/inputs/official/PerfMnS/rel_18_TS28532_PerfMnS.yaml",
])
def test_a_published_document_passes_untouched(name):
    path = ROOT / name
    if not path.exists():
        pytest.skip(f"{name} is not versioned and is absent here")
    document = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert check_paths_shape(document.get("paths") or {}) == []
    assert check_components_shape(document.get("components") or {}) == []


def test_the_assembler_merges_only_what_belongs_and_accumulates_the_errors():
    state = {
        "operations_plan": [{"path": "/items/{id}", "method": "put", "action": "create"}],
        "current_op_idx": 0,
        "final_openapi": {"paths": {}, "components": {"schemas": {}}},
        "current_fragment": {"paths": _misplaced_paths(),
                             "components": {"schemas": {"Item": {"type": "object"}},
                                            "Change": {"type": "object"}}},
        "shape_errors": [{"where": "earlier", "problem": "p", "content": 1}],
    }
    out = assembler.assembler_node(state)
    document = out["final_openapi"]
    assert "components" not in document["paths"]
    assert set(document["components"]) == {"schemas"}
    assert out["shape_errors"][0]["where"] == "earlier"
    assert len(out["shape_errors"]) == 1 + 6 + 1
    # The fragment in the state is left as it was.
    assert "components" in state["current_fragment"]["paths"]


def test_the_correction_keeps_misplaced_content_out(monkeypatch):
    monkeypatch.setattr(reflector, "document_rag_context", lambda *a, **k: ("", ""))
    answer = PatcherCorrectionEdits(edits=[
        PatcherEdit(action="set", where="paths./items.get",
                    value={"responses": {"200": {"description": "ok"}},
                           "components": {"schemas": {"Item": {}}}}),
        PatcherEdit(action="set", where="components.Item", value={"type": "object"}),
    ])
    state = {"final_openapi": {"paths": {"/items": {"get": {"responses": {}}}},
                               "components": {"schemas": {}}},
             "validation_errors": [{"action": "change", "ref": "paths./items.get", "instruction": "i"}]}
    out = patcher.patcher_node(state, llm=FakeLLM(answer))
    assert out["final_openapi"]["paths"]["/items"]["get"] == {"responses": {"200": {"description": "ok"}}}
    assert set(out["final_openapi"]["components"]) == {"schemas"}
    assert sorted(e["where"] for e in out["shape_errors"]) == [
        "components.Item", "paths./items.get.components"]


def test_the_review_sees_each_error_once_and_the_validator_gets_the_content(monkeypatch):
    monkeypatch.setattr(reflector, "document_rag_context", lambda *a, **k: ("", ""))
    error = {"where": "components.Item", "problem": "`Item` is not a field of Components",
             "content": {"type": "object", "properties": {"name": {"type": "string"}}}}
    document = {"paths": {"/items": {"get": {"responses": {"200": {
        "description": "ok",
        "content": {"application/json": {"schema": {"$ref": "#/components/schemas/Item"}}}}}}}},
        "components": {"schemas": {}}}

    llm = FakeLLM(ReflectorReview())
    out = reflector.reflector_node(
        {"final_openapi": document, "operations_plan": [], "shape_errors": [error]},
        llm=llm, retriever=lambda q, k=6: [])
    assert out["shape_errors"] == []                           # cleared: reviewed once
    assert out["fragment_reflection"]["shape_errors"] == [error]
    assert "CONTENT KEPT OUT OF THE DOCUMENT" in llm.prompts[-1]
    assert "name:" in llm.prompts[-1]                           # the content itself

    reflection = {"problems": [{"where": "components.schemas.Item",
                                "problem": "referenced but not defined"}],
                  "shape_errors": [error]}
    v_llm = FakeLLM(None)
    validator.validator_node({"final_openapi": document, "fragment_reflection": reflection},
                             llm=v_llm)
    assert "found at components.Item" in v_llm.prompts[-1]
    assert "properties:" in v_llm.prompts[-1]


def test_schemas_written_inside_another_schema_are_kept_out():
    # The run of 24/Nov: a brace closed too late put `required` inside
    # `properties`, and the next schemas inside CorrelatedNotification.
    from openapi_generator.utils.document_shape import check_components_shape
    components = {"schemas": {"CorrelatedNotification": {
        "type": "object",
        "properties": {"source": {"type": "string"}, "required": ["source"]},
        "MoiChange": {"type": "object", "properties": {"op": {"type": "string"}}},
    }}}
    errors = check_components_shape(components)
    assert {e["where"] for e in errors} == {
        "components.schemas.CorrelatedNotification.MoiChange",
        "components.schemas.CorrelatedNotification.properties.required"}
    kept = components["schemas"]["CorrelatedNotification"]
    assert kept == {"type": "object", "properties": {"source": {"type": "string"}}}
    moved = next(e for e in errors if e["where"].endswith("MoiChange"))
    assert moved["content"] == {"type": "object", "properties": {"op": {"type": "string"}}}


def test_inside_a_composition_member_the_same_holds():
    from openapi_generator.utils.document_shape import check_components_shape
    components = {"schemas": {"R": {"oneOf": [
        {"type": "object", "properties": {"id": {"type": "string"}}, "bogus": 1},
        {"anyOf": [{"$ref": "A.yaml#/x"}]}]}}}
    errors = check_components_shape(components)
    assert [e["where"] for e in errors] == ["components.schemas.R.oneOf[0].bogus"]

"""A declared removal resolves against the document's own keys, dots included (P19)."""

from openapi_generator.nodes import patcher, reflector
from openapi_generator.nodes.patcher import _locate
from openapi_generator.schemas.operation import PatcherCorrectedDocument
from tests.unit._fakes import FakeLLM

_EXPRESSION = "{$request.body#/consumerAddress}"


def _document():
    return {
        "paths": {
            "/items/{id}": {
                "put": {
                    "callbacks": {
                        "onChange": {
                            _EXPRESSION: {
                                "post": {
                                    "responses": {
                                        "204": {"description": "received"},
                                        "4XX": {"description": "error"},
                                    }
                                }
                            }
                        }
                    },
                    "responses": {"200": {"description": "ok"}},
                }
            }
        }
    }


def test_a_key_holding_dots_is_found_whole():
    doc = _document()
    path = f"paths./items/{{id}}.put.callbacks.onChange.{_EXPRESSION}.post.responses.4XX"
    parent, key = _locate(doc, path.split("."))
    assert key == "4XX" and "204" in parent


def test_an_ordinary_path_still_resolves_and_a_missing_one_does_not():
    doc = _document()
    parent, key = _locate(doc, "paths./items/{id}.put.responses.200".split("."))
    assert key == "200"
    assert _locate(doc, "paths./items/{id}.get".split(".")) is None


def test_the_longest_matching_key_wins_and_backs_off_when_the_rest_fails():
    doc = {"a.b": {"c": 1}, "a": {"b": {"d": 2}}}
    assert _locate(doc, ["a", "b", "c"]) == (doc["a.b"], "c")
    assert _locate(doc, ["a", "b", "d"]) == (doc["a"]["b"], "d")


def test_the_correction_removes_inside_a_callback(monkeypatch):
    monkeypatch.setattr(reflector, "document_rag_context", lambda *a, **k: ("", ""))
    target = f"paths./items/{{id}}.put.callbacks.onChange.{_EXPRESSION}.post.responses.4XX"
    answer = PatcherCorrectedDocument(removed=[target], applied=[target])
    state = {
        "final_openapi": _document(),
        "validation_errors": [{"action": "remove", "ref": target, "instruction": "drop"}],
    }
    out = patcher.patcher_node(state, llm=FakeLLM(answer))
    responses = (out["final_openapi"]["paths"]["/items/{id}"]["put"]["callbacks"]
                 ["onChange"][_EXPRESSION]["post"]["responses"])
    assert responses == {"204": {"description": "received"}}

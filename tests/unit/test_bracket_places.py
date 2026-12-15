"""A key in brackets names one key, dots and all (14/Dec: ten callback fixes were lost)."""

import copy
from pathlib import Path

import pytest
import yaml

from openapi_generator.nodes.patcher import _locate, _set_at, place_steps
from openapi_generator.utils.known_errors import _place

EXPR = "{$request.body#/notificationRecipientAddress}"


def _document():
    return {"paths": {"/r": {"put": {"callbacks": {"notifyMOICreation": {
        EXPR: {"post": {"responses": {"204": {"description": "No Content"}}}}}}}}}}


def test_a_bracketed_key_is_one_quoted_step():
    assert place_steps(f"a.b['{EXPR}'].post") == ["a", "b", "'{$request", "body#/notificationRecipientAddress}'", "post"]
    assert place_steps('a["x.y"].z') == ["a", '"x', 'y"', "z"]


def test_a_list_index_is_left_as_it_is():
    assert place_steps("components.schemas.Resource.oneOf[0].required") == [
        "components", "schemas", "Resource", "oneOf[0]", "required"]


def test_an_existing_place_in_brackets_is_found_and_set():
    doc = _document()
    where = f"paths./r.put.callbacks.notifyMOICreation['{EXPR}'].post.responses.204"
    assert _set_at(doc, where, {"description": "Done"})
    assert doc["paths"]["/r"]["put"]["callbacks"]["notifyMOICreation"][EXPR]["post"]["responses"]["204"] == {"description": "Done"}


def test_a_new_key_under_a_bracketed_place_is_created():
    doc = _document()
    where = f'paths./r.put.callbacks.notifyMOICreation["{EXPR}"].post.responses.4XX'
    assert _set_at(doc, where, {"description": "Client error"})
    responses = doc["paths"]["/r"]["put"]["callbacks"]["notifyMOICreation"][EXPR]["post"]["responses"]
    assert responses["4XX"] == {"description": "Client error"}
    assert set(responses) == {"204", "4XX"}


def test_a_bracketed_place_resolves_for_removal_and_known_errors():
    doc = _document()
    where = f"paths./r.put.callbacks.notifyMOICreation['{EXPR}'].post"
    assert _locate(doc, place_steps(where)) is not None
    assert _place(doc, where) is not None


def test_the_dotted_spelling_still_works():
    doc = _document()
    assert _set_at(doc, f"paths./r.put.callbacks.notifyMOICreation.{EXPR}.post.summary", "s")
    assert doc["paths"]["/r"]["put"]["callbacks"]["notifyMOICreation"][EXPR]["post"]["summary"] == "s"


RUN_14_DEC = Path("data/outputs/test_pipeline/provmns_20261214_165721.yaml")  # not versioned


@pytest.mark.skipif(not RUN_14_DEC.exists(), reason="the YAML of the 14/Dec run is not here")
def test_the_place_of_the_14_dec_run_now_resolves():
    doc = yaml.safe_load(RUN_14_DEC.read_text())
    where = ("paths./{className}={id}.put.callbacks.notifyMOICreation"
             "['{$request.body#/notificationRecipientAddress}'].post.responses.4XX")
    before = copy.deepcopy(doc)
    assert _set_at(doc, where, {"description": "x"})
    assert doc != before

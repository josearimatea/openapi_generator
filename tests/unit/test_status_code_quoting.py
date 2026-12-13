"""The writer quotes every status code and range under `responses` (PROBLEMS P36)."""

import yaml

from openapi_generator.nodes.assembler import _IndentedDumper, _quoted_status_codes


def _written(document):
    return yaml.dump(_quoted_status_codes(document), Dumper=_IndentedDumper,
                     sort_keys=False, default_flow_style=False)


DOCUMENT = {
    "paths": {"/a": {"get": {
        "responses": {"200": {"description": "ok"}, "4XX": {"description": "x"},
                      "5XX": {"description": "y"}, "default": {"description": "z"}},
        "callbacks": {"cb": {"{$request.body#/uri}": {"post": {
            "responses": {"204": {"description": "ok"}, "4XX": {"description": "x"}}}}}},
    }}},
    "components": {
        "responses": {"4XX": {"description": "a response named like a range"}},
        "schemas": {"S": {"properties": {"4XX": {"type": "string"}}}},
    },
}


def test_codes_and_ranges_are_quoted_and_default_is_not():
    text = _written(DOCUMENT)
    assert "'200':" in text and "'4XX':" in text and "'5XX':" in text and "'204':" in text
    assert "\n        default:" in text


def test_only_keys_of_responses_are_quoted():
    text = _written(DOCUMENT)
    # A response name or a property that looks like a range is no status code.
    components = text[text.index("components:"):]
    assert "4XX:" in components and "'4XX'" not in components


def test_the_file_reads_back_the_same_and_the_state_is_not_changed():
    assert yaml.safe_load(_written(DOCUMENT)) == DOCUMENT
    responses = DOCUMENT["paths"]["/a"]["get"]["responses"]
    assert all(type(key) is str for key in responses)

"""Validity here means what it means in openapi_analysis's layer 2 (P10)."""

from pathlib import Path

import pytest
import yaml

from openapi_generator.nodes.reflector import _validity_candidates
from openapi_generator.utils.openapi_validity import (
    _local_ref_problems,
    _schema_problems,
    validity_problems,
)

ROOT = Path(__file__).resolve().parents[2]


def _load(name):
    path = ROOT / name
    if not path.exists():
        pytest.skip(f"{name} is not versioned and is absent here")
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def _valid_document():
    return {
        "openapi": "3.0.1",
        "info": {"title": "t", "version": "1"},
        "paths": {"/items/{id}": {
            "parameters": [{"name": "id", "in": "path", "required": True,
                            "schema": {"type": "string"}}],
            "get": {"responses": {"200": {
                "description": "ok",
                "content": {"application/json": {"schema": {
                    "$ref": "Other.yaml#/components/schemas/Item"}}}}}},
        }},
    }


@pytest.mark.parametrize("name", [
    "data/inputs/official/ProvMnS/rel_18_TS28532_ProvMnS.yaml",
    "data/inputs/official/PerfMnS/rel_18_TS28532_PerfMnS.yaml",
])
def test_the_published_documents_are_valid(name):
    assert validity_problems(_load(name)) == []


def test_the_20_sep_run_fails_exactly_as_the_analysis_measured_it():
    # openapi_analysis, 06/Oct: 18 problems — 11 schema, 7 local_ref.
    document = _load("data/outputs/test_pipeline/provmns_20260920_194130.yaml")
    assert len(_schema_problems(document)) == 11
    assert len(_local_ref_problems(document)) == 7


def test_an_external_reference_is_not_followed_and_a_valid_document_passes():
    assert validity_problems(_valid_document()) == []


def test_each_kind_of_problem_is_reported_where_it_is():
    document = _valid_document()
    document["paths"]["components"] = {}
    del document["paths"]["/items/{id}"]["get"]["responses"]["200"]["description"]
    document["paths"]["/items/{id}"]["parameters"].append({"$ref": "#/components/parameters/Missing"})
    where = {p["where"] for p in validity_problems(document)}
    assert "paths" in where                                       # 'components' is not a path
    assert "paths./items/{id}.get.responses.200" in where         # a response needs a description
    assert "paths./items/{id}.parameters[1]" in where             # a local $ref to nothing


def test_the_review_checks_the_document_as_published():
    document = _valid_document()
    document["externalDocs"] = {}          # reserved by the Loader, dropped on writing
    document["servers"] = []
    document["components"] = {"schemas": {"A": {"$ref": "#/components/schemas/Gone"}}}
    problems = _validity_candidates(document)
    # The empty reserved blocks are not reported, and a broken schema reference is
    # left to _structural_checks, which names the schema.
    assert problems == []


def test_an_invalid_schema_is_reported_by_what_is_wrong_in_it():
    from openapi_generator.utils.openapi_validity import validity_problems
    document = {"openapi": "3.0.1", "info": {"title": "t", "version": "1"}, "paths": {},
                "components": {"schemas": {
                    "Scope": {"type": "object", "properties": {"a": {"type": "string"}}, "required": []},
                    "Pair": {"type": "object", "properties": {"a": {"type": "string"},
                                                               "required": ["a"]}}}}}
    problems = {p["where"]: p["problem"] for p in validity_problems(document)}
    assert problems["components.schemas.Scope.required"].endswith("[] should be non-empty")
    assert "is not of type 'object'" in problems["components.schemas.Pair.properties.required"]
    assert not any("'$ref' is a required property" in p for p in problems.values())

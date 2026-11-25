"""No search reads the generated specification's annex (P24)."""

import pytest

from openapi_generator.nodes import planner
from openapi_generator.rag import retriever as rag
from tests.unit._fakes import FakeLLM

EXCLUDE = [{"spec_number": "28532", "annex": True}]


@pytest.mark.parametrize("path, number", [
    ("data/inputs/3gpp/28532-i20.md", "28532"),
    ("/x/36521-3-i20_s09b.md", "36521-3"),
    ("28623-i40.md", "28623"),
])
def test_the_number_comes_from_the_file_name(path, number):
    assert rag.target_annex_exclusion(path) == [{"spec_number": number, "annex": True}]


@pytest.mark.parametrize("path", ["spec.md", "2853-i20.md", ""])
def test_a_name_with_no_3gpp_number_excludes_nothing(path):
    assert rag.target_annex_exclusion(path) == []


def test_every_call_carries_the_exclusion():
    seen = []

    def store(query, k=4, filters=None, exclude=None):
        seen.append(exclude)
        return []

    rag.excluding(store, EXCLUDE)("q", k=2)
    assert seen == [EXCLUDE]


def test_a_plugged_retriever_without_exclude_is_left_as_it_is():
    def plain(query, k=4):
        return []
    assert rag.excluding(plain, EXCLUDE) is plain
    assert rag.excluding(None, EXCLUDE) is None
    assert rag.excluding(plain, []) is plain


def test_the_planner_searches_without_the_annex(monkeypatch):
    monkeypatch.setattr(planner, "_openapi_rag", lambda query: "")
    seen = []

    def store(query, k=4, filters=None, exclude=None):
        seen.append(exclude)
        return []

    rule = {"rule_type": "path_operation", "source_name": "getItem",
            "openapi_mapping": {"openapi_object": "paths./items", "openapi_field": "get"}}
    planner.planner_node({"rules_bank": {"rules": [rule]}, "rag_exclude": EXCLUDE},
                         llm=FakeLLM(None), retriever=store)
    assert seen and all(e == EXCLUDE for e in seen)

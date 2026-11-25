"""No search reads the generated specification's annex (P24), and a run without
retrieval stops in the Loader instead of degrading."""

import pytest

from openapi_generator.nodes import loader, planner
from openapi_generator.rag import qdrant_factory, retriever as rag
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


@pytest.fixture
def spec(tmp_path):
    path = tmp_path / "28532-i20.md"
    path.write_text("# 1 Scope\n\nText.\n\n# 2 References\n\nMore text.\n", encoding="utf-8")
    return str(path)


def test_the_run_stops_when_a_collection_is_missing(monkeypatch, spec):
    monkeypatch.setattr(qdrant_factory, "collection_available", lambda name: name != "openapi_reference")
    with pytest.raises(loader.RetrievalUnavailable, match="openapi_reference"):
        loader.loader_node({"spec_doc_path": spec})


def test_a_plugged_retriever_needs_only_the_reference(monkeypatch, spec):
    from openapi_generator.config.settings import QDRANT_COLLECTION
    checked = []
    monkeypatch.setattr(qdrant_factory, "collection_available",
                        lambda name: checked.append(name) or True)
    monkeypatch.setattr(loader, "index_spec_sections", lambda sections: "spec_tmp_x")
    monkeypatch.setattr(loader, "_seed_final_openapi", lambda *a, **k: {})
    out = loader.loader_node({"spec_doc_path": spec}, retriever=lambda q, k=4: [])
    assert QDRANT_COLLECTION not in checked
    assert out["rag_exclude"] == EXCLUDE


def test_the_run_stops_when_the_spec_cannot_be_indexed(monkeypatch, spec):
    monkeypatch.setattr(qdrant_factory, "collection_available", lambda name: True)
    monkeypatch.setattr(loader, "index_spec_sections", lambda sections: "")
    with pytest.raises(loader.RetrievalUnavailable, match="indexed"):
        loader.loader_node({"spec_doc_path": spec})

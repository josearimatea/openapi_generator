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
    from openapi_generator.config.settings import GPP_CORPUS_COLLECTIONS
    checked = []
    monkeypatch.setattr(qdrant_factory, "collection_available",
                        lambda name: checked.append(name) or True)
    monkeypatch.setattr(loader, "index_spec_sections", lambda sections, text="": "spec_tmp_x")
    monkeypatch.setattr(loader, "_seed_final_openapi", lambda *a, **k: {})
    out = loader.loader_node({"spec_doc_path": spec}, retriever=lambda q, k=4: [])
    assert not set(GPP_CORPUS_COLLECTIONS) & set(checked)
    assert out["rag_exclude"] == EXCLUDE


def test_the_run_stops_when_the_spec_cannot_be_indexed(monkeypatch, spec):
    monkeypatch.setattr(qdrant_factory, "collection_available", lambda name: True)
    monkeypatch.setattr(loader, "index_spec_sections", lambda sections, text="": "")
    with pytest.raises(loader.RetrievalUnavailable, match="indexed"):
        loader.loader_node({"spec_doc_path": spec})


def test_the_run_stops_when_no_corpus_collection_exists(monkeypatch, spec):
    monkeypatch.setattr(qdrant_factory, "collection_available", lambda name: name == "openapi_reference")
    with pytest.raises(loader.RetrievalUnavailable, match="3gpp_rel18_all or 3gpp_rel18_28"):
        loader.loader_node({"spec_doc_path": spec})


# ── Two sources, as openapi_rulesbank (P31) ───────────────────────────────

def _spy(monkeypatch, own=("own text",), others=("other text",)):
    from openapi_generator.rag import spec_index
    calls = {"own": [], "corpus": []}
    monkeypatch.setattr(spec_index, "spec_passages",
                        lambda q, c, k=8: calls["own"].append((c, k)) or list(own))
    monkeypatch.setattr(rag, "get_relevant_chunks",
                        lambda q, k=5, filters=None, exclude=None:
                        calls["corpus"].append((k, exclude)) or list(others))
    return calls


def test_this_specification_comes_from_its_own_collection_and_leaves_the_corpus(monkeypatch):
    calls = _spy(monkeypatch)
    chunks = rag.two_source("spec_tmp_x", "28532")("createMOI", k=4)
    assert calls["own"] == [("spec_tmp_x", 4)]
    # The whole spec, any version, and no annex of any spec.
    assert calls["corpus"] == [(2, [{"spec_number": "28532"}, {"annex": True}])]
    assert chunks[0].startswith("[TS 28.532 — the specification being generated]\nown text")
    assert chunks[1].startswith("[another 3GPP specification")


def test_without_its_own_collection_the_corpus_is_read_without_annexes(monkeypatch):
    calls = _spy(monkeypatch)
    rag.two_source("", "28532")("q", k=4)
    assert calls["own"] == [] and calls["corpus"] == [(4, [{"annex": True}])]


def test_a_node_uses_the_two_sources_unless_a_retriever_is_plugged(monkeypatch):
    calls = _spy(monkeypatch)
    state = {"spec_collection": "spec_tmp_x", "rag_exclude": EXCLUDE}
    rag.node_retriever(state)("q", k=2)
    assert calls["own"] == [("spec_tmp_x", 2)]
    assert calls["corpus"] == [(1, [{"spec_number": "28532"}, {"annex": True}])]
    seen = []
    rag.node_retriever(state, lambda q, k=4, filters=None, exclude=None: seen.append(exclude) or [])("q")
    assert seen == [EXCLUDE]


def test_the_specification_is_indexed_like_the_corpus(monkeypatch):
    """One chunk per clause, hybrid, no annex (13/Dec, P31)."""
    from openapi_generator.rag import spec_index
    import qdrant_3gpp_rag
    seen = {}

    def index_segments(segments, **kwargs):
        seen.update(kwargs, segments=segments)
        return len(segments)

    monkeypatch.setattr(qdrant_3gpp_rag, "index_segments", index_segments)
    monkeypatch.setattr(spec_index, "get_factory", lambda: None)
    monkeypatch.setattr(spec_index, "_LIVE", set())
    text = ("# 5 Types\n\n## 5.1 Type Foo\n\nFoo is a thing.\n\n"
            "# Annex A (normative): OpenAPI\n\nopenapi: 3.0.1\n")
    name = spec_index.index_spec_sections([], text)
    assert name.startswith("spec_tmp_") and spec_index._LIVE == {name}
    assert seen["hybrid"] is True and seen["chunk_size"] is None
    assert any("Foo is a thing" in s["text"] for s in seen["segments"])
    assert not any("openapi: 3.0.1" in s["text"] for s in seen["segments"])

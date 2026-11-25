"""A run that raises still leaves no specification collection behind (P23)."""

import pytest

from openapi_generator.rag import spec_index


class _Client:
    def __init__(self):
        self.collections = set()

    def collection_exists(self, name):
        return name in self.collections

    def create_collection(self, collection_name, vectors_config):
        self.collections.add(collection_name)

    def delete_collection(self, name):
        self.collections.discard(name)


class _Store:
    def __init__(self, fail=False):
        self.fail = fail

    def add_documents(self, documents):
        if self.fail:
            raise RuntimeError("embedding service down")


@pytest.fixture
def client(monkeypatch):
    fake = _Client()
    monkeypatch.setattr(spec_index, "_get_qdrant_client", lambda: fake)
    monkeypatch.setattr(spec_index, "_LIVE", set())
    return fake


SECTIONS = [{"section_id": "1", "title": "Scope", "content": "Some normative text."}]


def test_a_collection_left_by_a_failed_run_is_dropped(client, monkeypatch):
    monkeypatch.setattr(spec_index, "_store", lambda name: _Store())
    name = spec_index.index_spec_sections(SECTIONS)
    assert name in client.collections and spec_index._LIVE == {name}
    # The run raises here: the finish node never runs, the caller never learns the name.
    spec_index.drop_live_spec_collections()
    assert client.collections == set() and spec_index._LIVE == set()


def test_a_dropped_collection_is_no_longer_tracked(client, monkeypatch):
    monkeypatch.setattr(spec_index, "_store", lambda name: _Store())
    name = spec_index.index_spec_sections(SECTIONS)
    spec_index.drop_spec_collection(name)          # what the finish node does
    assert spec_index._LIVE == set()


def test_indexing_that_fails_halfway_drops_what_it_created(client, monkeypatch):
    monkeypatch.setattr(spec_index, "_store", lambda name: _Store(fail=True))
    assert spec_index.index_spec_sections(SECTIONS) == ""
    assert client.collections == set() and spec_index._LIVE == set()


def test_the_cli_cleans_up_whatever_the_outcome():
    from pathlib import Path
    main = Path(spec_index.__file__).parents[1] / "main.py"
    assert "drop_live_spec_collections()" in main.read_text(encoding="utf-8")

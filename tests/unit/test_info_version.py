"""--info-version: the cover's version by default, the user's when given (PROBLEMS P46)."""

import copy
import sys

from openapi_generator import main as cli
from openapi_generator.nodes import loader

_COVER = {"info": {"title": "PerfMnS", "version": "18.2.0"}}


def _seed(monkeypatch, info_version="", legacy=None):
    monkeypatch.setattr(loader, "_document_blocks", lambda *a, **k: copy.deepcopy(_COVER))
    return loader._seed_final_openapi(legacy, {}, "cover text", "PerfMnS", "", None,
                                      info_version)


def test_without_the_flag_the_cover_version_stays(monkeypatch):
    assert _seed(monkeypatch)["info"]["version"] == "18.2.0"


def test_the_chosen_version_replaces_the_cover_one(monkeypatch):
    seeded = _seed(monkeypatch, "18.1.0")
    assert seeded["info"]["version"] == "18.1.0"
    assert seeded["info"]["title"] == "PerfMnS"


def test_blank_is_no_choice(monkeypatch):
    assert _seed(monkeypatch, "   ")["info"]["version"] == "18.2.0"


def test_the_chosen_version_applies_to_a_legacy_document(monkeypatch):
    legacy = {"openapi": "3.0.1", "info": {"title": "Old", "version": "17.0.0"}, "paths": {}}
    seeded = _seed(monkeypatch, "18.1.0", legacy)
    assert seeded["info"] == {"title": "Old", "version": "18.1.0"}
    assert legacy["info"]["version"] == "17.0.0"


def test_a_legacy_document_keeps_its_version_without_the_flag(monkeypatch):
    legacy = {"openapi": "3.0.1", "info": {"title": "Old", "version": "17.0.0"}, "paths": {}}
    assert _seed(monkeypatch, "", legacy)["info"]["version"] == "17.0.0"


def test_the_flag_is_read_from_the_command_line(monkeypatch):
    base = ["prog", "--spec-doc", "s.md", "--rules-bank", "b.json", "--output", "o.yaml"]
    monkeypatch.setattr(sys, "argv", base + ["--info-version", "18.1.0"])
    assert cli._parse_args().info_version == "18.1.0"
    monkeypatch.setattr(sys, "argv", base)
    assert cli._parse_args().info_version is None


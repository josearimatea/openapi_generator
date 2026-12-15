"""The MnS to generate is required: from --target or the rules bank (15/Dec)."""

import json
import sys

import pytest

from openapi_generator import main as cli


class _Built(Exception):
    """Raised by the stand-in graph: the run got past the target check."""


def _run(monkeypatch, tmp_path, bank, *extra):
    spec = tmp_path / "spec.md"
    spec.write_text("# spec\n", encoding="utf-8")
    rules = tmp_path / "bank.json"
    rules.write_text(json.dumps(bank), encoding="utf-8")

    def built():
        raise _Built

    monkeypatch.setattr(cli, "build_openapi_gen_graph", built)
    monkeypatch.setattr(sys, "argv", ["prog", "--spec-doc", str(spec), "--rules-bank", str(rules),
                                      "--output", str(tmp_path / "out.yaml"), *extra])
    cli.main()


def test_without_a_target_the_run_stops_before_the_graph(monkeypatch, tmp_path):
    with pytest.raises(SystemExit) as stopped:
        _run(monkeypatch, tmp_path, {"rules": []})
    assert stopped.value.code == 2


def test_a_blank_target_is_no_target(monkeypatch, tmp_path):
    with pytest.raises(SystemExit):
        _run(monkeypatch, tmp_path, {"rules": []}, "--target", "  ")


def test_the_target_given_lets_the_run_go_on(monkeypatch, tmp_path):
    with pytest.raises(_Built):
        _run(monkeypatch, tmp_path, {"rules": []}, "--target", "ProvMnS")


def test_the_target_the_bank_records_is_enough(monkeypatch, tmp_path):
    with pytest.raises(_Built):
        _run(monkeypatch, tmp_path, {"metadata": {"target": "ProvMnS"}, "rules": []})

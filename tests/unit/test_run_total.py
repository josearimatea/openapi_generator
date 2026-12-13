"""The document records what the whole run spent, review after the last write included (P43)."""

import logging

import yaml

from openapi_generator.config.llm_config import usage_tracker
from openapi_generator.graph import openapi_gen_graph
from openapi_generator.nodes.assembler import _write_final_yaml
from openapi_generator.rag import spec_index

DOCUMENT = {
    "openapi": "3.0.1",
    "info": {"title": "t", "version": "1"},
    "x-ai-generation": {"generator": "openapi_generator"},
    "paths": {"/a": {"get": {"responses": {"200": {"description": "ok"}}}}},
}


def _usage(path):
    return yaml.safe_load(open(path))["x-ai-generation"]["usage"]


def test_the_total_includes_the_calls_after_the_last_write(tmp_path, monkeypatch, caplog):
    monkeypatch.setattr(spec_index, "drop_spec_collection", lambda name: None)
    for name, value in (("calls", 0), ("prompt_tokens", 0), ("completion_tokens", 0),
                        ("reasoning_tokens", 0), ("cached_tokens", 0), ("cost", 0.0)):
        monkeypatch.setattr(usage_tracker, name, value)

    # The Assembler writes after one call...
    usage_tracker.calls, usage_tracker.prompt_tokens, usage_tracker.cost = 1, 100, 0.01
    path = _write_final_yaml(DOCUMENT, str(tmp_path / "out.yaml"))
    assert _usage(path)["llm_calls"] == 1

    # ...then the final review calls the model twice more, and nothing writes.
    usage_tracker.calls, usage_tracker.prompt_tokens, usage_tracker.cost = 3, 300, 0.03

    with caplog.at_level(logging.INFO):
        openapi_gen_graph.finish_node(
            {"final_output_path": path, "final_openapi": DOCUMENT, "spec_collection": ""})

    usage = _usage(path)
    assert usage["llm_calls"] == 3
    assert usage["prompt_tokens"] == 300
    assert usage["cost_usd"] == 0.03
    assert any("run total: " in r.message and "3 call(s)" in r.message for r in caplog.records)
    # The document itself is unchanged by the rewrite.
    written = yaml.safe_load(open(path))
    written["x-ai-generation"].pop("usage")
    assert written == DOCUMENT


def test_nothing_is_written_when_the_run_wrote_no_document(tmp_path, monkeypatch):
    monkeypatch.setattr(spec_index, "drop_spec_collection", lambda name: None)
    openapi_gen_graph.finish_node({"final_openapi": DOCUMENT, "spec_collection": ""})
    assert list(tmp_path.iterdir()) == []

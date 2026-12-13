"""A server variable the specification gives no value for: the empty default
stays, and its description says why (P38)."""

from openapi_generator.nodes import patcher
from openapi_generator.rag import cited_specs
from openapi_generator.schemas.operation import PatcherServerDecision, PatcherServerVariable
from openapi_generator.utils.servers import EMPTY_DEFAULT_NOTE, explain_empty_defaults
from tests.unit._fakes import FakeLLM


def test_an_empty_default_is_explained_and_a_value_is_left_alone():
    variables = {"MnSRoot": {"description": "See clause 4.4.2 of TS 32.158 [15]", "default": ""},
                 "MnSVersion": {"default": ""},
                 "Given": {"description": "Stated.", "default": "v1"}}
    assert explain_empty_defaults(variables) == ["MnSRoot", "MnSVersion"]
    assert variables["MnSRoot"] == {
        "description": f"See clause 4.4.2 of TS 32.158 [15]. {EMPTY_DEFAULT_NOTE}", "default": ""}
    assert variables["MnSVersion"] == {"description": EMPTY_DEFAULT_NOTE, "default": ""}
    assert variables["Given"] == {"description": "Stated.", "default": "v1"}
    assert explain_empty_defaults(variables) == []          # said once


def test_the_servers_pass_writes_the_note(monkeypatch):
    monkeypatch.setattr(cited_specs, "search_cited_spec", lambda *a, **k: [])
    decision = PatcherServerDecision(
        url="{MnSRoot}/ProvMnS/{MnSVersion}",
        variables=[PatcherServerVariable(name="MnSRoot", description="See clause 4.4.2"),
                   PatcherServerVariable(name="MnSVersion", default="v1600")])
    servers = patcher._decide_servers(FakeLLM(decision), None, "", ["/x"])
    variables = servers[0]["variables"]
    assert variables["MnSRoot"]["default"] == "" and EMPTY_DEFAULT_NOTE in variables["MnSRoot"]["description"]
    assert variables["MnSVersion"] == {"default": "v1600"}

"""The specifications a clause cites (P31), the precedence line every LLM node
reads (P31, 13/Dec), and the `$` of a callback key (P15)."""

import pytest

from openapi_generator.nodes import patcher
from openapi_generator.prompts import (
    patcher_prompts,
    planner_prompts,
    reflector_prompts,
    validator_prompts,
)
from openapi_generator.prompts.precedence import PRECEDENCE
from openapi_generator.rag import cited_specs as cited
from openapi_generator.schemas.operation import PatcherPiece
from openapi_generator.tools import rag_tools
from tests.unit._fakes import FakeLLM


@pytest.fixture(autouse=True)
def no_rag(monkeypatch):
    monkeypatch.setattr(rag_tools, "search_openapi_reference", lambda query, k=4: "")


# ── Finding the citations ─────────────────────────────────────────────────

@pytest.mark.parametrize("text, number", [
    ("TS 32.158 [15]", "32158"),
    ("see TS 38.101-1", "38101-1"),
    ("no citation", ""),
])
def test_a_citation_becomes_the_corpus_number(text, number):
    assert cited.spec_number_of(text) == number


def test_the_citations_of_a_grid_table_are_found_and_the_target_left_out():
    # As the Markdown of TS 28.532 writes it: borders, quote marks, escapes, a
    # citation broken across two lines of the table.
    text = ("| MnSRoot | > See clause 4.4.2 of TS     |\n"
            "|         | > 32.158 \\[15\\].            |\n"
            "| other   | > as in TS 28.532 and TS 28.623 \\[11\\] |\n"
            "| again   | > TS 32.158 \\[15\\] |\n")
    found = cited.cited_specs(text, target_number="28532")
    assert [number for number, _ in found] == ["32158", "28623"]
    query = dict(found)["32158"]
    assert "See clause 4.4.2 of TS 32.158 [15]" in query
    assert "|" not in query and ">" not in query and "\\" not in query


def test_at_most_a_few_specifications_are_read_per_piece():
    text = " ".join(f"TS 28.{n}" for n in range(100, 110))
    assert len(cited.cited_specs(text)) == cited.CITED_SPECS_PER_PIECE


def test_each_cited_specification_is_searched_alone_in_its_normative_text(monkeypatch):
    seen = []

    class Result:
        docs = []

    def retrieve(query, factory, collection_name, k, filters):
        seen.append((collection_name, filters))
        return Result()

    import qdrant_3gpp_rag
    from openapi_generator.rag import qdrant_factory
    monkeypatch.setattr(qdrant_3gpp_rag, "retrieve", retrieve)
    monkeypatch.setattr(qdrant_factory, "get_factory", lambda: None)
    monkeypatch.setattr(qdrant_factory, "collection_available", lambda name: name == "3gpp_rel18_all")
    cited.search_cited_spec("URI of the MnS", "32158")
    assert seen == [("3gpp_rel18_all", {"spec_number": "32158", "annex": False})]


def test_the_corpus_is_the_first_collection_that_exists(monkeypatch):
    from openapi_generator.rag import qdrant_factory
    monkeypatch.setattr(qdrant_factory, "collection_available", lambda name: name == "3gpp_rel18_28")
    assert cited.corpus_collection() == "3gpp_rel18_28"
    monkeypatch.setattr(qdrant_factory, "collection_available", lambda name: False)
    assert cited.corpus_collection() == ""


def test_the_passages_come_under_the_name_of_their_specification(monkeypatch):
    monkeypatch.setattr(cited, "search_cited_spec",
                        lambda query, number, k=3: [f"text of {number}"])
    block, read = cited.cited_context("See TS 32.158 and TS 28.532.", "28532")
    assert read == ["32158"]
    assert block.startswith("§ From TS 32.158, cited by the source clauses:\ntext of 32158")


# ── In the Patcher ────────────────────────────────────────────────────────

SECTIONS = [{"section_id": "7", "title": "5.1 Type Foo",
             "content": "Foo carries a path; see clause 6.3.3 of TS 32.158 [15]."}]
RULE = {"rule_type": "schema_property", "source_name": "Foo", "section_title": "5.1 Type Foo",
        "rule_text": "Foo has path.",
        "openapi_mapping": {"openapi_object": "components/schemas/Foo",
                            "openapi_field": "properties.path", "openapi_value": "string"}}


def _state(**more):
    plan = [{"kind": "schema", "name": "Foo", "source_rule_ids": [0], "action": "create"}]
    return {"rules_bank": {"rules": [RULE]}, "operations_plan": plan, "current_op_idx": 0,
            "parsed_spec_sections": SECTIONS,
            "rag_exclude": [{"spec_number": "28532", "annex": True}], **more}


def test_a_piece_reads_the_specification_its_clause_cites(monkeypatch):
    asked = []
    monkeypatch.setattr(cited, "search_cited_spec",
                        lambda query, number, k=3: asked.append(number) or ["the value is absent"])
    llm = FakeLLM(PatcherPiece(content={"type": "object"}))
    patcher.patcher_node(_state(), llm=llm, retriever=lambda q, k=4: [])
    assert asked == ["32158"]
    block = llm.prompts[0].split("CITED SPECIFICATIONS")[1].split("SCHEMAS THIS DOCUMENT")[0]
    assert "From TS 32.158" in block and "the value is absent" in block


def test_without_a_citation_nothing_changes(monkeypatch):
    monkeypatch.setattr(cited, "search_cited_spec",
                        lambda *a, **k: pytest.fail("no citation, no search"))
    sections = [dict(SECTIONS[0], content="Foo carries a path.")]
    llm = FakeLLM(PatcherPiece(content={"type": "object"}))
    patcher.patcher_node(_state(parsed_spec_sections=sections), llm=llm, retriever=lambda q, k=4: [])
    assert "(no other specification cited)" in llm.prompts[0]


# ── The precedence, in every node with an LLM ─────────────────────────────

@pytest.mark.parametrize("prompt", [
    planner_prompts.pass1_prompt, planner_prompts.pass2_prompt,
    patcher_prompts.patcher_prompt, patcher_prompts.patcher_correction_prompt,
    patcher_prompts.patcher_servers_prompt,
    reflector_prompts.reflector_parts_prompt, reflector_prompts.reflector_document_prompt,
    validator_prompts.validator_prompt,
])
def test_every_node_reads_the_precedence(prompt):
    system = prompt.messages[0].prompt.template
    assert PRECEDENCE in system
    assert system.index("the rules of the rules bank") < system.index("the legacy YAML")


# ── P15: the `$` of a callback key comes from a rule of the guide ─────────

def test_a_callback_piece_is_told_to_write_the_expression_with_its_dollar():
    rule = {"rule_type": "callback", "source_name": "notifyX",
            "openapi_mapping": {"openapi_object": "paths./x.put.callbacks.notifyX",
                                "openapi_field": "post",
                                "openapi_value": "{request.body#/notificationRecipientAddress}"}}
    plan = [{"kind": "callback", "path": "/x", "method": "put", "name": "notifyX",
             "source_rule_ids": [0], "action": "create"}]
    llm = FakeLLM(PatcherPiece(content={"{$request.body#/notificationRecipientAddress}": {
        "post": {"responses": {"204": {"description": "ok"}}}}}))
    patcher.patcher_node({"rules_bank": {"rules": [rule]}, "operations_plan": plan,
                          "current_op_idx": 0}, llm=llm, retriever=lambda q, k=4: [])
    prompt = llm.prompts[0]
    assert "Add the `$` when the rule omits it" in prompt                 # the guide
    assert "the `$` added, nothing else of the expression changed" in prompt  # the task

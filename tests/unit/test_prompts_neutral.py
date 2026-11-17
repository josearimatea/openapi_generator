"""No text the model reads names the specification under test or its target YAML (P26).

An example that carries a value of the official YAML hands the answer to the
model on a run of that specification and biases a run of any other. The
rulesbank removed such examples from its rule definitions on 13/Nov; this keeps
them out of everything the generator sends: the prompt templates, the rule-type
guide, and the JSON schemas of the structured outputs.
"""

import json

import pytest
from langchain_core.prompts import ChatPromptTemplate

from openapi_generator.prompts import (
    loader_prompts,
    patcher_prompts,
    planner_prompts,
    reflector_prompts,
    validator_prompts,
)
from openapi_generator.schemas import operation
from openapi_generator.schemas.rule_types import format_for_prompt

# Names and values of the TS 28.532 run and its official YAMLs. Listed here, in a
# test, precisely so that they appear nowhere the model can read them.
_FORBIDDEN = [
    "28.532", "28532", "32.158", "ProvMnS", "PerfMnS", "FaultMnS", "className",
    "notifyMOI", "NotifyMoi", "ComDefs", "notificationRecipientAddress",
    "notificationTarget", "NotifyThresholdCrossing", "notificationSink",
]

# The models passed to with_structured_output: their field descriptions are sent.
_STRUCTURED_OUTPUTS = [
    operation.OperationFragment, operation.PatcherCorrectedDocument,
    operation.PatcherServerDecision, operation.ValidatorVerdict,
    operation.ReflectorReview, operation.PlannerPass1Verdict,
    operation.PlannerPass2Op, operation.PlannerSchemaAttachment,
    operation.LoaderDocumentMetadata,
]


def _model_facing_texts():
    for module in (loader_prompts, patcher_prompts, planner_prompts,
                   reflector_prompts, validator_prompts):
        for name, value in vars(module).items():
            if isinstance(value, ChatPromptTemplate):
                for message in value.messages:
                    yield f"{module.__name__}.{name}", message.prompt.template
    yield "rule_types.format_for_prompt", format_for_prompt()
    for model in _STRUCTURED_OUTPUTS:
        yield f"schema {model.__name__}", json.dumps(model.model_json_schema())


@pytest.mark.parametrize("where, text", list(_model_facing_texts()))
def test_no_specification_name_reaches_the_model(where, text):
    found = [name for name in _FORBIDDEN if name.lower() in text.lower()]
    assert not found, f"{where} names {found}"

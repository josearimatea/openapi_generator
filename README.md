# openapi_generator

LangGraph pipeline that writes the OpenAPI document of one 3GPP management
service (MnS) from its specification and the rules bank built for it by the
sibling repo `openapi_rulesbank`. The result is measured against the official
document by the sibling repo `openapi_analysis`.

The document is built one piece at a time (a schema, a security scheme, an
operation, the parameters of a path, a callback), each written by one LLM call
and placed by code at its address. The assembled document is then reviewed and
corrected by edits, for at most three rounds. NODES.md describes each node.

## Layout

```
openapi_generator/
├── known_errors/          # known errors of the rules bank, one file per spec (versioned)
├── docs/                  # PROBLEMS.md, PLANO.md, RASTREIO.md (in Portuguese)
├── NODES.md               # what each node does
├── src/openapi_generator/
│   ├── main.py            # CLI: openapi-generator
│   ├── graph/             # state, routing, build function
│   ├── nodes/             # loader, planner, patcher, assembler, reflector, validator
│   ├── prompts/           # one module per node, plus the precedence text
│   ├── schemas/           # Pydantic models; rule_types.py holds the guide per rule type
│   ├── rag/               # Qdrant: this spec's own collection, the corpus, cited specs
│   ├── utils/             # deterministic checks and helpers (pieces, operationIds, ...)
│   ├── config/            # settings from .env, LLM client, logging
│   └── eval/              # quick comparison against a reference document
└── tests/
    ├── unit/              # no LLM, no Qdrant
    └── investigation/     # probes and benches that call the LLM (cost money)
```

`data/` holds inputs and outputs and is not versioned.

## Requirements

- Python and dependencies through `uv` (`uv sync`).
- Qdrant running, with the 3GPP corpus (`3gpp_rel18_all` or `3gpp_rel18_28`)
  and the OpenAPI 3.0 reference (`openapi_reference`). A run stops before any
  LLM call when one of them is missing.
- A `.env` with the provider and the model (see `.env.example`). The model the
  measurements use is `openai/gpt-5.6-luna` through OpenRouter.

## Run

```bash
uv run openapi-generator \
    --spec-doc data/inputs/3gpp/28532-i20.md \
    --rules-bank data/inputs/rules/ProvMnS/rules_bank_28532-i20_full_20261118_201117.json \
    --target ProvMnS \
    --output data/outputs/test_pipeline/provmns.yaml
```

| Argument | |
|---|---|
| `--spec-doc` | the specification, as Markdown |
| `--rules-bank` | the rules bank JSON from `openapi_rulesbank` |
| `--target` | the MnS to generate, as the specification names it. Required, unless the rules bank records it |
| `--output` | where the YAML is written; it is rewritten after each piece and each correction |
| `--info-version` | optional; the `info.version` to write. Without it, the version on the specification's cover |
| `--legacy-openapi` | optional; a document to start from |

`LOG_LEVEL=DEBUG` keeps what each review pass found and what each fix asked
for; it is what the investigations in docs/PROBLEMS.md read.

The YAML carries an `x-ai-generation` block: model, rules bank, the error
responses left out by choice, the known errors applied, and the calls and cost
of the whole run. The review does not read that block.

## Known errors

`known_errors/ts_<spec>.yaml` lists errors of the rules bank that the project
has already judged, with their evidence. Each entry names the MnS it belongs to
(`mns`); an entry without it is not used. They are applied by code after the
pieces are placed and after every correction (docs/PROBLEMS.md, P40 and P45).

## Use as a library

```python
from openapi_generator import build_openapi_gen_graph

graph = build_openapi_gen_graph()   # checkpointer=, llm=, retriever= are optional
state = graph.invoke({
    "spec_doc_path": "data/inputs/3gpp/28532-i20.md",
    "rules_bank": rules_bank,        # the parsed JSON
    "target_mns": "ProvMnS",
    "legacy_openapi": None,
    "openapi_target_path": "data/outputs/test_pipeline/provmns.yaml",
})
```

The CLI requires the target; a host calling the graph should pass it too.

## Check

```bash
uv run pytest                                   # unit tests, no LLM
uv run python -m openapi_generator.eval generated.yaml official.yaml
```

The `eval` comparison is a quick check made here. The measurement that counts
is `openapi_analysis`.

## Status

Every node is implemented. The ProvMnS of TS 28.532 i20, generated on
14/Dec/2026, was measured by `openapi_analysis`: 205 of 205 fields of the
official reproduced correctly, 0 wrong. That is one generation of one MnS. What
is still open is in docs/PROBLEMS.md, "Em aberto".

# OpenAPI Generator — os nós

Descreve o que cada nó do grafo faz hoje, em `src/openapi_generator/`. O porquê de cada
decisão está em `docs/PROBLEMS.md` e `docs/RASTREIO.md`; os itens citados (P32, P41...) são de
lá. Atualizado em 15/dez/2026; substitui o briefing do commit inicial, que descrevia nós ainda
por implementar.

---

## Visão geral

**Entrada:** a spec 3GPP em Markdown, o banco de regras do `openapi_rulesbank`, a MnS a gerar
(`--target`, obrigatória) e, opcionalmente, um OpenAPI legado.
**Saída:** o YAML OpenAPI da MnS, com um bloco `x-ai-generation` que registra como foi feito.

O grafo (`graph/openapi_gen_graph.py`) tem dois laços:

```
[loader] → [planner] → [patcher] → [assembler] ── próxima peça ─┐
                          ↑              │                       │
                          └──────────────┴───────────────────────┘
                                         │ todas as peças postas
                                         ▼
                        ┌──── [reflector] → [validator] → [finish] → END
                        │          ▲              │
                        └ correção ┘              │ há correções
                          por edição ◄────────────┘
```

1. **Construção, uma peça por vez (P32).** Uma peça é um schema, um esquema de segurança, uma
   operação, os parâmetros que um path compartilha, ou um callback. Cada peça é escrita por
   uma chamada do Patcher, só com as regras dela, e o código a põe no endereço
   (`utils/pieces.py`). O Assembler junta e grava o YAML depois de cada peça.
2. **Revisão do documento inteiro.** O Reflector acha os problemas, o Validator os transforma
   em correções, e o Patcher as aplica como edições. São no máximo 3 rodadas
   (`graph/conditions.py`, `MAX_DOCUMENT_ITERATIONS`).

**Estado:** `OpenAPIGenState` em `graph/state.py`. O docstring de lá diz qual nó escreve cada
campo, e quais campos sobraram do primeiro desenho e ninguém lê.

**Injeção:** `build_openapi_gen_graph(checkpointer=None, llm=None, retriever=None)`. Sem `llm`,
os nós usam `config/llm_config.get_llm()`, que lê o provedor e o modelo do `.env`.

---

## Loader — sem LLM, exceto uma chamada para a capa

- Divide a spec em seções, uma por título `##`.
- Indexa a spec numa coleção própria do Qdrant, que dura a geração (`rag/spec_index.py`).
- Marca o que toda busca no corpus deixa de fora: os anexos desta spec, que têm os YAMLs
  oficiais (`rag_exclude`, P24).
- Carrega os erros conhecidos da spec e da MnS alvo (`utils/known_errors.py`, P40 e P45).
- Monta o documento inicial: a cópia do legado, ou um esqueleto com `info` e `externalDocs`
  lidos da capa por LLM. O `info.version` é o da capa, a não ser que `--info-version` dê
  outro (P46).
- **Para a geração** antes de qualquer outra chamada se faltar o Qdrant, o corpus 3GPP ou a
  referência OpenAPI. Um documento escrito sem esse contexto parece igual aos outros e é
  pior.

## Planner — as peças, em ordem

- Agrupa as regras pelo endereço que o banco já deu (`_rule_group_key`): operação, path,
  callback, schema, segurança. O endereço é lido, não decidido.
- **Respostas de erro (P27), em código:** quando o banco declara `default` e `4XX`/`5XX` na
  mesma operação, as faixas ficam de fora, e a escolha vai para
  `x-ai-generation.error-responses`.
- **Com legado (Pass 1):** para cada operação do legado, um LLM decide `keep`, `update` ou
  `discard`.
- **Regras restantes (Pass 2, Phase A):** um LLM por grupo de operação decide se é uma
  operação nova ou se vai para uma que já está no plano. Schemas, segurança, paths e
  callbacks viram peças em código, sem LLM.
- **Ordem:** schemas, segurança, operações, parâmetros de path, callbacks. Primeiro os tipos,
  depois o que os usa.
- O que não couber em nenhuma peça vai para `probable_gaps` e `x-ai-generation.unplaced-rules`.

## Patcher — escreve uma peça, ou aplica as correções

**Construção** (com `validation_errors` vazio):
1. As regras da peça, e só elas. Uma regra que o validador do banco reprovou vai marcada
   DISPUTED, e o modelo decide; nenhuma é descartada (P39).
2. O bloco de regras (`_build_rules_block`) marca também o que o código já decidiu: as regras
   que um erro conhecido corrige (P40) e as respostas deixadas de fora (P27).
3. O contexto: as cláusulas de onde as regras saíram, pelo número; o que essas cláusulas
   citam de outras specs (`rag/cited_specs.py`); as seções da referência OpenAPI dos
   construtos que a peça usa; e o guia de cada tipo de regra (`schemas/rule_types.py`).
4. Uma chamada devolve só o conteúdo da peça. O código o põe no endereço e confere a forma
   (`utils/document_shape.py`) e a estrutura OpenAPI 3.0. Uma peça reprovada é escrita mais
   uma vez, com o que estava errado.

Operações `keep` e `discard` do legado não chamam o LLM.

**Correção** (com correções do Validator):
- Uma chamada devolve edições: `set` ou `remove`, um lugar e um valor. O código as aplica no
  lugar, e nada mais do documento é reescrito.
- O modelo recebe só as regras dos lugares que as correções tocam (`rules_for_places`, P41)
  e lê o documento sem o `x-ai-generation` (`utils/review_view.py`).
- Um lugar escrito com aspas, sem as chaves `{}`, ou com a chave entre colchetes
  (`['{$request.body#/…}']`) é achado assim mesmo (`_key_in`, `place_steps`).
- **Garantias em código**, depois das edições:
  - uma edição que monta mal uma composição `oneOf`/`anyOf` é desfeita;
  - a remoção de um schema que uma regra define é desfeita (P47);
  - o `operationId` não muda;
  - os erros conhecidos são aplicados de novo.

## Assembler — sem LLM

- Junta a peça no documento. Um schema ou esquema de segurança substitui o que havia no
  nome; uma operação `discard` é removida.
- Antes de juntar, a checagem de forma tira o que está onde o OpenAPI 3.0 não permite e
  registra em `shape_errors`, para a revisão.
- Acerta cada `operationId` em código: UpperCamelCase e único, com o método acrescentado
  quando dois coincidem (`utils/operation_ids.py`, P41).
- Depois da última peça, aplica os erros conhecidos.
- Grava o YAML a cada peça, para que uma falha no meio não perca o que já foi feito.

## Reflector — checagens em código, depois duas passadas com LLM

Lê o documento sem o `x-ai-generation`. Só aponta problemas; quem diz o que fazer é o
Validator.
1. **Checagens estruturais, em código:** `$ref` sem alvo, variável de path sem parâmetro,
   composição mal montada, schema inventado, validade OpenAPI 3.0. São candidatos, não
   veredictos. Não acusa como "não referenciado" um schema que uma regra define (P47).
2. **Primeira passada, parte por parte:** cada operação (com os parâmetros do path) e cada
   schema, contra as regras e o contexto com que foram escritos.
3. **Segunda passada, sobre o documento inteiro:** confirma ou descarta cada problema e
   procura o que nenhuma parte mostra sozinha (regra não aplicada, algo inventado,
   incoerência entre operações).

Problemas num lugar que um erro conhecido corrige, ou no `x-ai-generation`, são descartados
em código.

## Validator — os problemas viram correções

- Uma chamada transforma os problemas confirmados em correções: `change`, `add` ou `remove`,
  num lugar, com uma instrução.
- Recebe só as regras dos lugares dos problemas e o guia dos tipos delas (P41).
- Descarta em código as correções num lugar que um erro conhecido corrige, as de
  `operationId` e as no `x-ai-generation`.
- Sem correções, a revisão termina.

## Finish — sem LLM

- Confere se o documento segue todos os erros conhecidos, e avisa se não seguir.
- Grava o YAML mais uma vez, com o custo e as chamadas da geração inteira (P43).
- Apaga a coleção do Qdrant que o Loader criou.

---

## Onde mexer

| Para mudar… | Arquivo |
|---|---|
| o que o modelo sabe sobre cada tipo de regra | `schemas/rule_types.py` |
| os prompts | `prompts/<nó>_prompts.py`; a precedência em `prompts/precedence.py` |
| os erros conhecidos do banco | `known_errors/ts_<spec>.yaml` (cada entrada com `mns`) |
| quantas rodadas de correção | `graph/conditions.py` |
| o provedor, o modelo, o Qdrant | `.env` (veja `.env.example`) |

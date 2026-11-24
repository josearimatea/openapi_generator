# Plano de ação — OpenAPI Generator

Criado em 2026-11-24. Diz **em que ordem** os problemas abertos de [PROBLEMS.md](PROBLEMS.md)
serão resolvidos e **como**, passo a passo. O PROBLEMS diz o que está quebrado e por quê; o
[RASTREIO.md](RASTREIO.md) conta as decisões. Cada passo, ao terminar, recebe aqui o estado e
o commit; o detalhe vai para os outros dois.

Regras de trabalho, valem para todos os passos:

- cada passo tem testes e o seu próprio commit; o PROBLEMS e o RASTREIO são atualizados ao fim
  de cada um;
- a solução vale para qualquer MnS e qualquer spec, nunca só para a que está sendo testada;
- nada além do combinado: uma melhoria que aparecer no meio vira proposta, com os custos, e
  espera a decisão;
- o código fica em inglês; `docs/` fica em português;
- exemplos nos prompts: **o exemplo de uma regra geral fica** (critério do rulesbank, 17/nov;
  ver P26).

Os pontos marcados **a decidir** esperam o usuário antes de o passo começar.

---

## Passo 1 — Desfazer o P26

**Estado:** feito (24/nov). 64 testes passam.

1. Reverter o código de `b092dc6` em `prompts/loader_prompts.py`, `prompts/patcher_prompts.py`,
   `prompts/planner_prompts.py`, `schemas/operation.py` e `schemas/rule_types.py`, mantendo a
   frase de `style`/`explode` que entrou depois em `rule_types.py` (P11).
2. Apagar `tests/unit/test_prompts_neutral.py`.
3. Conferir os textos novos da branch `align/nov-rulesbank-analysis` (lacuna declarada,
   conteúdo retirado, serialização): se algum trocou um exemplo real por um placeholder, o
   exemplo volta. Nenhum outro exemplo é retirado.
4. Rodar todos os testes.
5. PROBLEMS: P26 como desfeito, com o commit. RASTREIO: o registro.

## Passo 2 — `default` × `4XX`/`5XX` (P27)

**Estado:** feito (24/nov). 76 testes passam. O item 5 fica para o passo 3, porque a forma
do encaixe depende da decisão sobre a errata.

1. Uma função determinística no Planner (por exemplo `select_error_responses`) agrupa as regras
   de resposta por operação e por callback, e aplica a tabela do P27. Um range sozinho, sem
   `default`, é escrito como o banco trouxe.
2. As regras deixadas de fora não entram no plano nem chegam ao Patcher, e o Reflector não as
   cobra como faltando.
3. O `x-ai-generation` ganha um bloco `error-responses`, com cada regra deixada de fora, o caso
   e o motivo.
4. Testes: um por linha da tabela; o banco real de 18/nov (os 4 métodos com `default`, os 5
   callbacks com `4XX` + `5XX`).
5. Ponto de encaixe para o passo 3: a função recebe a forma escolhida (a tabela, por padrão).

## Passo 3 — A errata do generator (P28)

**Estado:** a decidir antes de começar:

1. como a errata muda a tabela do P27, entre (a) chamada estruturada com citação, (b) sem
   chamada, com o Patcher seguindo a errata, e (c) uma seção que o código reconhece mais texto
   livre (recomendada);
2. a precedência: errata > banco de regras > texto da spec > YAML legado > convenções?
3. o alcance: todos os nós com LLM, ou só as respostas de erro por enquanto.

Desenho, a ajustar pelas decisões:

1. Entrada `--aux PATH…` no `main.py`. O Loader lê os arquivos, corta cada um em 16.000
   caracteres (como o rulesbank), registra o corte no log e grava o texto no estado
   (`user_errata`, declarado no `OpenAPIGenState`, senão o LangGraph o descarta).
2. Um `ERRATA_BLOCK` compartilhado, com a precedência e com "uma escolha que segue a errata está
   certa; onde ela cala, não decide nada", entra nos prompts do alcance decidido. O Reflector e
   o Validator não marcam como erro o que segue a errata.
3. A escolha das respostas de erro sai da errata pelo caminho decidido e chega à função do
   passo 2.
4. O `x-ai-generation` registra os arquivos de errata usados e o que deles virou decisão.
5. A errata é a do generator. A do rulesbank não é passada para cá, porque o banco já a aplicou
   (aviso do N.38b lá).
6. Testes: sem errata, a tabela; com errata, cada forma; o texto chega aos prompts do alcance.

## Passo 4 — Montar o `oneOf` do banco (P29)

**Estado:** a decidir se entra antes da medição. Sem ele, o `Resource` sai errado.

1. Ensinar o Patcher ("SCHEMA COMPOSITION") a forma de 18/nov: o membro `object` de um
   `oneOf`/`anyOf` é o objeto que as propriedades, o `required` e o `additionalProperties` do
   raiz descrevem; a regra `anyOf` (ou `oneOf`) própria no raiz é o membro aninhado, não uma
   palavra-chave solta.
2. Avaliar se uma parte pode ser determinística: a montagem a partir da lista de membros e das
   regras do raiz. Vira proposta, com os custos, antes de fazer.
3. Com dois membros inline, sem como saber de quem é cada propriedade: não adivinhar; registrar
   no `x-ai-generation`.
4. Testes com o `Resource` do banco de 18/nov e com um caso de outra spec (FaultMnS
   `ProbableCause`, `PerfMnS` `PerfMetricValue`).

## Passo 5 — Rodar e medir

**Estado:** ProvMnS possível depois dos passos 1–4; PerfMnS espera o run lá.

1. ProvMnS com o banco de 18/nov (`rules_bank_28532-i20_full_20261118_201117.json`), copiado
   para `data/inputs/rules/ProvMnS/`, sem legado, com `--target ProvMnS`.
2. Conferir como o `openapi_analysis` roda hoje sobre um YAML do generator e com que juiz,
   antes de rodar.
3. Medir as camadas 1 a 3; a 3 tem custo à parte.
4. Atribuir cada diferença: do banco (R3), do generator (P3/P7, R2, P12–P15, P29) e o que os
   mecanismos novos fizeram (conteúdo retirado, lacunas declaradas, serialização, validade,
   respostas de erro deixadas de fora).
5. PerfMnS quando o rulesbank rodar a dela com `--aux`.
6. Registrar no PROBLEMS e no RASTREIO.

## Depois

Sem ordem decidida: P21 (regra anexada a uma operação `keep`/`discard`), P23 (a coleção vaza
quando a execução falha), P24 (o anexo pelo corpus compartilhado; conferir no Qdrant), P25 (README,
NODES.md e docstrings no desenho atual), P3/P7 (tipos importados não declarados), R2
(`NotifyEvent`), e as checagens do P8/P9.

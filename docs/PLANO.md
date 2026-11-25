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

## Antes de medir — o que distorce a medição

**Estado:** feito (24/nov): P24 `e588959`, aborto sem RAG `77d8bb5`, P7/P3 no commit
seguinte. 97 testes passam. Ordem: este bloco, depois o passo 4 (o 3, a errata, fica para
depois por decisão do usuário), depois o 5.

1. **P24:** usar a flag que a biblioteca já tem. O `rag/retriever.py` repassa o `exclude` do
   `qdrant_3gpp_rag.retrieve`, e as consultas (Planner, Patcher, Reflector, passo de `servers`)
   excluem o anexo da spec que está sendo gerada (`spec_number` dela, `annex: True`); os anexos
   de outras specs ficam, porque podem ser a única definição de um tipo. Teste: a consulta leva
   o `exclude`; com o Qdrant no ar, nenhum trecho do anexo da spec gerada volta.
2. **P7/P3 (decidido 24/nov):** o Patcher define um schema só quando uma regra o tem como alvo; um
   `$ref` local sem regra fica como está e vira lacuna registrada; a checagem do Reflector
   deixa de pedir a definição de um tipo sem regra e passa a acusar um schema definido sem
   nenhuma regra.
3. **RAG em silêncio (decidido 24/nov): a execução aborta.** Sem opção para desligar: se o
   Qdrant ou uma coleção que a execução usa (o corpus compartilhado, a coleção da spec, a
   referência OpenAPI) não estiver disponível, a execução para no início com erro, em vez de
   seguir sem contexto e produzir um YAML pior que parece normal.

## Passo 3 — A errata do generator (P28)

**Estado:** decidido (24/nov), pronto para começar.

1. **Entrada:** `--aux PATH…` no `main.py`. O Loader lê os arquivos, corta cada um em 16.000
   caracteres (como o rulesbank), registra o corte no log e grava o texto no estado
   (`user_errata`, declarado no `OpenAPIGenState`, senão o LangGraph o descarta).
2. **Bloco comum:** um `ERRATA_BLOCK` só, escrito uma vez, com:
   - a precedência: a errata do usuário acima de tudo; depois banco > texto da spec > YAML
     legado > convenções;
   - "uma escolha que segue a errata está certa; onde ela cala, não decide nada";
   - "cada entrada vale só para o que nomeia" (aviso do N.38b do rulesbank);
   - "o YAML tem de sair válido".
3. **Versão com errata de cada prompt:** montada pelo código, como o prompt de hoje mais o
   bloco, nunca como cópia à mão. Sem errata, o prompt fica exatamente como está. Entram todos
   os nós com LLM:
   - Loader: capa (`info`) e `servers`;
   - Planner: Pass 1, Phase A, Phase C;
   - Patcher: construção e correção;
   - Reflector: as três passadas;
   - Validator: a revisão.
4. **Respostas de erro (P27):** a tabela continua rodando. Sem errata, como hoje. Com errata, as
   regras que ela deixa de fora vão ao Patcher marcadas como postas de lado pela convenção, para
   escrever só se a errata pedir; o Reflector não as cobra, e aceita as que o Patcher escreveu
   por causa da errata.
5. **Validade:** uma entrada da errata que deixaria o YAML inválido não é aplicada dessa forma;
   o gerador escreve a forma válida mais próxima, se houver, e registra o que não pôde aplicar.
   Os candidatos de validade nunca são dispensados pela errata.
6. **Registro:** o `x-ai-generation` guarda os arquivos de errata usados, as regras postas de
   lado que o Patcher escreveu e o que da errata não pôde ser aplicado.
7. **A errata é a do generator.** A do rulesbank não é passada para cá, porque o banco já a
   aplicou.
8. **Testes:** sem errata, cada prompt é igual ao de hoje; com errata, o bloco chega a todos os
   prompts listados; as respostas de erro postas de lado chegam ao Patcher só com errata; o
   corte de 16.000 caracteres.

## Passo 4 — Montar o `oneOf` do banco (P29)

**Estado:** feito (24/nov), opção (ii). 104 testes passam.

1. Ensinar o Patcher ("SCHEMA COMPOSITION") a forma de 18/nov: as propriedades, o `required` e
   o `additionalProperties` do raiz vão no membro `object` do `oneOf`/`anyOf`; a regra `anyOf`
   (ou `oneOf`) própria no raiz é o membro aninhado, não uma palavra-chave solta. O `Resource`
   entra como exemplo (o exemplo de uma regra geral fica).
2. Uma checagem em código, depois do Patcher, confere cada composição contra as regras do
   schema e acusa ao Reflector a montagem errada (propriedade, `required` ou
   `additionalProperties` no raiz quando há um membro `object`; uma composição do raiz ao lado
   de outra, em vez de aninhada). Não move nada, como o shape check; o laço de correção pede o
   conserto.
3. Com dois membros `object`, sem como saber de quem é cada propriedade: não adivinhar;
   registrar no `x-ai-generation`.
4. Testes: o `Resource` do banco de 18/nov montado certo passa; montado errado é acusado; um
   caso de outra MnS (FaultMnS `ProbableCause`, PerfMnS `PerfMetricValue`).

## Passo 4b — A primeira execução e o que ela mostrou (P30–P32)

**Estado:** a execução de 24/nov foi feita (`provmns_20261124_215042.yaml`; 59% de contrato
na conferência rápida, 4 schemas faltando, o laço não convergiu). A medição pelo
`openapi_analysis` espera os consertos abaixo. Ordem seguida: B–F, depois o P32.

1. **P32, uma peça por chamada** (a proposta principal): schemas, operações e callbacks em
   chamadas próprias, o código decidindo o lugar; contexto por peça (as cláusulas de origem
   das regras, a referência OpenAPI pelo construto); conferência por peça; correção por edição
   por lugar. A Phase C sai.
2. **P31, contexto:** o padrão de nome de schema com `-` e `.`; a referência OpenAPI nunca por
   nome 3GPP. (O resto do P31 entra no P32.)
3. **P30, consertos pontuais:** B (shape check dentro do schema), C (`required: []`), D
   (`_locate` com índice de lista), E (mensagem de validade), F (log em DEBUG). O A só se o
   P32 não for feito. **Feitos B–F (24/nov); ordem seguida: estes primeiro, depois o P32.**
   **P32 feito (25/nov)**, com o item 2 do P31 (ver o P32 no PROBLEMS); o A não é mais
   necessário.
4. Gerar de novo e comparar com a execução de 24/nov; depois o passo 5. **Feito (25/nov):**
   77% de contrato contra 59%, 16/16 schemas, válido; o laço ainda termina com correções
   pendentes que não se aplicam (aspas no lugar, serialização de `4XX`), a decidir.

## Passo 5 — Rodar e medir

**Estado:** ProvMnS possível depois de "Antes de medir" e dos passos 3 e 4; PerfMnS espera o
run lá.

1. ProvMnS com o banco de 18/nov (`rules_bank_28532-i20_full_20261118_201117.json`), copiado
   para `data/inputs/rules/ProvMnS/`, sem legado, com `--target ProvMnS`.
2. Conferir como o `openapi_analysis` roda hoje sobre um YAML do generator e com que juiz
   (já está em `judge-v29`), antes de rodar.
3. Medir as camadas 1 a 3; a 3 tem custo à parte.
4. Atribuir cada diferença: do banco (R3), do generator (P3/P7, R2, P12–P15, P29) e o que os
   mecanismos novos fizeram (conteúdo retirado, lacunas declaradas, serialização, validade,
   respostas de erro deixadas de fora, errata).
5. A mesma execução mostra o estado de R1, P10, P12, P13 e P15, e é a base para diagnosticar o
   R2 (repetir só a chamada do Patcher do PUT, se o `NotifyEvent` degradar).
6. PerfMnS quando o rulesbank rodar a dela com `--aux`.
7. Registrar no PROBLEMS e no RASTREIO.

## Depois

R2 conforme o diagnóstico; P21 (regra anexada a uma operação `keep`/`discard`, só com legado),
P8 e P9 (duas checagens determinísticas), P25
(README, NODES.md e docstrings no desenho atual).

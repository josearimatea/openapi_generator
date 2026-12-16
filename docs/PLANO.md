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

**O que falta (13/dez, depois da geração):** do passo 6, medir pelo `openapi_analysis` a
geração de 13/dez (item 10, custa LLM, espera o ok); o passo 7, os problemas que a geração
mostrou (P41–P43); depois o passo 3 (adiado) e "Depois". Os itens 1 a 9 do passo 6 estão feitos
(`de8297d`, `f816be5` e o P36 (b)); a geração de 13/dez foi feita e conferida à mão — nenhum dos
7 erros de 11/dez está no YAML —, mas não medida. As decisões estão todas tomadas ("Decisões"). Os passos concluídos estão em "Feitos", no fim, como registro.

---

## Decisões (11 e 13/dez)

Detalhe no P33 do PROBLEMS.

1. ~~**`required` com `value` em `MoiChange` e `PatchItem`**~~ — **decidida (13/dez): erro
   conhecido, corrigido pelo documento de erros conhecidos (P40).** O erro é do banco (o "M" da
   tabela é suporte, não presença; TS 32.158 §6.3.3) e foi decidido como errado no analysis
   (`RULES_rules_bank.md` §5.8). A precedência continua valendo: ela ordena decisões, não
   erros. Os outros problemas do banco o usuário corrige pela errata (passo 3); nada se corrige
   pela spec sozinha. Passo 6, item 9. Detalhe no P33 e no P40.
2. ~~**`$` na chave do callback**~~ — **decidida (11/dez): com `$`, por regra explícita no
   guia** (norma OpenAPI: a chave é expressão em tempo de execução, e pela ABNF ela começa com
   `$`; o `$` de hoje vinha do exemplo do prompt). Passo 6, item 4. Detalhe no P15.
3. ~~**`requestBody.required`**~~ — **decidida (11/dez): nada a decidir.** O guia já manda
   `required: true` (28 dos 29 corpos oficiais também); a revisão pediu, e a edição se perdeu
   pelo P36. Passo 6, item 3: o Patcher completa o campo em código; o Reflector e o Validator
   não o cobram. Detalhe no P35.
4. ~~**Conferência rápida (`eval/comparison.py`)**~~ — **decidida (11/dez): alinhar só o barato e
   nunca citá-la como medida** (é local e grátis; a medida é a do analysis). O propósito ficou
   na docstring do módulo. Passo 6, item 7. Detalhe no P37.
5. ~~**`servers` com `default` vazio (P38)**~~ — **decidida (11/dez): manter o vazio, com a lacuna
   explicada na `description`.** Passo 6, item 8. Detalhe no P38.

## Passo 6 — Os erros da medição de 11/dez (P33–P40)

**Estado (13/dez, noite):** itens 1 a 9 feitos no código, com testes (199 passam), commits
`de8297d` (itens 1 a 9), `f816be5` (P31 como o rulesbank) e o do P36 (b). Item 10: **gerado**
(`provmns_20261213_200517.yaml`, com ok do usuário) e conferido à mão, **não medido** — a
medição pelo `openapi_analysis` espera o ok. Item 11: registrado (PROBLEMS, "Execução de
13/dez" e P41–P43; RASTREIO, 13/dez, fim). O que cada item virou, e onde se afastou do texto abaixo, está em "Feito em 13/dez", no fim
do passo.

1. **P34, `references` ao Patcher:** o bloco de cada regra passa a levar
   `openapi_mapping.references` (o schema que a regra nomeia), como os outros campos do
   mapeamento. Teste: as 11 regras de `request_body` do banco de 18/nov chegam ao prompt com o
   nome do schema.
2. **P36, o lugar da correção:** desenhar, com teste, como uma edição acha a chave que o
   Validator escreveu entre aspas ou sem as chaves `{}`, e o que fazer com pedidos que são só
   de serialização do YAML (pôr `4XX` entre aspas). O `$request: {}` já está consertado
   (`d56b0e2`). **É o item de maior efeito no laço:** na rodada 1 a revisão pediu as
   correções dos erros 3, 4 e 5, e todas se perderam aqui.
3. **P35, `requestBody.required` no Patcher (decisão do usuário, 11/dez):** ao pôr a peça, o
   código do Patcher completa `required: true` num `requestBody` que não o tem, quando nenhuma
   regra diz que o corpo é opcional. Sem chamada nova e sem rodada de correção: é a convenção
   que o guia já dá, aplicada em código. O Reflector e o Validator não cobram esse campo (o
   código já o garante, e uma rodada só para isso não compensa). Determinístico e geral.
   Teste: corpo sem `required` sai com `required: true`; com `required` escrito, ou com uma
   regra que diz que é opcional, fica como está.
4. **P15, `$` na chave do callback:** o guia passa a dizer que a chave é a expressão da regra
   na gramática do OpenAPI (`$request.…`), acrescentando o `$` se a regra o omite, sem mudar o
   resto da expressão; o exemplo da tarefa de callback em `patcher_prompts.py` fica coerente
   com isso. Teste: a instrução chega à peça de callback.
5. **P31, as specs citadas (decisão do usuário, 11/dez), como o rulesbank faz:**
   - o corpus passa a ser a primeira coleção que existir de `["3gpp_rel18_all",
     "3gpp_rel18_28"]` (o `GPP_CORPUS_COLLECTIONS` do rulesbank), em vez de só a
     `3gpp_rel18_28`;
   - a spec que está sendo gerada sai **inteira** do corpus (hoje sai só o anexo, P24): o texto
     dela vem das seções do Loader, e outra versão dela no corpus traria texto de outro release;
   - o código acha nas cláusulas de origem da peça as specs citadas ("TS 32.158 [15]" →
     `32158`, como o `spec_number_of` de lá) e busca em cada uma com filtro por `spec_number` e
     `annex: False`, pela consulta da peça; o resultado entra no prompt como contexto, separado
     das cláusulas de origem, com limite de tamanho;
   - alcance: as peças do Patcher, o passo de `servers` e, por tabela, a revisão por operação;
   - **não muda a precedência:** a spec citada é contexto; a regra do banco continua acima dela;
   - **a precedência passa a ser escrita nos prompts (decisão do usuário, 13/dez):** hoje nenhum
     prompt a diz (conferido no Patcher, no Reflector e no Validator), e ela só existe no plano da
     errata (passo 3). Uma linha comum, em todos os nós com LLM que leem regras e trechos da spec
     (Planner, Patcher, Reflector, Validator): a regra do banco vence o texto da spec gerada e o
     das specs citadas, que vence o YAML legado, que vence as convenções; um trecho que contradiz
     uma regra não muda o que se escreve, e uma revisão não pede para mudar a regra por causa
     dele. Quando o passo 3 vier, a errata entra no topo dessa mesma linha. Teste: a linha chega
     a todos esses prompts. Sem ela, a 32.158 no contexto pode levar o modelo a tirar o `value`
     por conta própria, como o exemplo do prompt o levou a escrever o `$`;
   - testes: a citação vira o número certo; a busca leva o filtro; a spec gerada fica fora do
     corpus; sem citação, nada muda no prompt;
   - **cuidado de medição:** muda o contexto de todas as peças (o P1 mostrou que isso pode
     mudar o resultado); entra na mesma regeração, mas a comparação de 11/dez tem de olhar se
     algo certo virou errado.
6. **P39, nenhuma regra é descartada pela nota (decisão do usuário, 13/dez):** a regra reprovada
   pelo banco deixa de ser descartada (o caso `drop` de `_rule_verdict` sai) e vai sempre a
   `review`, com a nota, a objeção da validação e o raciocínio do revisor; o Patcher decide se
   inclui, e a decisão fica registrada. A regra aprovada continua `ok`, qualquer que seja a nota.
   A nota passa a ser lida de `reflector_score` (o campo que o banco grava), aceitando
   `reflection_confidence` se existir. Teste: uma regra reprovada com sugestão de descarte e nota
   baixa chega ao prompt como `review`, com a nota; uma aprovada com nota baixa chega como `ok`.
7. **P37, conferência rápida:** comparar `enum` e `required` como conjuntos e os parâmetros por
   (`in`, `name`), em `eval/comparison.py`. Teste: a mesma lista em outra ordem dá igual; um
   parâmetro trocado de lugar dá igual; um valor diferente continua diferença.
8. **P38, `servers`:** o `default` vazio fica; o código acrescenta à `description` de cada
   variável com `default` vazio uma frase fixa (a spec não dá o valor; depende da instalação),
   como o `placeholder_servers`. Teste: variável vazia ganha a frase; com valor, não muda.
9. **P40, o documento de erros conhecidos (decisão do usuário, 13/dez):**
   - um documento do projeto por spec, versionado fora de `data/inputs/` (que não é
     versionado), escolhido pelo número da spec gerada e lido sempre;
   - cada entrada diz o lugar, a correção e a evidência (a decisão do analysis ou do rulesbank,
     o texto normativo, o oficial); formato estruturado e aplicado pelo código (recomendado; a
     confirmar ao começar o item);
   - aplicado depois que o Patcher põe as peças, antes da revisão; o Reflector e o Validator
     não pedem de volta o que uma entrada corrigiu;
   - uma checagem confere, no fim, que o documento segue cada entrada, e registra no
     `x-ai-generation` as entradas aplicadas;
   - entradas de hoje: tirar `value` de `MoiChange.required` e de `PatchItem.required`;
   - testes: a entrada é aplicada; uma entrada cujo lugar não existe é registrada, não aplicada;
     sem documento para a spec, nada muda.
10. **Gerar de novo e medir pelo `openapi_analysis`** (custa LLM nos dois repositórios; precisa
   de ok explícito). Comparar com a medição de 11/dez campo a campo: os 7 erros devem sumir (os
   5 do generator pelos itens 1 a 4, os 2 do banco pelo item 9), e nada certo pode virar
   errado.
11. Registrar no PROBLEMS e no RASTREIO, com o commit de cada item.

**A geração de 13/dez (item 10, primeira metade):** mesmo banco, spec e alvo de 25/nov; 57
chamadas, 227 s, US$ 0,175 (sem a última revisão, P43); 3 rodadas, 1 correção pendente. No
YAML, conferido à mão e pela conferência rápida: os 7 erros de 11/dez não estão (os 2 `value`
saíram pelo P40, o corpo do `notifyMOICreation` tem o `$ref` pelo P34, os 5 callbacks têm
`required: true` pelo P35, não há `$request: {}` pelo P36); o corpo dos callbacks é igual ao do
oficial, com a chave `{$request.body#/…}` (o `$` é o certo pela norma, P15); contrato 168/191
(88%) na conferência rápida, como em 25/nov. A geração mostrou P41 (o laço oscila), P42
(`disputed` dentro da operação) e P43 (o custo sem o fim), no passo 7. Detalhe no PROBLEMS,
"Execução de 13/dez". Falta a outra metade: medir.

**Feito em 13/dez (itens 1 a 9; sem gerar, sem medir):**

1. **P34:** o bloco da regra ganha a linha `references`, com o alvo do `$ref`
   (`'#/components/schemas/<Nome>'`, ou `'<arquivo>#/…'` quando externo); o prompt diz que um
   corpo ou resposta cujo valor é só o media type tem o schema ali. Teste com as 11 regras de
   `request_body` do banco de 18/nov (`NotifyMoiCreation` chega ao prompt).
2. **P36:** o `_locate` acha a chave escrita entre aspas (`'{$request…}'`, como o YAML a mostra)
   ou sem as chaves (`$request.…`), só quando uma única chave casa; uma chave nova é criada sem
   aspas. Os pedidos só de serialização (pôr `4XX` entre aspas) **são descartados pelos prompts**
   (Validator e correção), não por código; e o escritor do YAML (Assembler) põe aspas em todo
   código e faixa sob `responses` (`'200'`, `'4XX'`; `default` sem aspas; `components.responses`,
   que tem nomes, fica como está), o que tira o motivo do pedido. Ver a nota abaixo.
3. **P35:** `utils/request_body.py` completa `required: true` (primeiro, como o oficial) em todo
   corpo sem `required`, nas peças de operação e de callback. Corpo opcional só por sinal
   estruturado: uma regra que mapeia `requestBody.required` como falso; o texto da regra não é
   lido ("optionally commentSystem" fala de um campo). O Reflector não o conta como problema e o
   Validator não escreve correção dele.
4. **P15:** o guia (`callback`) e a tarefa da peça de callback dizem: a chave é a expressão na
   gramática do OpenAPI, com `$`, acrescentado se a regra o omite, nada mais muda.
5. **P31, como o rulesbank (completado em 13/dez, noite, a pedido do usuário):** `rag/cited_specs.py` acha as
   citações ("TS 32.158 [15]", também partidas nas tabelas em grade) nas cláusulas de origem da
   peça e na cláusula de URI do `servers`, busca cada spec citada (até 3 por peça) com
   `spec_number` + `annex: False`, na primeira coleção que existir de
   `["3gpp_rel18_all","3gpp_rel18_28"]`, pela frase em volta da citação, e põe o resultado num
   bloco próprio ("CITED SPECIFICATIONS"); o contexto da revisão por operação o leva junto. A
   spec gerada nunca é buscada ali. **As buscas por similaridade** (Planner, Reflector sobre o
   documento, Patcher sem cláusula, `servers`) passaram a ser duas, como no rulesbank
   (`rag.retriever.two_source`): a spec gerada vem da coleção da execução (o Loader a indexa da
   versão exata, sem anexos), k trechos; as outras specs vêm do corpus (a primeira de
   `GPP_CORPUS_COLLECTIONS`) com a spec gerada **inteira** fora, k // 2 trechos (menos que o
   rulesbank, pelo ruído que a sonda mostrou); cada trecho vai marcado com a origem.
   `QDRANT_COLLECTION` saiu (o `.env` ainda tem a linha, agora ignorada). Antes de implementar,
   num primeiro momento eu tinha deixado essas buscas como estavam e só a das specs citadas
   com a coleção nova; o usuário pediu para ver como o rulesbank faz e testar.
   **Sonda de 13/dez (sem LLM, Qdrant local, banco de 18/nov, 28532-i20):** antes, as 5
   consultas dos nós achavam na `3gpp_rel18_28` quase só a 28.532 (a `28532-i20`, a mesma
   versão), com 28.312, 28.622, 28.831 e, no Patcher sem cláusula, anexos OpenAPI da 28.623 e
   da 28.541; só a `3gpp_rel18_all` sem a 28.532 traria ruído de outras séries e o `PatchItem`
   da TS 29.571, outro tipo com o mesmo nome. Com as duas fontes, a parte da spec vem toda da
   28.532 e é a pertinente (createMOI, getMOIAttributes, MoiChange, PatchItem, a URI), e a do
   corpus traz sobretudo a 32.158 (a 6.3.3 na revisão, a URI no `servers`), com algum ruído
   marcado como fundo (28.831, 28.312, 29.519, 29.501). Essa primeira versão ainda indexava a
   spec com o corte antigo (seções, só vetor denso) e repetia trechos (o MoiChange 3 vezes); o
   usuário lembrou que o rulesbank já resolve isso. **Ajuste (13/dez, a pedido do usuário):** a
   coleção da execução passou a ser indexada como o corpus, pelo `qdrant_3gpp_rag` que o
   rulesbank usa — `chunk_spec_sections(include_annexes=False)` (um trecho por cláusula, tabela
   inteira, caminho de títulos no início) e `index_segments(hybrid=True)` (denso + BM25, id pelo
   conteúdo, então trecho igual é gravado uma vez) — e buscada por `retrieve` (híbrida com RRF,
   ordem estável). **Anexos fora de toda busca:** além da coleção da execução, a parte do corpus
   e a busca sem coleção da execução excluem `annex: True` (a decisão de nunca usar anexos; o
   único caso do rulesbank que os usa não foi copiado). Sonda de novo, mesmas 5 consultas:
   301 trechos da 28532-i20, 0 de anexo, 0 textos iguais; a parte da spec continua pertinente
   (12.1.1.1.x, createMOI, as cláusulas do recurso `{className}={id}`, as de tipos de dados) e
   nada se repete — títulos iguais na tela eram subcláusulas diferentes (12.1.1.1.1, .2, .3…);
   o corpus traz 32.158 (PATCH e a URI abreviada) e o mesmo ruído marcado (28.831, 28.312,
   29.504, 29.519, e o `PatchItem` da 29.571 pela tabela). O ruído de outras séries não é
   filtrado no rulesbank também; lá, como aqui, só vai marcado. A linha de
   precedência (`prompts/precedence.py`) está em todos os prompts com LLM que leem regras e
   texto da spec: Planner (passadas 1 e 2), Patcher (peça, correção, `servers`), Reflector (as
   duas passadas) e Validator; a passada 1 do Planner deixou de chamar a lista de entradas de
   "ordem de prioridade" (punha o legado acima das regras).
6. **P39:** o caso `drop` saiu, com o `RULE_RESCUE_CONFIDENCE`; a reprovada vai a revisão com
   objeção, defesa, nota (`reflector_score`, ou `reflection_confidence`) e a sugestão de
   descarte do banco; a aprovada é `ok` qualquer que seja a nota. O modelo diz o que decidiu de
   cada regra em revisão num campo novo, `disputed`, que vai ao log.
7. **P37:** `enum` e `required` comparados como conjuntos, parâmetros por (`in`, `name`); o
   resto das listas por posição. No YAML de 25/nov, a conferência rápida passa de 77% a 88% de
   contrato (só a ordem; não é medida).
8. **P38:** `explain_empty_defaults` acrescenta à `description` de cada variável com `default`
   vazio uma frase fixa: "The specification gives no value for this variable; it depends on the
   deployment, so the default is left empty."
9. **P40:** `known_errors/ts_28532.yaml` (na raiz do repositório, versionado), lido pelo Loader
   pelo número da spec; aplicado pelo Assembler depois da última peça e de novo depois de cada
   rodada de correção; o Validator descarta correção num lugar que uma entrada corrige; o
   resultado vai a `x-ai-generation.known-errors`; o nó final confere que o documento segue
   cada entrada. Ações: `remove_value`, `remove`, `set`. Aplicado ao YAML de 25/nov (sem LLM),
   deixa `MoiChange.required` e `PatchItem.required` iguais ao oficial.

**Nota sobre o P36 (decidido em 13/dez: o escritor põe as aspas):** os pedidos "pôr `4XX` entre aspas" vinham de um texto real da
norma: o OpenAPI 3.0 diz que o código de status "MUST be enclosed in quotation marks" no YAML, e
o oficial escreve `'200'`. Hoje o escritor do YAML põe aspas só onde o YAML exige (`'200'` sim,
`4XX` não). Segui o plano (descartar o pedido) e deixei a alternativa ao usuário: o escritor pôr aspas em
todo código de status, o que atende a norma e tira o motivo do pedido. O usuário escolheu a
alternativa: `nodes/assembler.py` (`_quoted_status_codes`) põe aspas, só no arquivo gravado, em
toda chave de `responses` que é código ou faixa; o estado guarda as chaves como estão. Nenhum
YAML oficial do workspace tem `4XX` para comparar; os oficiais têm `'200'`/`'204'` com aspas e
`default` sem, e é o que o escritor segue. Teste: `tests/unit/test_status_code_quoting.py`.

## Passo 7 — O que a geração de 13/dez mostrou (P41–P44)

**Estado (15/dez):** a lista de problemas foi revisada a pedido do usuário. Só três coisas
continuam por fazer (PROBLEMS, "Em aberto"):
- tornar a MnS obrigatória na geração — **feito (15/dez)**;
- conferir numa geração os consertos de 15/dez (P45, P47, os colchetes e a MnS obrigatória),
  que custa LLM — **falta**;
- atualizar a documentação de apoio (P25) — **feito (15/dez)**.

P41 a P47 estão fechados, feitos ou aceitos, cada um com a observação de quando volta. P28, o
resto do P31, P21, P8 e P9 saíram da lista: não são erro, ou estão fora do escopo.

**Estado (14/dez, fim):**
- **P41:** os consertos estão feitos, testados e medidos numa geração com análise
  (itens 1.5 a 1.10). As oscilações antigas não voltaram. A revisão ainda não convergiu, por
  causa do P44.
- **P42:** fechado como erro conhecido e aceito.
- **P43:** feito e visto numa execução real.
- **P44:** aceito, com cuidado. Aconteceu numa geração completa.

**Estado (13/dez, noite):** P41 investigado com uma sonda. O `operationId` foi consertado (b2),
e o resto do P41 está no item 1. P42 segue sem causa conhecida. P43 foi feito.
**Estado (13/dez, antes):** registrado, nada feito. P41 e P42 **precisam ser investigados a fundo**:
a causa de nenhum dos dois é conhecida, e por isso não há conserto planejado para eles — só a
investigação. Conserto se decide depois de achar a causa, com o usuário. Só o P43 tinha causa
confirmada (no código e nos três logs), e foi consertado em 13/dez.

1. **P41, o laço oscila — investigar a fundo.** Causa desconhecida. Não se sabe por que a
   revisão volta aos mesmos lugares, nem se o problema está no Reflector, no Validator, no
   Patcher ou na forma como o documento chega a eles. A investigação começa por uma execução
   em DEBUG (custa LLM; pode ser a mesma que for medida), lendo rodada a rodada o que a revisão
   confirmou e o que o Validator pediu no `PatchItem.from`, nos `operationId` e no schema
   `json-patch`; e pelo log de 25/nov, que está em DEBUG e teve a mesma troca de `operationId`.
   **Atualização (13/dez, noite).** A investigação foi feita com uma sonda: o grafo real com
   o banco reduzido a 36 regras, 34 chamadas e US$ 0,087, em DEBUG. As causas estão no
   PROBLEMS, P41.
   - **`operationId`: decidido e feito (b2).** O Patcher dá o nome uma vez. O código o põe em
     UpperCamelCase e o torna único, acrescentando o método quando dois nomes coincidem. A
     revisão nunca mais o muda. Falta medir numa execução real.
   - **Erros cometidos com o contexto disponível** (o `json-patch` como um item, o
     `additionalProperties` esquecido): aceitos como limitação, porque as rodadas seguintes os
     consertaram.
   - **Contexto que falta: decidido e feito (13–14/dez).** As sondas e as bancadas que levaram
     a cada conserto estão no PROBLEMS, P41.
     1. Reflector: os `parameters` do path na parte de cada operação, e o parágrafo sobre
        herança. Feito.
     2. Reflector: os problemas num lugar que um erro conhecido corrige são descartados em
        código. Feito.
     3. Frase no guia de `schema_property`: uma condição sobre quando uma propriedade aparece
        não pede para reestruturar o schema. Feito. Na bancada, a queixa do `from` caiu de
        3/10 para 0/10.
     4. Validator e correção do Patcher: só as regras dos lugares tocados e o guia dos tipos
        delas. Feito. Na bancada, o `op` sem `$ref` nas correções caiu de 7/10 para 1/10.
     5. **Feito (14/dez):** marcar no bloco de regras as regras que um erro conhecido corrige, com o
        texto da correção, para todos os nós. Sem isso, o Validator, que agora lê a regra 34,
        pode pôr `value` no `required` por um caminho que o filtro não pega.
     6. **Geração completa de 14/dez:** convergiu, mas acrescentou `4XX`/`5XX` às quatro
        operações. O Reflector revisou o registro `x-ai-generation`, e o Validator desfez a
        decisão do P27. Detalhes no PROBLEMS, P41.
     7. **Feito (14/dez):** a revisão não lê o `x-ai-generation`, e as regras deixadas de fora
        pela escolha das respostas de erro levam a decisão no bloco de regras.
     8. **Feito (14/dez):** nova geração completa (16:42). Ela convergiu, sem `4XX`/`5XX`, mas
        o `required` do `Resource` oscilou: a correção o pôs na raiz, e a rodada seguinte o tirou.
     9. **Feito (14/dez):** a convenção do membro `object` do `oneOf`/`anyOf` foi para o guia de
        `schema_property`, que todos os nós recebem, e uma garantia em código desfaz a correção
        que monta mal uma composição. Testado sem LLM: 246 testes.
     10. **Feito (14/dez):** geração das 16:57 e análise. O erro do `Resource` não voltou, e a
         análise deu 205/205 e 232/232, com 0 errados. A revisão não convergiu por causa do P44.
         Foi uma geração e uma análise.
2. **P42, `disputed` dentro da operação — fechado (14/dez) como erro conhecido e aceito,
   por decisão do usuário.** Resolve-se sozinho: o Assembler tira o campo. A sonda não o
   reproduziu. O texto abaixo fica como histórico. Causa desconhecida. Não se sabe
   por que o modelo pôs o campo dentro da operação, por que só no PUT, nem por que numa peça sem
   regra em disputa. A investigação começa pelo que o modelo recebeu e devolveu nessa peça (o
   log em DEBUG guarda isso) e pelo uso do campo no prompt e no schema da resposta.
3. **P43, o custo sem o fim — feito (13/dez), não visto numa execução real.** Causa: só a
   gravação do YAML grava o custo, e a revisão final roda depois da última gravação. O
   `finish_node` grava o documento de novo com o total do pipeline inteiro, e o log ganha
   `Finish → run total: …`. Teste: `tests/unit/test_run_total.py`.
4. **P44, media types `vnd.3gpp.…` — aceito (14/dez), por decisão do usuário.** A TS 28.532
   se contradiz entre o texto e a tabela, e o Reflector às vezes segue o texto contra a regra
   do banco. É raro, mas pode tirar media types do documento (sonda com1). Fica só registrado.
   **Atualização (14/dez):** aconteceu na geração das 16:57. Os media types saíram por uma
   rodada e voltaram na seguinte, e a revisão não convergiu. Continua aceito, por decisão do
   usuário, mas com cuidado: já aconteceu algumas vezes, e pode ser preciso resolver no futuro.
   O caminho, se for resolver, está no PROBLEMS, P44.
5. **P47, o Reflector manda remover um schema que o banco exige — feito (15/dez), testado sem
   LLM:** a acusação sai na origem, e a correção não remove o schema. Era assim: Na
   rodada 3 das 16:57, a segunda passada confirmou a acusação estrutural de que o
   `CmNotificationTypes` não é referenciado, e o Validator mandou removê-lo, embora a regra 120
   o defina. Não aplicado só porque as rodadas acabaram. Causa não confirmada. Caminho possível
   no PROBLEMS, P47; nada decidido.
6. **P45, erros conhecidos por spec e não por MnS — feito (15/dez), testado sem LLM.** Falta
   ver numa geração do PerfMnS (custa LLM). Era assim a proposta:
   Um campo obrigatório `mns` em cada entrada; `load_known_errors` filtra pela MnS alvo
   (`target_mns`), e uma entrada sem `mns` fica de fora com aviso. Testes sem LLM; depois, uma
   geração do PerfMnS para conferir, com o ok do usuário. Detalhe no PROBLEMS, P45.
7. **P46, `info.version` da capa — fechado (15/dez), por decisão do usuário.** O padrão continua
   a versão da capa da spec, e a flag `--info-version` grava o número que a pessoa escolher.
   Testado sem LLM. Detalhe no PROBLEMS, P46.

## Passo 3 — A errata do generator (P28)

**Estado:** decidido (24/nov), adiado por decisão do usuário. **Nota (11/dez):** é a única via
para os dois erros que vêm do banco fechado (`required` com `value` em `MoiChange` e
`PatchItem`, R3). *Substituída em 13/dez:* esses dois são erros conhecidos e saem pelo
documento de erros conhecidos (P40, passo 6, item 9). A errata fica para as escolhas do usuário
e para os problemas do banco que ele achar; a precedência sem a errata já entra nos prompts no
passo 6, item 5.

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
   - Planner: Pass 1, Phase A (a Phase C saiu com o P32);
   - Patcher: construção (cada peça) e correção (edições);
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

## Padronização das pastas de insumo (15/dez) — feito neste repo: `legacy/` → `official/`

Registrado a pedido do usuário, nas discussões do `openapi_experiments`; o mesmo item está nos
planos dos outros três repos.

O mesmo tipo de arquivo tem um nome diferente em cada repo do workspace (conferido em 15/dez nos
quatro; o `openapi_chatbotUI` e o `qdrant_3gpp_rag` não têm pasta própria desses arquivos):

| O que é | rulesbank | generator | analysis | experiments |
|---|---|---|---|---|
| YAML oficial da 3GPP | `data/inputs/yamls/` | `data/inputs/legacy/<MnS>/` | `data/inputs/reference/<MnS>/` | `data/inputs/<id>/reference/<MnS>/` |
| norma OpenAPI (OAS) | `data/references/openapi_reference/` | — | — | — |
| spec 3GPP em markdown | `data/inputs/3gpp/md/` | `data/inputs/3gpp/` | `data/inputs/specs/` | `data/inputs/<id>/specs/` |

**Decidido (usuário, 15/dez):** `reference` fica para a **norma OpenAPI**, como já está no código
do rulesbank (`OPENAPI_REFERENCE_DIR`; o `qdrant_3gpp_rag` também cita esse caminho num teste).
O nome da pasta diz **o que o arquivo é**, não o papel dele: o mesmo ProvMnS 17.7.0 é "legado" no
generator e "gabarito" no analysis; o papel é dado pela flag do CLI (`--legacy-openapi`,
`--legacy-yaml`) ou pelo manifesto do experimento.

**Proposta:** `official/<MnS>/` para os YAMLs oficiais da 3GPP nos quatro repos.

**A decidir (vale para os quatro, decidir uma vez):**
1. o generator passa de `legacy/` a `official/`, ou fica `legacy/` (lá o nome não conflita com a
   norma);
2. o rulesbank passa de `yamls/` a `official/`;
3. os nomes dos arquivos seguem o padrão do analysis, `TS<spec>_<MnS>_v<versão>.yaml`, em todos;
4. a pasta das specs ganha um nome só nos quatro (ex.: `specs/`).

**Feito neste repo (15/dez), por decisão do usuário: só o item 1, a pasta `legacy/` passou a
`official/`.** O usuário pediu que mudasse só o que era padronização de pasta, sem lógica. Os
itens 2 a 4 (a pasta do rulesbank, os nomes dos arquivos e a pasta das specs) não foram
feitos aqui.
- `data/inputs/legacy/` foi movida para `data/inputs/official/`, com as subpastas por MnS. A
  pasta não é versionada.
- `config/paths.py`: `INPUTS_LEGACY_DIR` virou `INPUTS_OFFICIAL_DIR`. O `TEST_LEGACY_PATH`
  aponta para a pasta nova e continua sem a subpasta `ProvMnS/`, quebrado como antes: corrigir
  isso não fazia parte do pedido.
- Os 5 testes, o texto do notebook `test_loader` e o exemplo do docstring de `main.py`.
- Os 273 testes passam; os 45 dos 5 arquivos que leem o YAML oficial rodaram, nenhum pulado.

Documentos históricos (RASTREIO, problemas, logs de run) citam os caminhos antigos e não são
reescritos: a mudança é anotada no RASTREIO quando for feita.

**O que muda aqui, se a pasta passar a `official/`** (item 1):
- `config/paths.py`: `INPUTS_LEGACY_DIR` e `TEST_LEGACY_PATH`. O `TEST_LEGACY_PATH` já está
  quebrado hoje: aponta para `legacy/rel_17_TS28532_ProvMnS.yaml`, sem a subpasta `ProvMnS/` onde
  o arquivo está;
- o exemplo do docstring de `main.py` (`--legacy-openapi data/inputs/legacy.yaml`);
- 5 testes que usam `legacy/<MnS>/rel_18_…` como **oficial** (`test_document_shape.py`,
  `test_openapi_validity.py`, `test_composition_check.py`, `test_reference_gaps.py`,
  `test_bank_gaps.py`) e 3 notebooks (`test_planner`, `test_patcher` pelo `TEST_LEGACY_PATH`;
  `test_loader` no texto);
- se o item 3 passar: os 4 arquivos `rel_17_…`/`rel_18_…` viram `TS28532_<MnS>_v<versão>.yaml`,
  e os testes acima mudam junto;
- o item "YAML legado como contexto", em "Depois", cita `data/inputs/legacy/ProvMnS/…`.

A flag `--legacy-openapi` fica: ela diz o papel do arquivo.

## Depois

Sem ordem fixa; nenhum tem efeito medido na execução de 25/nov.

- **P31, o resto do contexto:** o Planner (Pass 1, Phase A) e as passadas do Reflector sobre o
  documento inteiro ainda buscam a spec por similaridade; trocar pela cláusula de origem das
  regras, como no Patcher, se aparecer efeito.
- **YAML legado como contexto — só aqui, não no rulesbank (decisão do usuário, 13/dez).** O
  generator tem de aceitar o YAML de uma versão anterior do documento (ex.: o Rel-17 ao gerar o
  Rel-18) como contexto. Isso é feito **somente aqui**: o banco é extraído da spec, e o legado
  não tem lugar nele; quem escreve o YAML é quem aproveita como algo foi modelado antes.
  - **O que existe aqui (conferido em 13/dez):** `--legacy-openapi` no `main.py`. O Loader
    parte de uma cópia do legado em vez do esqueleto vazio; o Planner, Pass 1, decide por
    operação do legado `keep`/`update`/`discard`; a precedência (`prompts/precedence.py`) põe o
    legado abaixo do banco e da spec; `utils/reference_gaps.py` conta como definido um schema
    que o legado já tem. **Nunca rodado numa execução real:** os 3 logs de execução guardados
    (24/nov, 25/nov, 13/dez) são todos sem legado, e o P21 está latente por isso.
  - **A decidir antes de fazer:** hoje o legado é a **base** do documento (o ponto de partida),
    não só contexto; se fica assim, ou se passa a ser contexto lido pelos nós, é escolha do
    usuário. E como medir: com `data/inputs/official/ProvMnS/rel_17_TS28532_ProvMnS.yaml` como
    legado. O `rel_18_…` da mesma pasta é o próprio alvo e nunca entra como legado (copiaria a
    resposta).
  - **No rulesbank (conferido em 13/dez, nada mudado lá):** `--legacy-yaml` está implementado.
    O Reader carrega o arquivo em `legacy_yaml_context`, cortado em `LEGACY_YAML_MAX_CHARS =
    8000`; o `LEGACY_YAML_BLOCK` (`prompts/user_context.py`) entra nos prompts do Planner, da
    análise de seção, do Extractor, do Reflector e do Validator, abaixo da errata e da spec; há
    testes (`tests/unit/test_user_context.py`). Nenhum log de execução de lá mostra o legado
    carregado. Pela decisão acima, isso sai de lá; a retirada é trabalho do rulesbank, a
    registrar e fazer naquele repositório.
- **P21:** regra de operação anexada pela Phase A a uma operação `keep`/`discard` (só com
  legado).
- **P8 e P9:** duas checagens determinísticas, como guarda (não houve erro desses em 25/nov).
- **P25:** README, NODES.md e docstrings no desenho atual, com as peças e as edições do P32.
- **Outras MnS (decisão do usuário, 11/dez: testar depois):** a PerfMnS, quando o rulesbank
  rodar a dela com `--aux` (hoje só há bancos parciais, de 29/out). Também a FaultMnS, que é o
  único teste real do caso de dois membros `object` numa composição (`ThresholdLevelInd`): o
  código o registra em `ambiguous-compositions` sem adivinhar (P29), mas só um teste unitário,
  com regras montadas à mão, o exercitou.

Fora daqui: a calibração humana do juiz é tarefa do `openapi_analysis`.

---

## Feitos

Registro dos passos concluídos, na ordem em que foram feitos.

### Passo 1 — Desfazer o P26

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

### Passo 2 — `default` × `4XX`/`5XX` (P27)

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

### Antes de medir — o que distorce a medição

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

### Passo 4 — Montar o `oneOf` do banco (P29)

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

### Passo 4b — A primeira execução e o que ela mostrou (P30–P32)

**Estado: concluído (25/nov).** Consertos B–F e P32 em `064a948`; o `_set_at` em `d56b0e2`.
A execução de 25/nov foi medida pelo `openapi_analysis` em 11/dez (passo 5). Antes: a
execução de 24/nov foi feita (`provmns_20261124_215042.yaml`; 59% de contrato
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

### Passo 5 — Rodar e medir

**Estado: feito (11/dez), pelo `openapi_analysis`, para a ProvMnS.** O YAML de 25/nov
(`provmns_20261125_005351.yaml`) foi medido lá com o juiz `judge-v30`: válido, 97,6% do
oficial reproduzido certo (200/205), 97,8% do gerado certo (224/229), 0 indecisos, 7 erros (5 do
generator, 2 da regra do banco, N.8), com causa achada (P33 no PROBLEMS). R1, P11–P14 e P16 confirmados; R2, P3/P7, P10 e
P29 foram para Resolvidos; o P15 foi reaberto (passo 6, item 4). O passo 3 (errata) ficou de fora por
decisão do usuário. A PerfMnS ficou para depois ("Depois"): só há bancos parciais (29/out), e o analysis a
marca como "não pedida". O que segue é o plano original, como foi.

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
6. PerfMnS: adiada para depois (11/dez; ver "Depois").
7. Registrar no PROBLEMS e no RASTREIO.

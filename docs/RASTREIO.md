# Documento de Rastreio — OpenAPI Generator

Este documento é um caderno de bordo do projeto, no mesmo espírito do `RASTREIO.md`
do `openapi_rulesbank`. A ideia é registrar, em texto corrido, as ideias que motivaram
cada etapa, o que foi de fato implementado, o que mudou e por quê, e o que foi testado —
de forma que sirva como matéria-prima para a escrita da dissertação mais adiante. Não
pretende ser documentação técnica (isso está no README, no NODES.md e no código);
pretende contar a *história* das decisões.

É versionado desde o commit `c16ce9b`; antes a pasta `docs/` ficava no `.gitignore`,
por ser um registro pessoal e em evolução. A cada mudança relevante, acrescente um
parágrafo novo em vez de reescrever o que já está aqui.

Registro de atualizações:
- 2026-08-19 — correção da Phase C, achado do `requestBody` inferido.
- 2026-08-22 — métrica de comparação versionada, teste entre modelos, taxonomia dos
  oito tipos de regra.
- 2026-08-23 — `info`/`externalDocs` lidos da capa e `servers` deduzido das cláusulas
  de URI, ambos por LLM; proveniência agrupada e apresentação alinhada ao original.
- 2026-08-23 — Reflector e Validator implementados, topologia com o Assembler antes da
  revisão, e os três bugs que faziam o revisor estragar o documento.
- 2026-09-19 — o ProvMnS em escala: a Phase C deixa de descartar schemas (17% → 46% de
  contrato), e o laço de correção aparece como o defeito dominante que sobrou.
- 2026-09-20 — a sessão de esconder informação: o Patcher, o Reflector e a chamada de
  correção trocam fragmentos por documentos e documentos por fragmentos; o laço
  converge pela primeira vez.
- 2026-10-01 — seis divergências entre o rulesbank e o gerador, fechadas do lado do
  gerador; o nível dos parâmetros passa a ser decidido pelo endereço da regra.
- 2026-10-06 — P10: o `openapi_analysis` acha relatório do Patcher e schemas vazando
  para o YAML de 20/set 19:41 (registrado só no `PROBLEMS.md`).
- 2026-11-08 — o corte do documento passa a ser o do `qdrant_3gpp_rag`; seis mudanças
  do banco a conferir aqui (P11–P16).
- 2026-11-10 — leitura do código inteiro contra os documentos, e alinhamento com as
  decisões do rulesbank até o run de 09/nov.
- 2026-11-12 — consertos rápidos (P17, P18, P20, P22; P10 e P23 em parte).
- 2026-11-16 — a D.10 sai: `default` × `4XX`/`5XX` vira preferência do usuário; o
  generator se alinha às decisões de 12–13/nov do rulesbank e do analysis.
- 2026-11-24 — o rulesbank desfaz a retirada dos exemplos e o P26 daqui fica a desfazer;
  `default` × `4XX`/`5XX` decidido (P27); a errata do generator (P28) e o `oneOf` (P29)
  entram no plano (`PLANO.md`, novo).
- 2026-11-24 — decisões da errata (lida por LLM em todos os nós, errata acima de tudo, YAML
  sempre válido) e do `oneOf` (prompt + checagem); P24 confirmado; a releitura mostra que a
  maioria dos problemas antigos é do fluxo daqui.
- 2026-11-24 — consertados P24, o aborto sem RAG, P7/P3 e P29; a errata (P28) fica para
  depois.
- 2026-11-24 — primeira execução com o banco de 18/nov: 59% de contrato, 4 schemas
  perdidos; o contexto dos modelos é em boa parte ruído; proposta de uma peça por chamada (P30–P32).
- 2026-11-25 — P32 feito: uma peça por chamada (schema, operação, parâmetros do path,
  callback), posta no endereço pelo código; contexto pelas cláusulas de origem; correção por
  edição; a Phase C saiu.
- 2026-11-25 — execução com o P32: 77% de contrato (59% em 24/nov), os 16 schemas, válido; o
  laço ainda não converge por correções que não se aplicam.
- 2026-12-11 — a execução de 25/nov medida pelo `openapi_analysis`: 97,6% do oficial
  reproduzido certo, 7 erros, com causa achada (P33–P38); o PROBLEMS e o PLANO reorganizados
  para mostrar só o que falta; decisões 2 a 5 investigadas na norma, nos YAMLs e na spec.
- 2026-12-13 — a precedência ordena decisões, não erros: os erros conhecidos do banco vão num
  documento à parte, aplicado sempre (P40); nada se corrige pela spec sozinha; nenhuma regra é
  descartada pela nota (P39); as specs citadas entram no contexto, como no rulesbank.
- 2026-12-13 (noite) — passo 6, itens 1 a 9, no código e com testes, sem medir; o P31 com
  alcance menor que o planejado (só as specs citadas mudam de coleção).

---

## A ideia central

Se o `openapi_rulesbank` transforma a especificação normativa do 3GPP num banco de
regras estruturado, o `openapi_generator` é a etapa seguinte: transformar esse banco de
regras numa OpenAPI concreta. A hipótese de trabalho é que, tendo as regras já extraídas
e validadas, a geração do documento deixa de ser um problema de leitura de spec e passa a
ser um problema de composição — montar cada operação e cada schema a partir das regras
que os fundamentam, de forma rastreável.

O pipeline é um grafo LangGraph com um laço por operação: um Loader carrega os insumos,
um Planner decide quais operações gerar e quais regras fundamentam cada uma, e então,
para cada operação, um Patcher produz o fragmento OpenAPI, um Reflector critica, um
Validator decide se aceita ou manda refazer, e um Assembler funde o fragmento no
documento acumulado. A escolha de trabalhar operação por operação, e não documento
inteiro de uma vez, tem a mesma motivação que a decisão análoga no rulesbank: mantém os
erros localizados e permite refazer só o que falhou.

Uma premissa importante do desenho, que vale registrar porque tem consequências: o banco
de regras é o **contrato exclusivo** da geração. A spec 3GPP entra apenas como contexto
de apoio via RAG, e o prompt do Patcher proíbe explicitamente usá-la como fonte de
construções que nenhuma regra pediu. Isso torna a geração auditável — cada elemento do
YAML deveria poder ser rastreado até uma regra — mas significa também que uma lacuna no
banco vira uma lacuna no documento final, sem que o gerador tenha como compensar.

---

## O problema das regras que o banco rejeitou, e o *reasoning* sobre elas

Esta é a decisão de projeto mais interessante até agora, e a que gerou o teste descrito
mais adiante.

O `openapi_rulesbank` tem um laço de validação por seção com um número máximo de
tentativas. Quando esse limite se esgota e ainda restam regras com erro *semântico*, o
Builder não as descarta: ele as inclui assim mesmo no banco, marcadas com
`validation_passed: false` e com uma `validation_notes` que registra a objeção do
validador ("Force-included at max attempts. Failed: ..."). A intenção original era não
perder informação silenciosamente.

Isso cria um problema para o gerador. Na primeira versão, o Patcher lia
`rules_bank["rules"]` e montava o prompt com cinco campos por regra — tipo, nome, texto,
objeto e valor — e **nenhum** dos campos de qualidade. Uma regra que o validador tinha
rejeitado chegava ao LLM exatamente igual a uma regra aprovada. O modelo não tinha como
distinguir, e o pipeline não tinha nenhum ponto onde a decisão "isso entra ou não no
YAML?" fosse tomada. Tudo entrava.

A primeira ideia foi a mais óbvia: filtrar por `validation_passed`. Foi descartada na
discussão, e por um bom motivo — jogar fora tudo que o validador rejeitou trata o
validador como infalível, e ele não é. A ideia que substituiu essa é a que está
implementada hoje: quando o validador rejeitou uma regra, quem desempata é a avaliação
do **Reflector** sobre ela. O Reflector é o nó do rulesbank que faz a auto-crítica por
regra, atribuindo confiança e sinalizando dúvida; se ele defende a regra, ela merece ser
julgada, não descartada.

O gate ficou assim, em `nodes/patcher.py::_rule_verdict`:

- `validation_passed: true` → verdict `ok`. A regra é autoritativa, nada a decidir.
- rejeitada, mas o Reflector a defende (não sinalizou dúvida, ou pontuou acima do
  limiar `RULE_RESCUE_CONFIDENCE`) → verdict `review`. A regra **entra no prompt**,
  marcada como `DISPUTED`, acompanhada da objeção do validador e do raciocínio do
  Reflector. O LLM do Patcher arbitra com a mesma evidência que um humano teria.
- rejeitada e o Reflector também duvidava (`discard_suggestion`, ou sinalizada *e*
  pontuada abaixo do limiar) → verdict `drop`. Nunca chega ao prompt.

Dois detalhes de implementação que valem registro. O primeiro: o rulesbank não persiste
o `error_type` numa regra força-incluída — ele o dissolve no texto do `validation_notes`.
O gate portanto extrai a objeção do texto após "Failed:", o que funciona mas é frágil;
persistir `error_type` como campo próprio no rulesbank seria mais limpo. O segundo: o
`reflection_confidence` vem `null` em todas as regras dos bancos gerados com
`gpt-5.6-luna`. O gate trata ausência de score como "não pontuado", nunca como zero — se
tratasse como zero, um limiar numérico ingênuo descartaria o banco inteiro. Esse caso
apareceu na prática e teria passado despercebido sem o teste.

O limiar `RULE_RESCUE_CONFIDENCE` mora em `config/settings.py`, com override por
variável de ambiente, seguindo a convenção do projeto de não deixar constante mágica
espalhada pelos nós.

---

## O teste que mostra o gate funcionando

O teste aproveita uma circunstância feliz: existem dois bancos de regras para o mesmo
serviço (PerfMnS, a Performance Threshold Monitoring MnS da TS 28.532), gerados com
poucos minutos de diferença, um com regras rejeitadas e outro sem. Isso permite comparar
o comportamento do gerador com e sem regras disputadas, mantendo todo o resto igual.

- `rules_bank_..._20260818_214526.json` — 17 regras, **todas** validadas.
- `rules_bank_..._20260818_210723.json` — 17 regras, **duas** rejeitadas pelo validador.

O *ground truth* é o `TS28532_PerfMnS.yaml` oficial: um path (`/notificationSink` com
`post`) e quatro schemas (`NotifyThresholdCrossing`, `PerfMetricValue`,
`PerfMetricDirection`, `PerfNotificationTypes`).

A execução foi feita **sem YAML legado** — só regras e spec. Isso é essencial: numa
execução anterior, com o legado Rel-17 como entrada, o Planner concluiu (corretamente,
já que Rel-17 e Rel-18 do PerfMnS são semanticamente idênticos) que bastava manter o
legado, marcou a operação como `keep`, e o Patcher pulou a chamada ao LLM inteira. O
resultado bateu 31 de 32 folhas com o alvo, mas **não media geração nenhuma** — era uma
cópia do legado. Fica o registro como armadilha metodológica: um placar alto pode
significar que o pipeline não fez nada.

As duas regras rejeitadas no banco de 21:07 são, e isto é o mais revelador, **mutuamente
contraditórias**. O validador do rulesbank rejeitou a regra `callback` dizendo *"Discard —
esta seção só define POST /notificationSink; não estabelece um callback anchor. Emita um
callback, se aplicável, a partir da subscription"*, e rejeitou a regra `path_operation`
dizendo *"Não mapeie /notificationSink como path operation. Converta esta notificação em
um callback"*. Ou seja: mandou converter path em callback **e** callback em path, na
mesma seção. Nenhuma das duas podia passar, e ambas foram força-incluídas ao esgotar as
tentativas.

O *ground truth* desempata a favor do `path_operation`: o PerfMnS é um servidor no lado
do consumidor (`servers: {root}`, descrito na spec como *"the open API server ... is
located in the consumer side"*), e `/notificationSink` é um path real.

**Resultado.** A regra `path_operation` (índice 1) foi classificada pelo gate como
`review`, entrou no prompt marcada como `DISPUTED` com objeção e defesa, e o LLM decidiu
a favor dela — produzindo as linhas `/notificationSink:` e `post:` no YAML final, que é
exatamente o que o alvo tem. O gate fez o que se esperava: não confiou cegamente no
validador, mas também não ignorou a objeção; converteu a divergência entre dois agentes
numa decisão informada.

A regra `callback` (índice 0) não entrou — mas, e isto é importante para não superestimar
o resultado, **não foi o gate que a barrou**. Ela nunca chegou lá: o `_rule_group_key` do
Planner não reconhece `rule_type: "callback"` e devolve `None`, então a regra foi para o
balde de "não classificadas" e virou gap. O desfecho foi o desejável por acidente, não
por avaliação de mérito. Uma regra `callback` legítima teria o mesmo destino.

---

## O que o teste revelou sobre o Planner (e que não era o alvo do teste)

O teste com o banco "sujo" acabou expondo um problema mais grave que o das regras
disputadas, e num lugar inesperado. O placar de folhas idênticas ao alvo caiu de 16/32
(banco limpo) para 12/32 (banco com erros), mas a causa não foi o gate.

O log do Planner mostra:

```
Phase C schema=PerfMetricValue        → no op uses it; 1 rule(s) flagged as gaps
Phase C schema=PerfNotificationTypes  → no op uses it; 1 rule(s) flagged as gaps
Phase C schema=PerfMetricDirection    → no op uses it; 1 rule(s) flagged as gaps
rules covered: 13/17; gaps: 7
```

Quatro regras nunca chegaram ao Patcher — a `callback` e três regras de schema. As três
de schema têm `validation_passed: true`: o gate as teria aprovado sem hesitar, mas elas
morreram antes. A Phase C do Planner é uma chamada de LLM que decide quais operações usam
cada schema, e aqui ela concluiu que nenhuma operação usava aqueles três.

A consequência no YAML foi direta: o Patcher recebeu `properties.observedPerfMetricValue:
$ref PerfMetricValue` sem nenhuma regra dizendo o que `PerfMetricValue` é, e preencheu com
`type: object` para não deixar referência quebrada. `PerfMetricDirection` perdeu o
`enum: [UP, DOWN]` e virou um `type: string` vazio. `PerfNotificationTypes` sumiu.

A primeira hipótese foi que a decisão da Phase C "oscilou entre execuções", já que com o
banco limpo ela anexara os mesmos três schemas normalmente. Um teste isolado desmentiu
isso e o diagnóstico correto é bem mais interessante: rodando a mesma Phase C, com a mesma
regra e o mesmo banco, variando **apenas o modelo**, o `gpt-4.1-mini` responde
`attach_to_indices=[0]` e o `gpt-5.6-luna` responde `[]`, de forma consistente. Não é
instabilidade — é um defeito determinístico do prompt que estava mascarado por um modelo
mais permissivo.

O defeito é que a Phase C pergunta "quais operações usam este schema?" mostrando apenas a
lista de operações do plano (`- [0] create POST /notificationSink (rules so far: 4)`) e
nada sobre os schemas que cada operação já carrega. Ora, um tipo raramente é referenciado
pela operação diretamente: `PerfMetricDirection` é alcançado através de
`NotifyThresholdCrossing`, que é o `requestBody` da operação. Sem enxergar essa cadeia, a
resposta honesta para "a operação usa `PerfMetricDirection`?" é "não" — e o luna, sendo
mais rigoroso, respondeu exatamente isso. O modelo antigo acertava por generosidade, não
por ter mais informação.

A correção foi tornar a cadeia visível: `_format_existing_plan` passou a aceitar as regras
e a listar, sob cada operação, os schemas que as regras já anexadas definem (usando o
mesmo `_rule_group_key` que o Planner já emprega para agrupar tudo — nada aí conhece
serviço ou schema específico). O prompt passou a instruir que alcançabilidade em qualquer
profundidade conta, e a avisar que devolver lista vazia **descarta** as regras.

Vale registrar que a correção tornou desnecessário o nó de schemas órfãos que se havia
planejado. A intuição inicial — "existe uma categoria de schema que nenhuma operação
alcança, e ela precisa de uma rota própria até o documento" — estava errada para este
caso: os três schemas nunca foram órfãos, eram alcançáveis e o prompt é que escondia o
caminho. Um nó extra ali seria uma segunda chamada de LLM por documento para consertar o
sintoma de uma pergunta mal formulada. Fica em aberto se algum banco futuro terá um schema
genuinamente inalcançável; se tiver, o nó volta a fazer sentido.

Fica também a lição mais geral: `probable_gaps` não é diagnóstico opcional, é perda
silenciosa de conteúdo. O pipeline seguiu até o fim reportando sucesso com sete regras
perdidas, e nada no relatório final distinguia isso de uma execução íntegra.

---

## O `requestBody` que ninguém pediu — inferência versus rastreabilidade

Este é, até agora, o achado mais importante do projeto para a discussão da dissertação, e
merece ser contado com cuidado porque é sutil.

O YAML oficial (Annex A da TS 28.532 Rel-18) define, no `POST /notificationSink`, um
`requestBody` obrigatório cujo conteúdo `application/json` referencia
`#/components/schemas/NotifyThresholdCrossing`. O banco de regras **não tem nenhuma regra
de `request_body`** — os tipos presentes são apenas `path_operation`, `response` e
`schema_property`, e nenhuma regra sequer menciona a expressão "request body" no texto.
Sabemos por que: no rulesbank, a regra correspondente foi extraída durante o processamento
da seção 562 (attempt 2), foi candidata em todas as tentativas e nunca foi descartada
explicitamente — ela simplesmente evaporou no laço de iterações, sem aparecer nem como
válida nem como falha. Por isso as 17 regras finais estão todas com
`validation_passed: true` e o banco *parece* íntegro: o defeito não é uma regra ruim, é
uma regra ausente, e ausência não aparece em nenhuma contagem.

E ainda assim o gerador produziu o `requestBody` — correto, com o `$ref` certo, batendo com
o Annex A. Nas duas execuções, com o banco limpo e com o banco defeituoso. É comportamento
consistente, não sorte pontual. Verificou-se também que o RAG da spec 3GPP não trouxe
nenhum trecho contendo `requestBody` naquela consulta, então a informação não veio de lá.

A explicação é a convergência de três coisas, nenhuma das quais é uma regra. Primeiro, o
próprio prompt do Patcher descreve o formato de saída dizendo que o objeto de operação
"includes summary, description, parameters, requestBody (when applicable), responses...":
a estrutura foi pedida, restando ao modelo julgar o "when applicable". Segundo, as três
regras de resposta descrevem o resultado de um POST de notificação que retorna
`204 No Content` — um POST assim praticamente exige um corpo de entrada. Terceiro, as nove
regras de schema definem `NotifyThresholdCrossing` por inteiro, e ele é o único schema de
topo que não é enum nem tipo simples, portanto o alvo óbvio do `$ref`. O modelo tinha o
formato, a motivação e o objeto, e completou o padrão.

O incômodo é que isso **viola explicitamente o próprio prompt**, cuja seção de grounding
manda que todo parâmetro, resposta, request body e propriedade de schema seja justificado
por uma regra, e diz literalmente "Do not invent fields". Há uma contradição interna no
prompt: ele descreve `requestBody` como parte do formato esperado e ao mesmo tempo proíbe
emitir o que nenhuma regra pediu. O LLM resolveu a contradição a favor do formato — e
acertou.

Por que isso importa para a tese. A leitura otimista é robustez: o gerador compensou uma
falha do estágio anterior, e o produto final ficou mais próximo do alvo do que o banco de
regras permitiria. A leitura pessimista é que o elemento não tem procedência — nenhuma
regra o justifica, ele não é auditável, e num pipeline cujo argumento central é a
rastreabilidade regra→artefato isso é exatamente o que não deveria acontecer. As duas
leituras são verdadeiras ao mesmo tempo, e é essa tensão que vale discutir.

Vale registrar, no entanto, que a leitura otimista é a mais forte das duas, e que o
enquadramento inicial deste caso como "problema" era pessimista demais. O que o fluxo
demonstrou é **capacidade de inferência sobre partes essenciais ausentes do banco**: com
apenas o formato pedido no prompt, três regras de resposta e nove de schema, o gerador
deduziu que um POST de notificação precisa de corpo, que o corpo é `application/json`, e
que o tipo é o único schema de topo não-enumerado — chegando ao mesmo `$ref` do Annex A.
Não foi acerto casual: repetiu-se nas duas execuções, com bancos diferentes. Isso é uma
propriedade desejável de um pipeline de múltiplos agentes, e é o que separa um gerador de
um preenchedor de template: o banco de regras é incompleto por natureza (nenhuma extração
automática de um documento normativo será exaustiva), e um sistema que produzisse
literalmente só o que as regras dizem geraria documentos inválidos sempre que faltasse uma
peça estrutural. A tensão com a rastreabilidade permanece real, mas ela é o preço de uma
robustez que se quer ter, não um defeito a eliminar.

Há ainda uma consequência metodológica que considero a mais séria: **o gerador mascara
lacunas do banco de regras**. Quem avaliar apenas o YAML final vai encontrar o
`requestBody` no lugar certo e concluir que o banco estava completo. A ausência da regra só
é visível confrontando o banco diretamente com o alvo — que foi como ela apareceu. Isso
significa que a qualidade do rulesbank não pode ser medida pela qualidade do YAML gerado:
são coisas diferentes, e o segundo esconde defeitos do primeiro.

E o risco é assimétrico. Aqui a inferência acertou. Se tivesse errado — escolhido o schema
errado, ou inventado um corpo numa operação que não deve ter nenhum — nada no pipeline
perceberia, porque o Validator do gerador é stub. Um elemento inferido corretamente e um
inferido incorretamente são hoje indistinguíveis no artefato final.

A ideia discutida para lidar com isso, ainda não implementada, é **tornar a inferência
visível em vez de proibi-la**: marcar no documento (ou num relatório paralelo) quais
elementos têm regra de origem e quais foram inferidos, permitindo dizer "destes N
elementos, M são rastreáveis e K foram inferidos". A alternativa — endurecer o prompt para
nunca emitir o que não tem regra — aumentaria a rastreabilidade, mas neste caso produziria
um documento *pior* que o atual, sem o corpo de requisição que o alvo tem. Preferiu-se não
apagar a diferença, e sim medi-la.

---

## Uma assimetria que vale para a dissertação

Investigando por que a regra `path_operation` importava, apareceu um argumento que
generaliza. As regras de `response` do banco têm `openapi_object` igual a
`paths./notificationSink.post.responses` — ou seja, **carregam o path e o método
embutidos na string**. O `_rule_group_key` do Planner extrai isso por regex, e por isso
cada regra de resposta, sozinha, já produz a chave `op:/notificationSink:post`.

A consequência é que descartar a regra `path_operation` não faria o path desaparecer: as
regras de resposta o recriariam. O que se perderia é a *semântica* (a regra
`path_operation` é a única que diz que aquele endpoint **é** a notificação
`notifyThresholdCrossing`, e é dela que sai o `operationId`), a *procedência* (o path
passaria a existir como subproduto de um regex sobre regras que falam de outra coisa), e
o *registro da disputa* (a objeção "isso deveria ser callback" só existe naquela regra).

Disso decorre uma assimetria com consequência prática: descartar uma `path_operation`
**correta** perde semântica mas não quebra o documento; descartar uma `path_operation`
**incorreta** não impede o erro, porque as regras de resposta recriam o path de qualquer
forma. Ou seja, para esse tipo de regra, descartar nunca é uma proteção eficaz — só perde
informação. Manter e marcar como disputada, que é o que o gate faz, é a decisão certa por
construção, e não por sorte neste caso.

---

## Os números depois das correções, e o que eles dizem

Com a Phase C corrigida, a query do RAG de referência derivada das regras, o prompt do
`$ref` e o `gpt-5.6-luna`, os dois bancos foram executados de novo, sem legado. O placar
usado (folhas do YAML idênticas às do alvo) evoluiu assim:

| | banco com erros (21:07) | banco limpo (21:45) |
|---|---|---|
| antes das correções | 12/32 | 16/32 (com `gpt-4.1-mini`) |
| depois | **18/32** | **18/32** |

Os dois **convergiram**. Um banco com duas regras rejeitadas e mutuamente contraditórias
passou a produzir o mesmo resultado de um banco impecável. Isso sugere que, neste caso, o
gargalo estava no gerador e não na extração — e é um argumento de robustez: o pipeline
tolera defeitos no banco de regras, desde que o gate arbitre as disputadas e o Planner não
perca as válidas pelo caminho.

Vale desconfiar do número, no entanto. A métrica achata o documento em folhas e conta prosa
igual a contrato: a `description` de uma resposta pesa tanto quanto um `enum`. Como as
descrições geradas são semanticamente corretas mas com outras palavras, contam como erro.
Removendo `description`, `summary` e `operationId` e comparando só a estrutura, o quadro é
bem melhor: `PerfMetricValue`, `PerfMetricDirection` e `PerfNotificationTypes` saem
**idênticos** ao alvo, as sete propriedades de `NotifyThresholdCrossing` saem idênticas, o
`requestBody` sai idêntico, e o path e o método também. A única diferença estrutural é a
lista `required`, que o gerado tem e o alvo não — e que existe porque a regra [12] a pede,
derivada da tabela do spec que marca aqueles seis campos como mandatórios. Ou seja, nesse
ponto o gerado é *mais* completo que o alvo, não errado.

Das 14 folhas que faltam, sete são `servers`, `externalDocs`, `info.description` e
`info.version` — blocos que nenhuma regra cobre; duas são a diferença `default` versus
`4XX`/`5XX`, em que o gerador seguiu as regras fielmente; e cinco são redação de
`description`/`summary`/`title` mais o `openapi: 3.0.3` contra `3.0.1`. Nenhuma é
propriedade ou tipo errado. Fica a lição de que a métrica serve para comparar execuções
entre si (foi útil para ver 12→18), mas é ruim como medida absoluta de qualidade; uma
métrica melhor separaria contrato, metadata e prosa em três números.

O tempo de ponta a ponta ficou em torno de **22 s** nas duas execuções (21,5 s a 22,7 s),
para uma operação e 17 regras.

---

## Outras mudanças desta rodada

**Estrutura de entradas.** As pastas `data/inputs/legacy/` e `data/inputs/rules/` passaram
a ser organizadas por MnS (`PerfMnS/`, `ProvMnS/`), porque o TS 28.532 define vários
serviços de gerenciamento no mesmo documento e misturá-los foi a origem de um problema
sério no ProvMnS: das 240 regras daquele banco, só 32% eram do serviço-alvo, e o gerador
produziu paths de Fault Supervision (`/alarms`), Streaming (`/connections`) e File Data
Reporting (`/files`) num documento que deveria ter apenas `/{className}={id}`.

**Query do RAG de referência OpenAPI.** Havia um erro conceitual: as duas coleções (a spec
3GPP e a referência OpenAPI) recebiam a *mesma* query, montada com vocabulário 3GPP
("POST /notificationSink — notifyThresholdCrossing"). Isso funciona bem para a primeira,
mas a coleção da referência OpenAPI não contém essas palavras em lugar nenhum — a busca
retornava trechos sobre Callback Object e Example Object, irrelevantes. O Patcher escrevia
`$ref` sem nunca ter recebido a definição do Reference Object. A correção foi derivar a
query da referência a partir das próprias regras: cada regra indica qual construção vai
produzir (`$ref` no valor → Reference Object; `allOf`/`oneOf` → Schema Object composition;
`rule_type: response` → Responses Object), e os nomes dessas construções são exatamente os
títulos das seções do documento de referência. Junto com isso, o `k` da recuperação subiu
de 5 para 10, porque três construções disputando cinco vagas se espremiam — verificado:
com `k=5` a cláusula normativa do Reference Object não chegava, com `k=10` chega.

**O caso do `$ref` com chave irmã.** A primeira geração produziu sete propriedades no
formato `{$ref: ..., description: ...}`. Consultando a referência OpenAPI, a spec é
explícita: o Reference Object *"cannot be extended with additional properties and any
properties added SHALL be ignored"*. Ou seja, a descrição era texto morto. Vale registrar
que a forma conforme de anexar algo a uma referência é envolvê-la em `allOf` (o objeto
externo passa a ser um Schema Object, não um Reference Object) — a própria spec mostra
isso no exemplo `Cat`/`Pet`. O prompt foi corrigido para explicar o *porquê* em vez de só
proibir. Chegou-se a considerar um sanitizador determinístico no Patcher, mas a decisão
foi não corrigir o LLM silenciosamente: o lugar dessa garantia é o Validator estrutural,
quando ele existir.

**Modelo.** O gerador rodava com `gpt-4.1-mini`. A troca para `gpt-5.6-luna` (o mesmo que
gerou os bancos novos) esbarrou numa incompatibilidade de API que vale anotar: o endpoint
`/v1/chat/completions` recusa *function calling* enquanto o raciocínio está ativo, e todos
os nós usam `with_structured_output(method="function_calling")` — necessário porque
`paths` e `components.schemas` têm chaves abertas, que o modo estrito rejeita. Toda
chamada do Patcher falhou com HTTP 400 e o YAML saiu vazio (0/32 folhas), o que à primeira
vista parecia uma regressão de qualidade e não era. A solução provisória foi
`reasoning_effort=none`, adicionado como `REASONING_EFFORT` em `settings.py`; a solução
melhor seria usar o endpoint `/v1/responses`, onde raciocínio e function calling
coexistem, e isso ficou pendente. Com o luna, os `$ref` saíram 9/9 limpos e a chamada do
Patcher caiu para ~2,8 s.

**Tempo de execução.** O pipeline completo para o PerfMnS (1 operação, 17 regras, sem
legado) leva cerca de **21,5 s** de ponta a ponta, incluindo Planner (que faz uma chamada
por grupo de schema) e Patcher. É um caso pequeno; serve como piso de referência, não como
estimativa para o ProvMnS, que tem 33 operações planejadas.

---

## A métrica de comparação, e por que um número só não servia

Durante as execuções o placar usado era "quantas folhas do YAML batem com o alvo", e ele
enganava. Uma execução cujo contrato estava essencialmente exato marcava 18/32, porque a
métrica pesa uma frase escrita à mão igual a um tipo: as descrições geradas diziam a coisa
certa com outras palavras e contavam como erro. O número não distinguia um tipo errado de
um resumo reescrito.

A comparação foi então versionada em `src/openapi_generator/eval/`, separando as folhas em
três grupos. **Contract** — paths, métodos, schemas, tipos, `$ref`, `enum`, `required` — é
o que a API promete, e uma falha ali é defeito real. **Metadata** — `info`, `servers`,
`externalDocs`, `openapi` — descreve o documento e costuma faltar porque nenhuma regra
cobre esses blocos. **Prose** — descrições e resumos — só precisa *significar* o mesmo, e
sua contagem de acerto exato lê-se como pista de similaridade, não como correção. Folhas
de contrato a mais são listadas mas não penalizadas, já que uma regra pode afirmar o que o
alvo deixa implícito (a lista `required` derivada da tabela de atributos mandatórios é o
caso concreto). Há também a checagem de `$ref` com chave irmã, e o CLI
(`python -m openapi_generator.eval gerado.yaml referencia.yaml`) sai com código diferente
de zero quando o contrato está incompleto, de modo a servir de gate.

Aplicada às execuções, a separação revelou o que o número escondia — ver a tabela na seção
seguinte. Fica a lição metodológica para a dissertação: uma métrica agregada sobre um
artefato heterogêneo mede principalmente a sua parte mais volumosa, que aqui era a prosa.

---

## O teste entre modelos, com o mesmo banco e o mesmo pipeline

Com o banco limpo (21:45) e o pipeline já corrigido, as duas execuções variando apenas o
modelo deram:

| | contrato | prosa | tempo |
|---|---|---|---|
| `gpt-4.1-mini` | 10/19 (53%) | 0/8 | 29,1 s |
| `gpt-5.6-luna` | **18/19 (95%)** | 0/8 | **21,6 s** |

Os dois produzem os quatro schemas, os `$ref` todos limpos (9/9), paths e métodos exatos,
e ambos zeram em prosa. A diferença inteira está localizada num único ponto: as nove
folhas que o mini perde estão todas dentro do `allOf[1]` de `NotifyThresholdCrossing`. Ele
emitiu `allOf` com um único membro e pendurou `type` e `properties` ao lado, fora da
composição — o que é OpenAPI válido e um parser resolve de forma parecida, mas achata a
distinção entre "herdo de X e acrescento Y" e "herdo de X, e por acaso também tenho Y
aqui". Cada propriedade, tipo e `$ref` está individualmente correto; o que está errado é a
estrutura. E isso apesar de o prompt mostrar a composição de dois membros literalmente.

O luna ser ~25% mais rápido é contraintuitivo para um modelo maior, e a hipótese é menos
retrabalho de formatação.

Vale registrar o padrão que se repete: onde há verificação determinística — o gate de
regras, a Phase C corrigida, o roteamento por tipo — os dois modelos convergem; onde o
resultado depende de o modelo interpretar bem uma instrução de forma, o modelo importa.
Isso sugere que o caminho para robustez não é escolher um modelo melhor, e sim mover o que
for possível da instrução para a verificação.

Um percalço que vale anotar por ser um falso alarme instrutivo: a primeira tentativa com o
luna produziu um YAML vazio (0/32 na métrica antiga), o que pareceu regressão brutal de
qualidade. Era HTTP 400: o endpoint `/v1/chat/completions` recusa *function calling*
enquanto o raciocínio está ativo, e todos os nós usam `with_structured_output(method=
"function_calling")` — necessário porque `paths` e `components.schemas` têm chaves abertas,
que o modo estrito rejeita. Resolvido com `reasoning_effort=none` (via `REASONING_EFFORT`
em settings); a saída melhor seria o endpoint `/v1/responses`, onde os dois coexistem, e
isso ficou pendente. Lição: uma queda drástica de qualidade merece checar o transporte
antes de culpar o prompt ou o banco.

---

## Dois campos a mais que o alvo não tem — e que são melhoria

Documento analisado: `data/outputs/test_pipeline/PerfMnS_taxonomy_check.yaml`, gerado com
`gpt-5.6-luna` a partir do banco `rules_bank_28532-i00_full_20260818_214526.json`
(17 regras, todas validadas), sem YAML legado — só regras e spec. Comparado contra
`data/inputs/legacy/PerfMnS/rel_18_TS28532_PerfMnS.yaml`.

Ele traz dois elementos ausentes do YAML oficial da 3GPP: um `operationId` na operação e
uma lista `required` dentro do `NotifyThresholdCrossing`. A métrica os classifica como
"folhas de contrato que a referência não tem", e a pergunta natural é se são invenção
indevida. Conferindo contra a especificação OpenAPI 3.0.1, os dois estão montados
corretamente — e um deles representa mais fidelidade ao documento normativo 3GPP do que o
próprio alvo.

**Onde isso está na referência.** A especificação usada é o `openapi_spec_3.0.1.md`,
obtido do repositório oficial da OpenAPI Initiative e mantido em
`openapi_rulesbank/data/references/openapi_reference/`. O `required` aparece na seção
*Schema Object → Properties*, entre as propriedades tomadas diretamente do JSON Schema e
usadas sem alteração, com a forma canônica exemplificada em *Schema Object → Examples →
Simple Model*: um array de strings, irmão de `type` e `properties`, cujos nomes existem
entre as propriedades declaradas. O `operationId` está em *Operation Object → Fixed
Fields*: "Unique string used to identify the operation. The id MUST be unique among all
operations described in the API. Tools and libraries MAY use the operationId to uniquely
identify an operation, therefore, it is RECOMMENDED to follow common programming naming
conventions."

**Por que o modelo sabe disso: o RAG da referência.** Esse documento foi fatiado e
indexado numa coleção Qdrant própria (`openapi_reference`, embeddings
`all-MiniLM-L6-v2`), separada da coleção da spec 3GPP. A cada operação o Patcher faz duas
buscas: uma na spec 3GPP, com vocabulário de domínio ("POST /notificationSink —
notifyThresholdCrossing"), e outra nessa coleção. A segunda busca **não** usa vocabulário
3GPP — essas palavras não existem no documento OpenAPI — mas sim os nomes das construções
que as regras da operação vão produzir, derivados delas por `_openapi_reference_query`.
Para o PerfMnS a consulta sai como *"Responses Object status codes content — Reference
Object $ref — Schema Object composition allOf oneOf anyOf"*, e os dez trechos recuperados
são exatamente as seções que governam o que está para ser escrito. É assim que o texto
normativo do Schema Object e do Operation Object chega ao prompt.

Isso responde à pergunta de *como* o gerador melhora o documento: não é palpite do modelo
sobre OpenAPI, é o modelo lendo a especificação no momento de escrever. O contraste com a
versão anterior é ilustrativo — quando as duas buscas compartilhavam a mesma consulta em
vocabulário 3GPP, a coleção da referência devolvia trechos sobre Callback Object e Example
Object, e o Patcher escrevia `$ref` sem nunca ter recebido a definição do Reference Object.
Corrigida a consulta, a cláusula de exclusividade do `$ref` passou a chegar, e os `$ref`
saíram 9/9 limpos.

**`required` — melhoria com procedência completa.** O gerado segue a forma canônica à
risca: seis strings, todas presentes em `properties`, colocadas dentro do membro
`type: object` do `allOf`. Esse último ponto é onde mais se poderia errar — como `required`
é do JSON Schema, ele se aplica ao objeto em que está, e colocá-lo no nível externo da
composição afirmaria algo sobre os campos herdados do `NotificationHeader`, o que seria
outra coisa.

O mais relevante, porém, é a origem. A tabela 12.3.1.2.4.2.1-1 da TS 28.532 tem uma coluna
**"S"** (Support) marcando cada atributo como `M` (mandatory) ou `O` (optional): seis
atributos próprios são `M`, e apenas `additionalText` é `O`. O rulesbank leu essa coluna e
produziu a regra [12] — *"The mandatory own attributes of NotifyThresholdCrossing are…"* —
listando exatamente os seis; o gerador a traduziu no construto OpenAPI que expressa essa
semântica. A cadeia spec → regra → YAML está completa e auditável.

E o YAML oficial da 3GPP **não expressa a coluna S**: perde, ao traduzir para OpenAPI, uma
informação que o próprio documento normativo carrega. Ou seja, o gerado é aqui mais fiel à
TS 28.532 do que o artefato que usamos como alvo. Isso é interessante para a dissertação
porque inverte a leitura usual de que divergir do alvo é errar: o pipeline, ao cruzar a
tabela normativa com a especificação OpenAPI, recuperou uma informação que a tradução
manual havia descartado.

**`operationId` — conforme, e útil, mas sem lastro em regra.** O campo não é obrigatório,
mas quando presente tem duas exigências, ambas satisfeitas: unicidade no documento, e
nomenclatura no estilo dos exemplos da própria spec (`getPetsById`, `updatePetWithForm`).
O gerado emite `notifyThresholdCrossing`, em lowerCamelCase, derivado do `source_name` das
regras — que é o nome IS da notificação na 3GPP. A diferença em relação ao `required` é a
origem: nenhuma regra menciona `operationId`, ele existe porque o prompt do Patcher manda
produzi-lo. É o mesmo padrão do `requestBody` inferido, e tem valor prático — um gerador de
cliente produz `notifyThresholdCrossing()` em vez de `post_notificationSink()`.

Consequência para a métrica: chamar esses campos de "extra" e listá-los junto de
divergências reais mistura duas coisas. Uma categoria própria — melhorias conformes sobre
o alvo — separaria "o gerador acrescentou algo correto" de "o gerador errou", que hoje
aparecem sob a mesma contagem.

---

## A taxonomia de tipos de regra, e o que estava se perdendo por causa dela

O banco emite **oito** tipos de regra, mas o pipeline só conhecia seis. Os dois ausentes
não falhavam ruidosamente: `_rule_group_key` devolvia `None` para eles, e uma regra que o
roteador não reconhece é descartada do plano antes de qualquer LLM vê-la. Ou seja, não era
uma decisão ruim sobre a regra — era a regra nunca chegar a ser julgada.

O `callback` era o caso com dano concreto. As regras de callback aparecem em duas formas:
algumas com `rule_type: callback`, outras descrevendo a operação *do próprio callback* com
tipos comuns (`path_operation`, `request_body`, `response`) e a cadeia inteira dentro de
`openapi_object`. Nenhuma das duas era parseada, e no banco do ProvMnS isso transformava
doze regras em paths de topo como
`/{className}={id}.callbacks.notifyMOICreation.{request.body#/…}.post` — strings pontuadas
tratadas como URL, que servidor nenhum roteia. Um Callback Object pertence *dentro* da
operação que o registra, então ambas as formas passam a ancorar ali, com o cuidado de que
o método que aparece **depois** de `.callbacks.` é o do callback e não o do registrador.

Descobriu-se também que a taxonomia estava duplicada em quatro lugares e já divergente:
`TargetOperation.source_rule_ids` listava sete tipos omitindo `callback`, e o docstring do
Planner ainda dizia três destinos quando já eram quatro. Passou a viver uma vez só em
`schemas/rule_types.py`, com cada tipo registrando onde aterrissa e como deve ser escrito.

Essa definição alimenta também o prompt do Patcher, que antes descrevia colocação para
apenas três construtos, espalhados em seções separadas, e não dizia **nada** sobre
callbacks — o modelo tinha de inventar uma forma para um construto que ninguém lhe
explicou. A taxonomia completa é injetada, e não só os tipos presentes no banco da vez,
para que a orientação valha para qualquer MnS.

Fica a observação de fundo, que vale para a dissertação: um roteador que devolve `None`
silenciosamente é a mesma classe de defeito que a Phase C descartando schemas alcançáveis.
Nos dois casos o pipeline seguiu até o fim relatando sucesso enquanto perdia conteúdo, e
em nenhum deles o gate de qualidade das regras chegou a opinar. Perda silenciosa parece
ser o modo de falha característico deste tipo de arquitetura, mais do que decisão errada.

---

## Os blocos de nível de documento: `info`, `externalDocs` e `servers`

Faltavam no gerado, e a investigação de onde o YAML oficial os tira acabou sendo mais
instrutiva que a correção. O primeiro impulso foi óbvio e errado: o Anexo A da TS 28.532
traz o YAML de referência **literal**, um por MnS (A.1.1 ProvMnS, A.4.2 PerfMnS, e assim
por diante), com `servers`, `externalDocs` e `info.description` prontos. Usá-lo como fonte
foi descartado de imediato, e a razão vale registrar: o anexo é o resultado publicado
*depois* de alguém escrever o documento, não a fonte normativa de onde ele saiu. Um
pipeline que lesse dali estaria copiando o próprio alvo e o experimento perderia o sentido.
Toda a extração descrita a seguir ignora os anexos deliberadamente.

Ignorado o anexo, os três blocos se separaram em duas naturezas bem diferentes.

**`info` e `externalDocs` — estão na capa.** O número da especificação, a versão, a
release, o assunto e o aviso de copyright aparecem na primeira página, escritos por
extenso. Nenhuma regra cobre isso, e nem deveria: descrevem o documento, não a API. A
primeira implementação foi determinística, casando padrões de tabela Markdown — e
funcionou, extraindo `externalDocs` e o copyright idênticos ao alvo. Foi descartada mesmo
assim, e o motivo é o que interessa: a entrada pode ser PDF ou DOCX, e ainda que a
conversão seja sempre `pandoc -s`, cada formato produz uma capa diferente. DOCX preserva a
estrutura de tabela; PDF vira texto corrido com quebras arbitrárias. Os valores estão
sempre escritos, mas a posição não é previsível — e um parser afinado para um formato
falharia no outro **em silêncio**, devolvendo metadata parcial sem avisar. Uma leitura por
LLM sobre os primeiros 8 KB resolve isso: o modelo lê a página como uma pessoa leria,
ignorando os artefatos de conversão. Custo de uma chamada por documento.

Uma distinção de idioma que ficou explícita nos prompts: `subject` e `copyright` são
**citações** e saem no idioma da página, porque traduzi-las falsificaria o documento; já a
explicação que a LLM escreve sobre o `servers` é texto **novo** e sai sempre em inglês, já
que uma OpenAPI é lida por um público internacional.

**`servers` — é interpretação, não extração.** Aqui a tentativa determinística falhou de
um jeito instrutivo. As cláusulas normativas de URI trazem o template
(`Resource URI: {MnSRoot}/FaultSupervisionMnS/{MnSVersion}/alarms`) e uma tabela definindo
cada variável, e a fronteira entre servidor e path é exatamente a distinção que a tabela
já faz: variável definida **por referência a outra cláusula ou documento** é
infraestrutura — diz onde o serviço mora — enquanto variável explicada em prosa identifica
um recurso. Cortar após a última de infraestrutura funcionou para ProvMnS e FaultMnS.

Falhou no PerfMnS, e não por detalhe de implementação. Aquele serviço não declara URI de
recurso nenhuma: a cláusula 12.3.1.2.3.2.1.2 diz apenas que "the resource URI is provided
by the notification subscription", porque o servidor fica do lado do **consumidor**. Sem
template para casar, o heurístico caiu num fallback e devolveu o prefixo do FaultMnS —
plausível, silencioso e errado. Esse é o modo de falha característico de um parser diante
de um documento que descreve a mesma coisa de outra forma: não erra dizendo "não sei",
erra dizendo algo convincente.

Passou então a ser uma chamada de LLM sobre as cláusulas de URI localizadas por regex
(que continua útil como **coletor**, não como decisor) mais os trechos do RAG 3GPP. O
resultado nos três serviços: ProvMnS e FaultMnS com o prefixo correto e as variáveis de
infraestrutura, e PerfMnS respondendo que a especificação não declara servidor — citando a
prosa sobre o consumidor e descartando explicitamente as URIs dos outros serviços. A
distinção entre "o parser não encontrou" e "a especificação genuinamente não declara"
passou a existir, e é justamente a que um regex não consegue fazer.

Quando não há servidor, entra um Server Object em branco. A primeira versão inventava um
`url: '{server}'` com variável própria e extensões `x-openapi-gen-placeholder: true` — o
que veste uma lacuna de decisão e obriga o leitor a descobrir que a URL não significa nada.
A forma final é `url` vazio, `description` com a mensagem fixa do gerador ("The server
could not be determined from the specification.") e `x-openapi-gen-note` com o raciocínio
da LLM, separado de propósito: o prefixo `x-` sinaliza conteúdo gerado, e o leitor sabe
qual metade é mensagem fixa da ferramenta e qual é a explicação de um modelo.

**Apresentação.** Ao lado disso, três ajustes para o gerado ler como o original. A
proveniência, que estava espalhada em sete chaves `x-` soltas no meio do `info`, virou um
único bloco `x-openapi-generator` no topo, separado por uma linha de comentário do que a
especificação diz que o documento é — a máquina se anuncia primeiro e depois sai da frente.
Os blocos de topo passaram a ser reservados na ordem canônica pelo Loader (os vazios são
descartados na escrita), porque o YAML é gravado sem ordenação e a ordem de inserção é o
que o leitor vê. E os itens de lista passaram a ser indentados sob a chave que os contém,
via dumper próprio: o `safe_dump` os escreve alinhados com o pai, o que dá a impressão de
que `- url:` está no mesmo nível de `servers:`.

Resultado da rodada: contrato em 18/19 (95%), `$ref` 9/9 limpos, `externalDocs` idêntico ao
alvo, ~26 s de ponta a ponta. As duas divergências de metadata que sobram têm a mesma
causa e não são resolvíveis sem escopo por MnS: `title` traz o nome do documento inteiro
("TS 28.532 Generic management services") em vez do serviço, porque a capa nomeia o
documento e a TS 28.532 define seis serviços; e `version` traz 18.0.0 da capa contra o
18.1.0 do alvo, que é versionamento editorial do YAML publicado, não do documento
normativo.

---

## O desenho do Reflector e do Validator no gerador

Os dois nós eram stubs desde o início, e enquanto foram, nada verificava o que o Patcher
produzia: o laço de retry por operação nunca disparava, e um erro de forma como o `$ref`
com chave irmã chegava intacto ao YAML final. Ao especificá-los, ficou claro que a ideia
aqui é diferente da do `openapi_rulesbank`, e a diferença justifica um desenho mais
simples. Lá se julga se uma **regra** pertence ao documento, o que é sempre leitura de
texto normativo; aqui se verifica um **YAML já construído**, e boa parte disso é
verificável sem LLM nenhuma — um `$ref` ou resolve ou não resolve.

O fluxo acordado, em ordem:

1. **Determinístico** — acha os problemas de forma, sem LLM. São candidatos, não
   veredictos: a checagem vê forma, não intenção.

2. **Reflector, primeira chamada** — vai por partes: cada regra, cada operação, cada
   pedaço do documento. Recebe os achados do determinístico como contexto, para não
   gastar a chamada reencontrando o que já se sabe, e procura o que só a leitura pega —
   se o fragmento diz o que a regra queria dizer.

3. **Reflector, segunda chamada** — agora sobre o **documento inteiro** montado pelo
   Patcher, recebendo o resultado do determinístico e o da primeira chamada. Aqui ele
   **revalida todos os problemas** levantados até então, descarta os que não se sustentam,
   e procura o que não se vê olhando um pedaço só. É também nesta chamada que se decide o
   que precisa ser **adicionado** e o que precisa ser **removido** — uma ausência ou um
   excesso raramente é visível dentro de uma parte isolada. Sai daqui a lista conferida.

4. **Validator** — recebe os problemas já conferidos, olha o YAML, e escreve os
   **consertos** para o Patcher. Suas instruções são de três tipos: **alterar**, **remover**
   ou **adicionar**. Ele não repete o que já foi dito nas etapas anteriores; transforma
   observação em ação.

5. **Patcher** — pega o documento gerado anteriormente e vai mudando cada coisa, ou
   adicionando, ou removendo, conforme o Validator disse.

A divisão de responsabilidade é o ponto: **o Reflector analisa e confere, o Validator
instrui**. Quem descreve o problema é quem o notou; quem escreve o conserto é quem
responde pelo retry. Manter as duas coisas separadas evita que a análise já venha
enviesada por uma solução, e é o mesmo princípio de projeto que o rulesbank adotou ao
deixar o refletor *analisar* e o validador *decidir*.

Vale registrar uma implicação sobre o Patcher que decorre disso: ele **regenerava** o
fragmento do zero a cada tentativa, e o fluxo acima pede outra coisa — que parta do
documento anterior e aplique as mudanças pontualmente. É uma diferença de natureza, não
de grau: regenerar arrisca perder o que já estava certo, enquanto editar preserva e
reduz a variação entre tentativas. O `patcher_node` ganhou por isso dois modos — construir
uma operação, ou corrigir o documento montado — e o grafo os separa por uma aresta
condicional, porque um documento corrigido em lugar não tem fragmento para o Assembler
mesclar e volta direto para a revisão.

A topologia mudou junto. O Assembler passou a rodar **logo após o Patcher**, não depois da
revisão: ele mescla e **grava o documento a cada operação**, como o Builder do rulesbank
salva sua bank a cada seção, de modo que uma falha adiante custe as operações que faltam e
não as que já ficaram prontas. Só quando todas estão no documento é que a revisão começa,
e ela lê o que foi efetivamente escrito — não o fragmento que o Patcher devolveu, que o
merge pode ter alterado.

---

## Quando o revisor é o que estraga: três bugs e oito prompts

Esta parte é a mais instrutiva da sessão, e o registro honesto importa mais que o
resultado. Implementados o Reflector e o Validator, o pipeline passou a **piorar** o
documento. O contrato, que saía em 18/19 sem revisão, caiu para 13/19 na primeira
execução com ela, e cada rodada de correção introduzia algo novo: envolveu propriedades em
`allOf` só para lhes anexar `description`, moveu o `required` para fora do membro que o
governa, acrescentou uma propriedade `notificationType` que o `allOf` já herda, removeu o
`additionalText` que tem regra própria, e chegou a mandar apagar o schema
`PerfMetricDirection` inteiro alegando que "nenhuma regra o sustenta" — quando duas regras
o definem.

A resposta natural foi ajustar o prompt, e foi o que fiz **oito vezes**: estreitar o que
conta como problema, exigir evidência, proibir mover construtos válidos, explicar que
`allOf` herda, que ausência não refuta, que referências externas são inverificáveis por
construção. Cada ajuste fechava um tipo de falso positivo e outro aparecia na execução
seguinte. A leitura que eu vinha fazendo — "o modelo trata produzir uma lista como a
tarefa, e uma lista vazia como falha" — era plausível e estava, em boa parte, errada.

Havia **três bugs determinísticos no código que eu mesmo escrevera**, e eles explicam a
maior parte da oscilação:

**1. A correção apagava schemas.** O `_apply_corrections` fazia
`updated["components"] = corrected.components`. O prompt pede o documento inteiro de
volta, mas isso é uma esperança, não uma garantia: quando o modelo devolvia apenas o
schema que o conserto tocou, a atribuição **substituía o bloco** e os outros três
desapareciam. Só a execução com três rodadas de correção foi afetada, o que fez o problema
parecer intermitente e ligado ao prompt. A correção é mesclar chave a chave e só remover o
que um conserto `remove` nomeia explicitamente.

**2. O relatório do modelo vazava para o documento.** O `PatcherCorrectedDocument` tem
`applied` e `skipped` — a prestação de contas do modelo sobre o próprio trabalho. A saída
estruturada convida a aninhá-los dentro dos blocos devolvidos, e o merge os tratava como
conteúdo: um `applied:` com caminhos pontilhados apareceu **dentro de
`components`** no YAML publicado. São descartados agora, onde quer que surjam.

**3. O recorte por operação contava os schemas errado.** Este é o mais interessante. Na
etapa 1 o Reflector revisa uma operação por vez, com o pedaço do documento que ela alcança;
depois, os schemas que nenhuma operação alcançou passam por uma revisão à parte. O conjunto
`covered` era montado com uma regex sobre o YAML do recorte — `^  (\w+):` — que casa a
chave `schemas`, indentada com dois espaços, e **não** os nomes dos schemas, indentados com
quatro. Resultado: `covered = {"schemas"}`, e os três schemas alcançáveis eram considerados
órfãos e **revisados uma segunda vez, fora do contexto da operação e sem as regras em
foco**. Era exatamente ali que nasciam as queixas contra `PerfMetricDirection` e
`PerfNotificationTypes`: vistos soltos, sem a operação que os usa, pareciam injustificados.
A travessia de `$ref` que o recorte já fazia passou a ser uma função própria, usada tanto
para montar o recorte quanto para saber o que ele cobriu.

Com os três corrigidos, o ciclo passou a convergir na primeira passagem: o Reflector
levanta um candidato, a segunda chamada o descarta, o Validator não emite conserto, e o
documento sai em 18/19 — o mesmo que o Patcher produzia sozinho, agora verificado.

Três lições que valem para a dissertação. A primeira é que **num pipeline de agentes, um
defeito de código se disfarça de defeito de prompt**: o comportamento é probabilístico por
natureza, então a oscilação parece vir do modelo, e a tentação de reescrever a instrução é
imediata. Oito rodadas de ajuste de texto foram gastas antes de eu olhar o código, e só
olhei porque foi pedido que verificasse os recortes antes de rodar de novo. A segunda é
que **verificar a estrutura intermediária é mais barato que interpretar a saída final**:
os três bugs apareceram em minutos assim que se checou o que cada etapa recebia — se cada
recorte fechava referencialmente, se a soma dos recortes cobria o documento, se nada era
revisado duas vezes. A terceira é sobre o dano assimétrico de uma etapa de revisão: um
gerador que erra produz um documento ruim, mas um revisor que erra **estraga um documento
bom**, e é isso que faz dele um componente perigoso de acrescentar. Vale exigir dele
evidência citável antes de agir — foi o que finalmente estabilizou o comportamento.

Uma última observação metodológica: quase todo defeito que o revisor tentou consertar era
falso positivo, e em nenhuma execução desta sessão ele encontrou um problema real no
documento. Isso não prova que a revisão seja inútil — prova que ela não tem o que fazer
num caso limpo, com uma operação e um banco de regras sem defeitos. O teste que faltava, e
que fica pendente, é o ProvMnS: 34 operações, 240 regras, defeitos concretos. É lá que se
saberá se a revisão agrega ou apenas encarece.

---

## O ProvMnS em escala: a Phase C, e o que ela estava escondendo

O teste que faltava — anotado na seção anterior como "o que se saberá no ProvMnS" —
finalmente rodou. E o resultado é interessante menos pelo ganho do que pelo que o ganho
descobriu.

O ponto de partida foi o run de 15/set contra o banco i20 (122 regras): **32/191 no
contrato, 17%**. Contra os 95% do PerfMnS, a diferença não era de qualidade do banco —
verificou-se que ele define exatamente os 16 schemas que o alvo tem, e que o roteamento
entrega todas as 122 regras. A perda estava na Phase C do Planner, que pergunta a um LLM
quais operações usam cada schema e tratava "nenhuma operação usa" como motivo para
**descartar a regra**. Com 4 operações e 16 schemas, a cadeia operação→schema→schema
ficou longa demais e 49 regras caíram.

A correção é de uma linha de lógica e cabe numa frase: uma regra que define um schema já
é a autoridade de que o schema pertence ao documento. Qual operação o referencia é outra
pergunta, e responder "nenhuma" não autoriza jogar a definição fora — `components.schemas`
é irmão de `paths`, não apêndice dele, e uma spec pode declarar um tipo que nenhuma
operação usa. Um schema não reclamado passa a ser anexado à primeira operação, que apenas
o carrega.

  |                          | 15/set  | 19/set  |
  |--------------------------|---------|---------|
  | contrato                 | 32/191 (17%) | **87/191 (46%)** |
  | regras cobertas          | 97/122 (49 gaps) | **121/122 (1 gap)** |
  | schemas do banco no doc  | 5/16    | **16/16** |
  | `$ref` quebrados         | 16      | **0**   |
  | `components` dentro de `paths` | sim | **não** |
  | custo / tempo            | US$ 0,166 / 537s | US$ 0,143 / 358s |

A hipótese de que um defeito dominante gera vários sintomas distintos se confirmou em
parte, e a parte que **não** se confirmou é a mais instrutiva. Dos três problemas que eu
esperava ver cair junto:

- o `$ref` quebrado zerou, mas por duas vias — só uma era conserto. Os tipos importados
  saíram do contador porque ganharam definição local, não porque foram resolvidos;
- as propriedades sem tipo: a instância registrada sumiu e **o total subiu de 3 para 5**;
- o `components` aninhado não ocorreu, mas **nada foi corrigido** — a guarda no Assembler
  segue não implementada, e uma execução limpa não é prova de eliminação.

A lição é sobre o instrumento, não sobre o pipeline: **os três foram avaliados por
contadores que não distinguem a causa**. Um contador de `$ref` quebrados dá verde tanto
para "a referência foi resolvida" quanto para "o alvo foi inventado"; um contador de
instâncias fecha um caso enquanto o total piora; e a ausência de um erro de modelo numa
execução não é sinal nenhum. Declarei os três resolvidos antes de olhar para isso, e tive
de reabrir dois. É a mesma armadilha que o `RASTREIO` do rulesbank registra três vezes —
suspeitar do instrumento antes de comemorar o fenômeno — e ela não se evita sabendo dela,
só conferindo.

O ganho de P1 é real e não depende de nenhum desses contadores: 17% → 46% no contrato é
medido contra o YAML alvo, item a item.

### O que o conserto revelou, e que é pior de ver

Os `$ref` quebrados zeraram, mas **não só pela via prevista**. Os schemas que o banco
define voltaram — isso era o esperado. Os doze tipos *importados* (`ErrorResponse`,
`Uri`, `DateTime`, `Filter`, `SpecificProblem`…), que o banco referencia e deliberadamente
não define porque pertencem a outro documento, resolveram de outra maneira: o Patcher os
**materializou localmente**, inventando uma definição para cada um. O documento passou a
ter 28 schemas onde o alvo tem 16.

Isso é tecnicamente válido — nenhuma referência aponta para o vazio — e semanticamente
errado: um tipo importado com definição local é uma cópia que vai divergir da original na
próxima release. E a troca é ruim do ponto de vista de diagnóstico: antes o defeito
gritava (`$ref` apontando para nada), agora ele é silencioso (um schema a mais, plausível,
no meio de 28). Registrado como P7 no `PROBLEMS.md`, com a ressalva de que o conserto
completo depende de o rulesbank preencher o campo `file` das referências — medi e ele vem
vazio em 48 das 57.

### O laço de correção passa a ser o defeito dominante

Com a Phase C corrigida, o que sobrou mudou de natureza. Duas regressões, e as duas do
laço Reflector→Validator→Patcher:

O **PUT desapareceu do documento**, e com ele os cinco callbacks — o alvo tem
`notifyMOICreation`, `notifyMOIDeletion`, `notifyMOIAttributeValueChanges`, `notifyEvent`
e `notifyMOIChanges`; o gerado tem zero. O log é inequívoco quanto a ele ter existido: às
16:17:02 o Assembler registra `merged put /{className}={id}`. O que veio depois foram três
rodadas de correção, e na rodada 2 o Validator pediu exatamente **um `remove`**.

E o laço **não convergiu**: terminou com `3 fix(es) outstanding (reached 3 correction
rounds)`, tendo aplicado 0 de 2 fixes na rodada 3. Está girando sobre algo que não
consegue resolver.

Isso obriga a reposicionar o diagnóstico anterior sobre a revisão. Eu havia registrado que
ela "não viu nada" — falso. Ela viu bastante e pediu 17 consertos. O problema é outro, e
é mais grave: **um `remove` equivocado custa uma operação inteira com seus callbacks**, e
esse custo supera tudo o que ela consertou de bom. Confirma-se a assimetria já anotada na
sessão anterior, agora com número: um gerador que erra produz documento ruim; um revisor
que erra estraga documento bom. A diferença é que agora o revisor tem poder de remoção.

---

## O que cada nó vê, e o preço de esconder

A sessão de 20/set começou com uma pergunta do usuário sobre o cabeçalho do documento e
terminou reescrevendo como três nós conversam. O fio condutor apareceu tarde, e vale
registrá-lo porque explica defeitos que eu vinha tratando como independentes: **em cada
caso, a informação existia e era retida antes de chegar a quem precisava dela.**

  O Patcher recebia uma lista de nomes de schemas — `"Resource, Scope, …"` — e nada da
  estrutura do documento em que escrevia. Cada chamada, sem saber o que a anterior havia
  feito, reescrevia os parâmetros do path dentro da própria operação: três cópias dos
  mesmos sete parâmetros, deslizando os índices e estragando a comparação.

  O Reflector recebia o documento truncado em 24 000 caracteres (o documento tinha
  26 756) e fatias montadas pelo plano. Os últimos 10% nunca eram revisados, em silêncio;
  e nada que não fosse uma operação planejada — um `components` aninhado, um método solto
  sob `paths` — chegava à revisão. Eu vinha escrevendo que "o revisor não viu o
  problema"; a verdade é que ele não podia ver.

  A chamada de correção recebia o documento inteiro e tinha de **devolvê-lo inteiro**,
  reescrito, para aplicar sete consertos pontuais.

Medir o custo foi o que decidiu a questão. O prompt do Patcher já usava ~10k tokens por
chamada; o documento inteiro custa ~6,7k e a estrutura relevante, 884. Estávamos
economizando menos de mil tokens de contexto e pagando com um defeito estrutural.

### A reescrita que ninguém queria

O caso da correção é o mais instrutivo, porque a intenção estava escrita no código e a
implementação fazia o contrário. O comentário dizia "o documento é editado, não gerado de
novo"; o schema pedia *"the complete `paths` block"* e *"the complete `components`
block"*.

Boa parte das defesas espalhadas pelo Patcher existia para conter essa reescrita: mesclar
chave a chave em vez de trocar blocos, tirar `applied`/`skipped` de dentro do YAML,
recusar remoções que ninguém pediu. Cada uma foi um bug caro na sua vez. Nenhuma atacava
a causa.

E o desenho quebrou justamente quando o pipeline melhorou. Com os schemas de volta (P1) o
documento cresceu, os ~4 900 tokens de saída passaram dos 60 segundos de timeout, três
tentativas falharam, `with_structured_output` devolveu `None` em vez de lançar, e
`corrected.paths` derrubou a execução inteira. Um defeito que piora à medida que o
trabalho dá certo é o pior tipo de defeito para se ter.

O conserto separou três coisas que estavam confundidas — **recebe** o documento inteiro
como contexto, **devolve** só os blocos que mudou, **aplica** alterando só esses blocos —
e o efeito foi imediato: a rodada de correção caiu de 5 minutos (timeout) para 2 e 7
segundos, a execução de US$ 0,17/476 s para US$ 0,096/234 s, e **o laço convergiu sozinho
pela primeira vez**, terminando em `Validator → nothing to fix` em vez de esgotar as
rodadas.

### Um número pior numa execução melhor

O contrato caiu de 46% para 42% na execução mais saudável até hoje — sem `$ref` quebrado,
sem corrupção estrutural, com o laço convergindo. As 28 folhas perdidas estão medidas:

  18 são o posicionamento dos parâmetros. O banco endereça ao path cinco parâmetros cujo
  próprio `rule_text` diz "The HTTP GET operation supports…". O texto está certo e o
  mapeamento errado — defeito do rulesbank, registrado como R1 — e o generator está
  fazendo o correto ao escrever onde a regra endereça. "Consertar" aqui exigiria saber que
  estes cinco pertencem ao GET, que é conhecimento de uma MnS específica.

  10 são o `NotifyEvent`, que saiu como `{type: object}` numa chamada que gerou 17 schemas
  de uma vez (contra 13 antes). Não diagnosticado; registrado como R2.

Vale como advertência metodológica, na mesma linha da nota de 19/set sobre contadores: a
saúde estrutural de um documento e a sua proximidade do alvo são medidas diferentes, e
podem andar em sentidos opostos numa mesma execução. Tratar o contrato como *a* métrica
teria levado a desfazer três consertos bons.

### O anexo que entrava pela porta dos fundos

Um achado lateral, e sério. `_normative_text` cortava os anexos na **última** ocorrência
de "Annex" — mas o sumário lista todos os anexos antes do corpo, e o documento tem A, B e
C. O corte caía no Anexo C, deixando A e B dentro do que o código chamava de texto
normativo. O Anexo A é o YAML alvo.

Ou seja: 610 mil caracteres contendo a própria resposta que o pipeline existe para
derivar estavam disponíveis para a dedução dos `servers` e para qualquer busca sobre o
documento. Não há evidência de que o resultado tenha vindo de lá, mas a garantia que o
código anunciava não existia.

O conserto foi aplicar a redução uma única vez, na leitura do documento, cortando o
sumário primeiro e os anexos no primeiro cabeçalho restante. Ao fazê-lo introduzi uma
regressão imediata e didática: passei a alimentar com o texto reduzido a chamada que lê a
**capa**, que fica acima do sumário. O documento saiu sem versão, sem copyright e sem
`externalDocs`. Duas leituras diferentes precisavam de dois textos diferentes, e tratá-las
como uma só custou uma execução.

---

## Seis divergências com o rulesbank, e o que elas revelam sobre contratos implícitos

O gerador e o rulesbank trocam regras por um contrato que nunca foi escrito em lugar
nenhum: o rulesbank valida o que emite, o gerador documenta o que espera, e ninguém
compara os dois. Levantadas as divergências uma a uma, apareceram seis. Nenhuma estava
quebrando o pipeline — e é justamente isso que as torna interessantes.

**Métodos HTTP.** O gerador reconhecia sete (`get, put, post, delete, patch, head,
options`), o rulesbank valida cinco e rejeita o resto. A lista do gerador vinha do commit
que criou o pipeline, em maio, antes de existir um banco com que concordar, e nunca foi
revista. Nada quebrava, porque os dois extras não podiam chegar — mas dois dos lugares
que guardavam a lista são schemas de **saída estruturada**, onde um `Literal` diz ao
modelo o que ele pode devolver. Oferecido um método que o banco nunca emite, o modelo
acaba devolvendo um, e a operação que ele nomeia não tem regra por trás. A lista passou a
viver uma vez só, em `schemas/rule_types.py`, ao lado da taxonomia — é o mesmo contrato.
Dois regex no Planner soletravam os métodos à mão em vez de ler a constante, então
estreitar só a constante teria deixado os dois ainda aceitando sete; esse é o tipo de
resíduo que faz um conserto parecer aplicado sem estar.

**Keywords de schema e `request_body`.** O guia de tipos listava cinco keywords onde o
banco valida sete: uma regra sobre `items` ou `additionalProperties` passa na validação e
chega ao gerador sem nada dito sobre a forma que pede. E para `request_body` o guia dizia
apenas que o campo "nomeia a parte", enquanto o banco há tempos exige que seja exatamente
`content`. Ao corrigir, caí numa armadilha que vale registrar: escrevi primeiro no campo
`address` do `RuleTypeSpec`, e **só `destination` e `guidance` são interpolados no
prompt**. O conserto ficou invisível para o modelo a que se destinava, e só apareceu
porque a verificação testou o texto gerado em vez do código.

**O nível dos parâmetros.** Esta é a única com consequência real no documento, e a que
mais ensinou. O guia dizia, para `path_parameter` e `query_parameter` com as mesmas
palavras, que ambos vão em `paths.<path>.parameters`, "applies to every method". Os seis
YAMLs oficiais contradizem: em nenhum deles um query param aparece no path item. No
ProvMnS os cinco (`scope`, `filter`, `attributes`, `fields`, `dataNodeSelector`) existem
só dentro do `get`; `put`, `patch` e `delete` não têm nenhum. Oferecidos no nível do path,
seriam anunciados nos quatro.

A primeira tentativa de regra foi "path param no path item, query param na operação" — e
ela estava errada por generalizar o ProvMnS. Conferindo os seis YAMLs: ProvMnS declara
`className` e `id` uma vez no path item, mas FaultMnS, FileDataReportingMnS e
StreamingDataMnS não usam o path item para nada, pondo todos os parâmetros dentro das
operações. O contraexemplo decisivo é o `/connections/{connectionId}/streams` do
StreamingDataMnS: **três métodos**, e `connectionId` repetido em cada um em vez de
declarado uma vez acima. Ou seja, nem "vários métodos → path item" se sustenta. OpenAPI
permite os dois níveis e não prefere nenhum, e os serviços discordam entre si: não há um
"certo" a descobrir no alvo, só duas formas legítimas.

A regra que ficou não tenta escolher por eles. **O endereço da regra decide**: nomeando um
método, o parâmetro pertence àquela operação; nomeando só o path, ao path item, onde uma
declaração serve a todos. Vale igualmente para os dois tipos, não menciona serviço algum,
e acompanha a fonte — o banco escreve o endereço a partir da cláusula de onde extraiu o
parâmetro, então a colocação segue o documento normativo em vez de um estilo de casa. Um
query param sai na operação não por uma regra sobre query params, mas porque o contrato
com o banco faz seu endereço carregar o método.

**As duas que não eram do gerador.** As regras de dentro dos callbacks divergem entre
bancos, não entre repositórios: o de abril usa `path_operation` dentro do callback, o de
setembro usa `callback` com `request_body` e `response` — e é este que o rulesbank valida
hoje. O endereço do callback já está alinhado; o gerador apenas tolera também a forma
antiga, o que é folga, não conflito.

Fica a observação de fundo, que generaliza para além destes dois repositórios: **um
contrato que ninguém verifica deriva em silêncio**. Quatro das seis divergências tinham o
rulesbank certo e o gerador desatualizado, nenhuma causava erro visível, e todas só
apareceram quando os dois lados foram lidos lado a lado. O caso dos `Literal` é o mais
instrutivo — uma divergência inofensiva no código vira um convite ao modelo quando o mesmo
valor aparece num schema de saída estruturada.

E uma lacuna que a varredura revelou sem resolver: o StreamingDataMnS declara parâmetros
`header`, e nenhum dos oito tipos de regra cobre esse caso.

---

## O que ainda falta (para não perder de vista)

O `Reflector` e o `Validator` do gerador são **stubs** — devolvem lista de erros vazia e
o fragmento intocado. Isso significa que o laço de retry por operação nunca dispara e que
nada verifica o que o Patcher produziu. É a lacuna mais séria do pipeline hoje: o erro do
`$ref` com chave irmã, por exemplo, é exatamente o que uma verificação estrutural pegaria.

Faltam também os blocos de nível de documento — `info.description`, `externalDocs`,
`servers` — que nenhum banco de regras cobre (os destinos presentes são apenas `paths.*` e
`components/schemas/*`). Curiosamente, essa informação **existe** na spec: o anexo da
TS 28.532 traz o YAML de referência literal, com `servers`, `externalDocs` e tudo mais.
O Loader já parseia as 696 seções do documento e as guarda em `parsed_spec_sections`, mas
nenhum nó as consome — o Planner inclusive documenta o campo como "unused". Há aí uma
decisão de arquitetura a tomar e que vale explicitar na dissertação: um pipeline
estritamente *bank-driven* e um pipeline *bank + spec fallback* são desenhos diferentes,
com propriedades diferentes de rastreabilidade. Hoje é o primeiro, por omissão mais do que
por escolha deliberada.

Menores, mas anotados para não se perderem: o campo `references` do `openapi_mapping` é
uma lista estruturada de `{file, schema_name}` que o rulesbank preenche justamente para o
consumidor não ter de parsear `openapi_value` atrás de `$ref` — e o gerador o ignora,
lendo a string. A divergência `4XX`/`5XX` contra `default` é fidelidade às regras e não
erro, mas convém decidir se o gerador deve normalizar. E a marcação de proveniência
discutida na seção do `requestBody` — dizer quais elementos vieram de regra e quais foram
inferidos — continua por fazer; ela é o que permitiria medir a inferência em vez de
apenas constatá-la.

**Nada foi medido desde 20/09.** A última geração em disco é das 19:52 daquele dia, e os
três consertos que vieram depois — a revisão enxergando o documento inteiro, o Planner
deixando de descartar schemas, o Patcher editando em vez de reescrever — foram committados
às 20:15 sem nunca terem sido executados. Somam-se a eles os quatro commits de 01/10 sobre
as divergências. Os números que a mensagem do commit `98d0fdc` cita (rodada de correção de
5 min para 2 s, laço convergindo sozinho, US$ 0,17 para US$ 0,096) vieram de execuções
feitas durante aquela sessão, antes do commit; não há execução que meça o estado atual do
código.

Do lado do rulesbank, a mudança do `query_parameter` passou a exigir o método no endereço,
mas **os bancos existentes não o têm**. Enquanto não forem regerados, essas regras caem no
caminho antigo e o comportamento é o de hoje — nada quebra, e nada melhora. Vale decidir se
a regeração do ProvMnS entra na próxima rodada ou se espera.

Falta ainda um tipo de regra para parâmetros `header`, que o StreamingDataMnS usa e que a
taxonomia dos oito tipos não cobre.

## 08/nov/2026 — o que veio do rulesbank e falta conferir aqui

O corte do documento passou a ser o `split_sections` do `qdrant_3gpp_rag` (commit `b2afeb7`), o mesmo do
rulesbank e do corpus: na i20 entram os 7 títulos sem estilo e os de nível 1, e o texto deixa de levar o `#`
solto. Não foi rodado aqui depois disso.

Do lado do banco, seis mudanças mudam o que o gerador recebe; estão em `PROBLEMS.md`, P11–P16, para conferir
com o próximo banco da ProvMnS: `style`/`explode` no valor do `query_parameter`; o mapa do `Resource` como
`additionalProperties`; o `required` só com o que é sempre presente; o corpo de erro sem código em `default`;
a chave do callback pelo campo `notificationRecipientAddress`; e o campo novo `metadata.unresolved_missing`.

## 10/nov/2026 — o código lido contra os documentos, e o banco que mudou por baixo

Desde 20/09 nada foi executado aqui. Em vez de rodar, li o código inteiro contra o
`PROBLEMS.md` e este caderno, e depois contra o que o rulesbank decidiu desde então. As
duas leituras deram resultados de natureza diferente.

**O que o código mostra.** O P10 estava como "não diagnosticado", e a causa está à
vista: o filtro do relatório do modelo só olha o primeiro nível do bloco devolvido, e
nenhum merge confere a forma do que entra. O P4 foi fechado em 20/set pelo prompt, não
por código. Uma execução limpa não provava que o caminho estava fechado; a nota de 19/set
sobre contadores já avisava isso, e a regressão de 19:41 confirmou. Dois achados repetem
consertos registrados como feitos: o Validator ainda trunca o documento em 24 mil
caracteres, como o Reflector truncava, e a proteção contra a resposta estruturada `None`
só existe na chamada onde o erro apareceu. É o padrão que já se viu com a lista de
métodos HTTP em 01/out: o conserto vai para o lugar onde o defeito apareceu, não para
todo lugar que tem a mesma forma. Há ainda dois defeitos que só aparecem fora da ProvMnS
(paths casados por substring, chave de callback com ponto) e uma terceira forma de perda
silenciosa: o `probable_gaps` do Planner é descartado pelo LangGraph, porque a chave não
está declarada no estado. Registrados como P10 (causa) e P17–P25.

**O que o rulesbank mudou.** A errata de 07/nov, a cascata de nome de arquivo de 19/out
e os consertos de 08/nov resolveram do lado do banco parte do que este caderno tratava
como limite do gerador. O R1 está resolvido: os query params vêm endereçados à operação.
O P7 encolheu: o banco de 09/nov traz o `$ref` externo pronto para os tipos comuns, e os
que faltam ele **declara** em `rules_never_completed`. Esse campo é a informação negativa
que o P7 pedia. A fonte do P9 sumiu, e o 4XX/5XX deixou de ser "convenção" e virou um
critério por operação (D.10). Em troca, o banco novo traz defeitos próprios que vão
aparecer no YAML (R3). O mais enganoso é o N.35, parâmetros de path repetidos no DELETE:
vai parecer a volta de um defeito daqui já resolvido, e a origem é a regra.

A lição é a da seção de 01/out, vista de outro ângulo: o contrato entre os dois
repositórios muda dos dois lados, e um diagnóstico daqui envelhece quando o banco muda.
Antes do próximo run, o `PROBLEMS.md` foi alinhado ao `04_Problems_ProvMnS.txt` de lá,
para que cada defeito do YAML seja atribuído ao lado certo.

## 16/nov/2026 — a D.10 durou três dias

Em 10/nov registrei aqui que o 4XX/5XX tinha deixado de ser "convenção" e virado um
critério por operação (D.10), em que um dos lados ficava errado quando a operação tinha os
três. Em 12/nov o critério caiu nos dois repositórios. O rulesbank decidiu que não é
defeito do banco (N.37): a spec escreve o erro de cada método duas vezes — sem código na
tabela de mapeamento, com `4xx/5xx` na tabela do método — e o banco gera as três regras
para o usuário conhecer tudo o que ela diz. O analysis passou a tratar a coexistência como
preferência do usuário (A.7): o `default` é julgado como qualquer regra, os ranges contam
como "extra, descartável" fora do placar, e o juiz recomenda uma forma. A escolha passa
para quem gera o YAML, ou seja, para este repositório, e fica a decidir.

A mesma rodada do rulesbank (13/nov) tirou das definições de regra os nomes da TS 28.532
e o conteúdo do YAML oficial. Os exemplos davam a resposta ao modelo num run da 28.532,
e não ajudaram nem assim: o N.8 saiu errado com eles. Aqui há sete exemplos desse tipo,
registrados como P26.

Fica também uma decisão de método: a medida oficial do generator passa a ser o
`openapi_analysis` (camadas 1 a 3), e o `eval/comparison.py` fica como conferência rápida.
E o próximo run espera o banco seguinte, porque o de 09/nov tem defeitos que o rulesbank
já consertou.

## 24/nov/2026 — os exemplos voltam, e a escolha das respostas de erro vem para cá

**O P26 foi um erro, e o rulesbank mostrou por quê.** Em 16/nov tirei dos prompts daqui os
nomes da TS 28.532, seguindo a decisão de 13/nov do rulesbank. Lá, a mesma retirada foi
desfeita em 17/nov: o run de 16/nov regrediu em três pontos que batem exatamente com o
que saiu. O path ganhou a variável do servidor, o `Resource` ganhou `attributes` no
`required` e a chave do callback voltou ao nome do placeholder. As notas não eram
registro de onde a convenção foi vista: eram exemplos resolvidos de regras gerais, e os
valores vinham de normas (TS 32.158, TS 28.622) ou do próprio texto da spec. O argumento
de que o exemplo "dá a resposta ao LLM" só valeria para um valor que é escolha do autor
do YAML e que nenhum texto diz, e nenhum dos sete daqui é assim. Generalização se mede
rodando outra MnS, não empobrecendo os prompts. O critério que fica, lá e aqui: o exemplo
de uma regra geral fica. Antes de desfazer, o P26 foi reescrito com a tabela das sete
trocas e de onde vem cada valor. Depois, as sete voltaram sem alteração e o teste que
impunha o critério antigo saiu.

A lição é a de 10/nov, vista de novo: uma decisão daqui que se apoia numa decisão do
banco envelhece quando o banco a revê, e o PROBLEMS citava como motivo uma decisão que já
não existia.

**`default` × `4XX`/`5XX` (P27).** A escolha que o N.37 deixou para quem gera o YAML foi
decidida: o generator segue a convenção do analysis (A.7) e escreve, em cada caso, o item
que conta como certo. Com as três respostas, fica o `default`. Com `default` e um range, fica
o `default`. Com os dois ranges iguais e sem `default`, ficam os ranges. Um range sozinho fica
como o banco trouxe, porque apagá-lo deixaria a operação sem resposta de erro e trocá-lo por
`default` mudaria o código que o banco declarou. O resto fica como o banco escreveu. A
seleção é determinística e registrada no documento. No banco de 18/nov, isso deixa os
quatro métodos com `default` e os cinco callbacks com `4XX` + `5XX`.

Ao escrever o código, a linha "`4XX` + `5XX` com o mesmo valor" se mostrou irrelevante para
a escolha: sem `default`, o gerador escreve os ranges com valor igual ou diferente, e a
diferença só existe na contagem do analysis. A seleção ficou mais simples do que a tabela:
só tira ranges de uma operação que tem `default`, e nunca mexe numa operação com código
repetido ou com outro range. A regra tirada não entra em nenhuma lista de candidatas do
Planner, então nem o Patcher a escreve nem o Reflector a cobra; e fica numa entrada própria
do `x-ai-generation`, separada das `unplaced-rules`, porque é escolha e não perda.

**A errata (P28).** A convenção vale a não ser que o usuário diga outra coisa, e o
generator não tinha onde ouvir isso. Vai ter uma errata própria, nos moldes do `--aux` do
rulesbank, com dois avisos de lá. Uma chamada de LLM que distribua as entradas da errata é
uma decisão nova que falha sem aviso, e foi descartada lá. E uma errata lida em todos os
prompts aplica uma correção onde não devia (N.38b: renomeações de tipo aplicadas a nomes
de notificação). Por isso a errata do rulesbank não vem para cá. Ficam a decidir: como a
errata muda uma tabela determinística, a precedência e o alcance.

**O `oneOf` (P29).** O rulesbank convencionou em 18/nov como escrever uma composição, e o
banco de 18/nov já traz o `Resource` com `oneOf` e `anyOf` e os 19 `$ref`. O que o R3 e o
"Não são defeitos" tratavam como lacuna do banco agora chega como regra, e o defeito muda
de lado: o Patcher só sabe montar o `allOf`.

**O plano.** A ordem e o como de cada passo ficam num documento novo, `PLANO.md`: desfazer
o P26, a tabela, a errata, o `oneOf`, e depois medir a ProvMnS com o banco de 18/nov pelo
analysis. A PerfMnS espera o run de lá.

## 24/nov/2026 (continuação) — a errata é lida por LLM, e os problemas antigos eram daqui

**A errata.** Propus que a escolha das respostas de erro viesse de uma seção de formato
fixo, lida pelo código, para manter a seleção determinística. O usuário recusou pelo motivo
que mais pesa na prática: quem escreve a errata é uma pessoa, e errar o formato é a falha
mais fácil de acontecer. Um formato que o código não reconhece faz a instrução sumir sem
aviso, e isso é pior que um LLM interpretando mal, porque o LLM ao menos lê o texto. A
errata passa a ser lida por LLM, como no rulesbank, e por **todos** os nós que usam LLM. O
alcance parcial já foi testado lá e falhou: o nó que não vê a errata corrige de volta o que
veio dela. Cada prompt ganha uma versão com errata, montada pelo código a partir do prompt
de hoje e de um bloco comum, para que um conserto num prompt não precise ser repetido numa
cópia. A tabela das respostas de erro continua valendo quando a errata cala. Com errata, as
regras postas de lado deixam de ser apagadas e vão ao Patcher, que as escreve se a errata
pedir.

**Precedência e validade.** Eu tinha posto a validade OpenAPI acima da errata na lista de
precedência. O usuário corrigiu a ordem (a errata do usuário é sempre a maior), e a
discussão mostrou que a validade nunca coube na lista: ela não diz o que vai no YAML,
confere o resultado. Fica como exigência: uma entrada da errata que deixaria o YAML inválido
não é aplicada daquela forma, e o que não se aplicou fica registrado.

**O `oneOf` pela norma.** Antes de propor opções, conferi a norma. No `oneOf` a instância
casa com uma e só uma alternativa, e palavras-chave no mesmo nível de um schema valem todas
juntas. Com um validador, a montagem errada do `Resource` (propriedades no raiz, `anyOf`
ao lado do `oneOf`) recusa tanto o recurso genérico quanto o de NRM. A camada 1 do analysis
dava o mesmo resultado para as duas montagens; o conserto lá já tinha sido feito. Decidido:
o Patcher aprende a forma, e uma checagem em código acusa a montagem errada sem mover nada,
como o shape check.

**Os problemas antigos.** Eu tinha deixado os problemas antigos para depois da medição,
como se a maioria dependesse do banco. Relidos contra o código, quase todos são do fluxo
daqui. O mais grave estava marcado "a verificar" desde 10/nov e se confirmou numa consulta
ao Qdrant. O corpus compartilhado que o Planner, o Patcher e o Reflector consultam sem
filtro tem os 72 trechos do Anexo A da 28.532, ou seja, os YAMLs oficiais, e o modelo
pode receber a resposta no contexto. O P7 também não é do banco: o próprio prompt do
Patcher manda definir todo tipo referenciado que o documento não define, e a checagem do
Reflector pede o mesmo. O banco só reduziu quantas vezes isso acontece. É a mesma lição de
10/nov com outro rosto: atribuir um defeito ao outro lado sem reler o código daqui faz
ele parecer resolvido quando só mudou de tamanho.

Decidido em seguida: o P7 se conserta parando de inventar (um `$ref` sem regra fica visível
e registrado), e uma execução sem RAG aborta em vez de seguir. Não há opção para desligar
isso: um YAML feito sem contexto parece um resultado normal, e é por aí que uma medição se
contamina sem ninguém ver.

## 24/nov/2026 (fim) — quatro consertos antes de medir

Com as decisões tomadas, o que distorcia a medição foi consertado, e o `oneOf` junto. A
errata ficou para depois por decisão do usuário.

**O anexo (P24)** saiu com uma flag que já existia: o `qdrant_3gpp_rag` sempre teve o
`exclude`, e o generator nunca o passou. O número da spec sai do nome do arquivo, sem LLM,
e a exclusão é por número, porque outra versão da mesma spec tem o mesmo anexo. Numa
consulta real sobre o `CorrelatedNotification`, 7 dos 8 trechos que voltavam eram o YAML
oficial; com a exclusão, nenhum. Fica a pergunta de quanto do resultado das medições
antigas veio daí: todas rodaram com o anexo no alcance do modelo.

**Sem RAG, a execução para.** O Loader confere as coleções antes de qualquer trabalho.

**O P7** parou de inventar. O Patcher só define o que uma regra pede, o Reflector deixa de
pedir a definição de um tipo sem regra e passa a acusar um schema sem regra, e o YAML lista
as referências sem alvo. A checagem, rodada sobre o YAML de 20/set, acha exatamente os sete
tipos que a releitura de setembro tinha contado à mão. É a primeira vez que esse defeito
tem uma checagem, em vez de um número no relatório.

**O `oneOf` (P29)** ganhou o mesmo par que o shape check: um prompt que ensina a forma, e
um código que acusa sem mover. A forma vem da norma e não de preferência, e isso justifica
uma checagem que exige uma posição só. No `allOf`, onde a norma aceita as duas posições, a
checagem não entra.

Nada disso foi medido numa execução real. O próximo passo é a medição da ProvMnS com o
banco de 18/nov.

## 24/nov/2026 (noite) — a primeira execução, e por que o modelo erra tanto

A primeira execução com o banco de 18/nov e os consertos do dia deu 59% de contrato na
conferência rápida (42% em 20/set), sem schema inventado e com o `Resource` composto
certo, mas com 4 schemas perdidos e um laço de correção que não convergiu. O log mostrou a
sequência. Na construção, uma resposta grande pôs schemas dentro de outro schema e o
`required` dentro de `properties`. Na correção, o modelo devolveu os schemas no lugar errado
nas três rodadas. E o revisor não entendia dois dos erros, porque a mensagem de validade
mostrava o ramo errado.

Propus um conserto por sintoma (A a F), e o usuário perguntou a coisa certa: por que se
erra tanto, e se o agente precisa reconstruir tudo. A investigação respondeu com três
coisas que não estavam à vista.

A primeira: o contexto. O Patcher recebia trechos de outra especificação (um relatório
técnico com propostas de CR) e da solução YANG em vez da REST. O Planner recebia, em cada
chamada, dezenas de milhares de caracteres da referência OpenAPI buscados pelo nome de um
tipo 3GPP, e para "Resource" voltava o *External Documentation Object*. Enquanto isso, cada
regra já traz a cláusula de onde veio, o Loader já tem todas as seções da spec, e o corpus
já marca qual cláusula define cada tipo. Nada disso era usado. O RAG mudou de forma e o
generator continuou fazendo busca por similaridade com frases soltas.

A segunda: o tamanho. A Phase C, o conserto do P1 em setembro, pendura cada schema em todas
as operações que o usam. O PUT recebeu 70 regras, e as 118 regras viraram 188 entregas.
Os erros desta execução estão na maior resposta (8 schemas de uma vez), como o R2 de 20/set
estava na resposta de 17.

A terceira: a correção reescreve. O contrato manda devolver o bloco inteiro para trocar uma
folha, e cada reescrita é uma chance de estragar o que estava certo ou de pô-lo no lugar
errado.

A resposta comum aos três é uma lógica só, e não mais um conserto: cada chamada escreve uma
peça pequena, com só o contexto dela, e o código decide onde a peça vai. Fica junto só o
que tem o mesmo endereço (um schema e a sua composição). A separação é exata, porque sai do
endereço que a regra já traz, e torna desnecessária a única decisão de LLM da Phase C, que
nesta execução errou o `NotifyEvent`. O custo é ter mais chamadas, menores, e uma mudança
de desenho que precisa ser medida contra esta execução, porque o P1 já mostrou que mexer na
distribuição das regras pode derrubar o resultado.

## 11–13/dez/2026 — a medição de verdade, e a diferença entre decidir e corrigir

A execução de 25/nov, a primeira com uma peça por chamada, foi medida pelo `openapi_analysis`
em 11/dez: 97,6% do oficial reproduzido certo e 97,8% do gerado certo, contra os 77% que a
conferência rápida daqui dava ao mesmo YAML. Os dois números não se contradiziam; mediam coisas
diferentes. A conferência rápida compara listas pela posição, e quase toda a distância era a
ordem de parâmetros, de `enum` e de `required`, que o OpenAPI não considera. Ela continua
existindo, como conferência local e grátis entre execuções, com o propósito escrito no próprio
módulo, mas deixa de ser citada como número.

Os 7 erros que a análise achou tinham causas que não estavam à vista. Três deles (o corpo `{}`
de um callback e o `required: true` que faltou em dois) tinham sido pedidos pela própria
revisão na primeira rodada; as correções se perderam porque o Validator escreveu o lugar com a
chave do callback entre aspas, e o código, corretamente, não achou o lugar. O `$` na chave dos
callbacks, que a análise julgou melhor que o oficial, não era escolha do modelo: vinha do
exemplo do nosso prompt, contra a regra do banco. E o `required: true` que faltou já era
convenção do guia; o modelo só não a cumpriu em dois de cinco callbacks. Em cada caso a decisão
saiu de olhar a norma OpenAPI, os YAMLs oficiais e a spec, e não da primeira explicação: a
chave com `$` é a gramática da norma (o 3GPP inteiro escreve sem); o `required` do corpo está em
28 dos 29 corpos oficiais e passa a ser completado pelo código, sem rodada de revisão só para
ele; o `default` vazio do `servers` fica, porque a spec só dá exemplos, com a lacuna explicada
no próprio documento.

Dois erros restavam, e eram do banco: o `value` no `required` de `MoiChange` e `PatchItem`. A
tabela da spec marca `value` com "M", e o banco leu "M" como presença; é suporte. A TS 32.158
diz que num `remove` o `value` não vem. O banco está fechado, e lá o usuário aceitou o resíduo.
A primeira resposta daqui foi que a precedência (errata > banco > spec) mandava escrever a
regra e esperar a errata. O usuário apontou o que faltava nesse raciocínio: precedência é para
decisões, e erro não é decisão. Um erro que as decisões do projeto já julgaram, com evidência,
pode ser corrigido sem passar por cima de ninguém. Daí o documento de erros conhecidos: do
projeto, um por spec, aplicado sempre, cada entrada com a decisão que a julgou, o texto
normativo e o oficial. Os problemas do banco que ninguém julgou ainda continuam com o usuário,
pela errata.

A tentação seguinte foi deixar a spec achar ou corrigir os erros sozinha, agora que as specs
citadas (a 32.158 estava indexada na coleção de todas as séries, que o rulesbank já usava e o
generator não) passam a entrar no contexto. Foi descartada pelos números do próprio projeto: o
juiz do analysis errou 16 de 33 julgamentos antes da revisão humana de 09/nov; os revisores do
banco leram a mesma spec e deram nota 1,0 ao `value` no `required`; e o rulesbank já tinha
tentado decidir presença pelo texto e revertido. Pela mesma evidência, a nota do banco não
indica acerto, e o generator deixa de descartar regras por ela: a reprovada vai à revisão, a
aprovada segue. Ficou também registrado que a precedência, decidida em novembro, não estava
escrita em nenhum prompt; passa a estar, para que um trecho da spec no contexto não leve o
modelo a mudar uma regra por conta própria, como o exemplo do prompt o levou a escrever o `$`.

## 13/dez/2026 (noite) — os nove consertos, e onde o plano encolheu

Os itens 1 a 9 do passo 6 foram feitos no código, com testes (191 passam), sem gerar e sem
medir. A maior parte saiu como planejada: o schema que a regra só nomeia em `references` chega
ao modelo (P34); a edição acha a chave que o Validator escreveu como o YAML a mostra, entre
aspas, ou sem as chaves (P36); o `required: true` do corpo é escrito pelo código (P35); o `$` da
chave do callback vem de uma regra do guia, e não do exemplo (P15); nenhuma regra é descartada
pela nota (P39); a conferência rápida compara as listas sem ordem como o analysis (P37); a
variável de servidor sem valor diz por que está vazia (P38); os dois erros conhecidos do banco
saem de um documento do projeto, aplicado pelo código (P40).

Dois pontos se afastaram do texto do plano. O primeiro foi o P31: o plano trocava o corpus de
todas as buscas pela coleção de todas as séries e tirava dela a spec gerada inteira. Ao ler o
código, as buscas por similaridade do Planner e do Reflector não têm filtro e achavam a própria
28.532 no corpus; feita só a troca, perderiam o texto da spec. Deixei-as como estavam, e o
usuário não entendeu: pediu para olhar o rulesbank. Lá a troca nunca vem sozinha — a spec
processada vem da coleção da execução e o corpus entra sem ela, em duas buscas marcadas —, e o
generator já tinha a coleção da execução, só usada pelo `servers`. Uma sonda sem LLM mostrou o
antes e o depois (PLANO, passo 6, item 5), e a busca dupla entrou. A primeira versão ainda
indexava a spec com o corte antigo, só denso, e repetia trechos; o usuário lembrou que o
rulesbank já resolve isso, e a coleção da execução passou a usar o mesmo `qdrant_3gpp_rag`
(cláusula por trecho, denso + BM25 com RRF, id pelo conteúdo), com anexos fora de todas as
buscas, pela decisão de nunca usá-los. O segundo é o P36: os pedidos de pôr `4XX` entre aspas tinham base — a
norma OpenAPI manda pôr aspas no código de status — e o plano mandava descartá-los; foram
descartados pelos prompts, e a alternativa (o escritor do YAML pôr as aspas) ficou anotada. O
usuário escolheu a alternativa: o Assembler grava todo código e faixa de `responses` entre aspas,
como os oficiais gravam `'200'`, e `default` sem.


## 13/dez/2026 (fim) — a geração, e o `$` que o oficial não tem

Com o ok do usuário, o YAML foi gerado de novo com as mesmas entradas de 25/nov (PROBLEMS,
"Execução de 13/dez"). Nenhum dos 7 erros de 11/dez aparece no YAML gerado, mas isso foi
conferido à mão e pela conferência rápida, sem o `openapi_analysis`; ainda não é uma medição.
Os dois `value` saíram pelo documento de erros conhecidos, que o Validator também protegeu,
descartando as correções que os desfariam; o corpo do `notifyMOICreation` ganhou o `$ref`; os
cinco callbacks têm `required: true`; e o `$request: {}` não voltou.

Ao comparar os callbacks com o oficial, sobrou uma única diferença: a chave. Escrevemos
`{$request.body#/…}`, e o oficial escreve `{request.body#/…}`. O usuário perguntou se o `$`
está certo. Está. No OpenAPI 3.0, a chave de um callback é uma expressão de tempo de execução,
e essa expressão precisa começar com `$`: `$url`, `$method`, `$statusCode`, `$request.…` ou
`$response.…`. O exemplo da própria norma é `{$request.body#/callbackUrl}`. Sem o `$`,
`{request.body#/…}` não é uma expressão: o cliente a leria como texto literal da URL. Então o
oficial da 3GPP está errado nesse ponto, e a chave continua com `$`. Isso já estava decidido no
PROBLEMS, no P15. A conferência rápida conta os callbacks como "extra" só por essa chave; é o
custo de comparar com um oficial que erra, e não um defeito do gerado.

A geração mostrou três problemas novos (PROBLEMS, P41–P43; PLANO, passo 7). O laço de correção
desfez e refez os mesmos lugares — o `PatchItem.from`, os `operationId`, o schema do
`json-patch` — e terminou sem convergir, como em 25/nov; a causa não pôde ser lida, porque esta
execução rodou com o log em INFO, que guarda o lugar de cada correção mas não o motivo. A
próxima vai em DEBUG. O Patcher escreveu o campo novo `disputed` dentro da operação PUT nas duas
tentativas, numa peça sem regra em disputa, e foi o Assembler que o tirou. E o custo gravado no
YAML não inclui a última revisão, porque só o Assembler grava o total; conferido nos logs, isso
vale também para 24 e 25/nov, cujos custos registrados aqui são mínimos. O usuário não entendeu
se o valor estava errado: não estava, estava incompleto — o custo até a última gravação, sem a
revisão final. A causa estava confirmada no código, e ele pediu o conserto: o último nó grava o
documento de novo com o total do pipeline inteiro. Para o P41 e o P42, cuja causa ninguém sabe,
o plano deixou de propor conserto e passou a dizer "investigar a fundo". Nesse ponto houve um
erro na conversa: comparei os US$ 0,175 de hoje com os US$ 0,214 que atribuí a 25/nov, mas esse
é o custo de 24/nov; o de 25/nov foi US$ 0,149, então a execução de hoje custou um pouco mais.

## 13/dez/2026 (noite) — a análise, a sonda do laço e o nome das operações

A análise do YAML de 13/dez (`judge_openapi`, 38 chamadas, US$ 0,19) deu:
- 205 de 205 itens do oficial reproduzidos certos;
- 227 de 227 itens do gerado certos;
- nenhum errado, faltando ou extra errado.

O usuário perguntou por que ela não pegou o P41 e o P42. É porque os dois são do processo, não
do documento: a análise lê só o YAML final, e no YAML final os dois já tinham sido desfeitos.
O `Resource` com os 19 NRMs saiu certo pela errata do usuário no rulesbank, que chega aqui pelas
regras do banco. Os 100% medem, juntos, o banco, a errata e o generator.

Para o P41, o usuário recusou um teste com o Validator falso: tem que ser o Validator de
verdade, com LLM e prompts, só com as seções que interessam. Pediu então que eu olhasse os testes
do rulesbank que fazem isso. Eu construí e rodei a sonda sem que ele pedisse. Ele reclamou, e
mandou mantê-la. O que ela mostrou está no PROBLEMS, P41:
- o nome repetido veio da construção;
- o Reflector não recebe os parâmetros do path nem os erros conhecidos;
- o Validator não recebe o texto sobre composição;
- alguns erros acontecem mesmo com o contexto à mão.

Sobre o nome das operações, conferi o que a norma diz:
- o OpenAPI exige só que o nome seja único;
- a série 28 não fala dele, e os oficiais não o têm;
- só a série 29 dá uma convenção, UpperCamelCase.

Então nada permite descobrir o nome "certo", e uma revisão que o troca nunca converge. O usuário
escolheu a b2: o Patcher dá o nome uma vez, o código fixa a convenção e a unicidade, e a revisão
não o toca mais. Os erros cometidos com o contexto disponível, que as rodadas consertaram, ficam
como limitação aceita. As três propostas de contexto que falta esperam decisão.

## 13–14/dez/2026 — o laço de correção, do palpite à bancada

Depois da b2, fiz os dois consertos de contexto do Reflector:
- os parâmetros do path na parte de cada operação;
- o filtro dos erros conhecidos.

Rodei uma sonda inteira, e ela não convergiu. O PUT e o `PatchItem` saíram com problemas
novos. Eu disse ao usuário que o banco tinha regras do PUT que se contradiziam. Era falso. A
TS 28.532 liga o `createMOI` e o `modifyMOIAttributes` ao mesmo PUT, e o banco está certo. O
erro foi do Reflector, que leu uma regra como se excluísse a outra.

Comparei 3 sondas com os consertos e 3 sem: 0 de 3 convergiram contra 3 de 3. Eu disse que
os consertos "provavelmente pioraram" a revisão. Duas das sondas "sem" tinham rodado por
engano em outro provedor e modelo, porque a cópia do código não achou o `.env`, e fizeram
chamadas na conta OpenAI do usuário até o crédito dela acabar. Foram refeitas.

O usuário perguntou como entender o problema, já que nem lendo os logs eu sabia a causa. A
resposta foi isolar a chamada. A bancada `reflector_patch_pass.py` constrói o documento uma
vez com o grafo real, para antes da revisão e chama só a passada do PATCH, 10 vezes por
variante. Ela mostrou que a queixa da regra 31 contra o `from` aparece em 1 de 10 chamadas com
o código antigo e em 1 de 10 com o novo. O erro já existia, e o "pioraram" não se confirmou: a
diferença das sondas era variação.

Pelo texto das queixas, a causa é o Reflector tratar uma condição da regra ("o `from` só
existe para `copy` e `move`") como algo que o schema deve impor. O usuário perguntou onde
escrever o conserto para que ele valha sempre para a regra certa. A resposta foi o guia dos
tipos de regra, no tipo `schema_property`, que chega a todo nó que lê regras.

Também ficou claro que o Validator nunca recebeu o texto das regras, desde que foi criado. Por
isso, quando aceitava uma queixa inventada, preenchia de cabeça a correção e contradizia
regras que não tinha visto. Eu tinha ligado nele as 126 regras do banco completo. O usuário
perguntou por que o prompt cresceria tanto, se o trabalho é feito por partes. A construção é
feita por partes, mas a revisão não: o Validator e a correção do Patcher recebem a rodada
inteira numa chamada só. A troca foi dar a eles só as regras dos lugares tocados, com a
mesma lógica da primeira passada do Reflector, estreitada ao que o lugar pode tocar. Também
corrigi duas medidas que eu tinha dito: eram 126 regras, não cerca de 200, e o prompt dobrava,
não triplicava.

Na bancada `guide_and_validator.py`:
- a frase no guia levou a queixa do `from` de 3/10 para 0/10;
- com as regras, o `op` sem `$ref` nas correções do Validator caiu de 7/10 para 1/10.

Uma sonda inteira com tudo convergiu, com o `PatchItem` igual ao oficial. É uma sonda só.

A bancada também mostrou um efeito colateral. Com as regras em mãos, o Validator leu a regra
34, que é o erro conhecido do banco, e pôs `value` no `required` em 6 de 10 correções. O
conserto foi marcar no bloco de regras as regras que um erro conhecido corrige, com o texto da
correção, para todos os nós. O usuário pediu e foi feito em 14/dez. No banco completo, a marca
pega só as duas regras dos erros conhecidos. Ainda não foi testado com LLM.

O usuário fechou o P42 como erro conhecido e aceito, porque se resolve sozinho. Também
aceitou o P44, a troca de media types que vem de a TS 28.532 se contradizer entre o texto e a
tabela, com a ressalva escrita de que ele pode tirar media types do documento.

## 14/dez/2026 — a geração completa, e o registro que a revisão não devia ler

A primeira geração completa com todos os consertos convergiu, mas acrescentou `4XX` e `5XX` às
quatro operações. O Reflector leu o `x-ai-generation`, onde o gerador registra que deixou essas
respostas de fora (P27), e tratou o registro como defeito. O lugar não era endereço da API, então
o Validator recebeu as 126 regras, aplicou as que tinham sido deixadas de fora de propósito, e
desfez uma decisão certa. O usuário perguntou se isso tinha a ver com a análise ou com os testes.
Não tinha: é só a revisão dentro do gerador, e a análise já ignora os blocos `x-`.

Os consertos são dois:
- a revisão lê o documento sem o registro, e descarta em código o que apontar para ele;
- as regras deixadas de fora levam a decisão no bloco de regras, como os erros conhecidos.

## 14/dez/2026 (fim) — o `required` que oscilava, e o media type que voltou

A segunda geração completa convergiu e não acrescentou `4XX`/`5XX`. Mas o `required` do
`Resource` oscilou: a correção o pôs na raiz do schema, ao lado do `oneOf`, e a rodada seguinte
o tirou, porque o `composition_check` acusou a composição mal montada. O usuário perguntou por
que havia a divergência e qual era o certo.

O certo é o que o oficial faz: dentro do membro `object` do `oneOf`. As regras 67 a 72 são
endereçadas ao `Resource` sem dizer onde ficam dentro dele, e a regra 73 dá a composição.
Ao lado da composição, elas valeriam para todas as alternativas, e os membros que não são o
objeto falhariam. A convenção existia, mas só no prompt da construção do Patcher e no código
que confere. A correção e o Validator não a viam. Ela foi para o guia de `schema_property`,
que todos os nós recebem. Ficou também uma garantia em código: uma correção que monta mal uma
composição que estava bem montada é desfeita.

Na geração seguinte, o `Resource` ficou certo em todas as rodadas, e a garantia não precisou
agir. A análise deu 205 de 205 itens do oficial e 232 de 232 itens do gerado certos. A revisão,
porém, não convergiu. Foi o P44: o Reflector seguiu o texto da TS 28.532 contra a tabela, a
correção tirou os media types `3gpp-…` e não conseguiu pôr os `vnd.3gpp.…`, e a rodada
seguinte os devolveu. O usuário manteve o P44 aceito, mas pediu que ficasse registrado com
cuidado: já aconteceu algumas vezes, e pode ser preciso resolver no futuro.

## 15/dez/2026 — conferir o que foi registrado

Conferindo nos logs o que tinha sido escrito sobre as gerações de 14/dez, apareceram coisas
que os documentos não diziam. As 10 correções de callback "não aplicáveis" eram queixas
falsas: o Reflector leu o `$ref` do schema de dentro da resposta como se fosse a resposta. A
falha da edição, por causa dos colchetes, acabou não fazendo mal. A oscilação do `Resource`
começou com o Reflector acusando o lugar certo pelo endereço da regra 72. E, na última rodada
das 16:57, o Validator mandou remover o `CmNotificationTypes`, que a regra 120 exige (P47).

O usuário perguntou por que isso surgiu agora. A acusação de schema não referenciado existe
desde a primeira versão do Reflector. Rodada no documento de 13/dez, ela devolve o mesmo
candidato; só não aparecia no log, que contava os candidatos sem dizer quais. Nova foi a
confirmação, uma vez em quatro gerações, com a regra 120 no bloco que a segunda passada
recebeu. Nenhuma mudança de 13 ou 14/dez mexe nisso. Fica como provável variação do modelo,
sem confirmação.

O usuário também perguntou por que o gerado passou de 227 para 232 campos. São 5
`required: false` que o oficial escreve e o documento de 13/dez deixava de fora, com o mesmo
significado. Escrever ou não esse campo opcional varia entre execuções, e por isso o número que
compara gerações é o lado do oficial.

O usuário perguntou pelo aviso da geração do PerfMnS, que parecia dizer que o documento de
problemas não tinha sido usado. Era o contrário: os erros conhecidos do ProvMnS foram
aplicados ao PerfMnS, não acharam o lugar, e o fim contou isso como "não segue" (P45). O
documento não mudou; o relato saiu falso. O conserto proposto não silencia o "lugar não
encontrado", que no ProvMnS é o aviso útil de um schema que sumiu. Ele faz cada entrada dizer
a sua MnS, e o gerador carregar só as da MnS que está gerando.

Sobre o P46, a versão errada do PerfMnS, a proposta era ler a versão de cada MnS no anexo da
spec. Mas essa versão só existe no YAML oficial do anexo, que o gerador não lê de propósito, e
a k00 nem traz mais os YAMLs. O usuário decidiu manter a versão da capa, como já era, e dar
uma flag, `--info-version`, para quem quiser outro número. Com isso o problema fecha.

O P45 foi feito como proposto. O usuário pediu que o próprio arquivo de erros conhecidos
dissesse, no cabeçalho, que cada entrada tem de ter a MnS, senão não é usada. Na mesma
conversa, ele disse que a MnS a gerar devia ser obrigatória numa geração. Isso não foi feito:
sem MnS, a geração continua rodando, e nenhum erro conhecido é usado.

No P47, o usuário perguntou se o conserto era não gerar o schema. Era o contrário: o schema
continua sendo gerado, e o que muda é que a revisão não o apaga. As duas partes foram feitas
juntas, porque se completam. A acusação de "não referenciado" sai para um schema que uma regra
define, porque ela não leva a nenhuma correção válida. E a correção desfaz a remoção de um
schema assim, caso o modelo a peça por outro caminho.

O lugar com colchetes foi consertado. Na geração das 16:57, a falha tinha impedido 10 queixas
falsas, mas é erro de verdade: a revisão escreve assim as chaves com pontos, e qualquer
correção legítima num callback escrita desse jeito se perdia. A chave nova com pontos ficou
como está, de propósito, porque hoje é essa falha que segura a troca errada de media type do
P44.

O usuário pediu para conferir os colchetes na norma e no oficial. Nenhum dos dois tem: a chave
do callback é `'{request.body#/notificationRecipientAddress}'`, entre aspas porque começa com
`{`. Os colchetes só existem nos endereços que a revisão escreve, à moda do JSONPath. Sobre o
`required: false`, o usuário notou que, sendo opcional, aquilo nem devia ter virado problema.
Ficou registrado em "Não são defeitos", com a análise.

## 15/dez/2026 — a lista de problemas fica só com o que precisa ser feito

O usuário notou que a lista "Em aberto" misturava erros com coisas que não eram erro: uma
ideia de melhoria (a escolha por similaridade do P31), um problema que só existe com legado
(P21, e o projeto não usa legado), duas checagens de guarda que nunca pegaram nada (P8 e P9),
e itens já medidos que ainda diziam "falta medir" (P33 a P40, medidos pela análise de 14/dez).
O pedido foi deixar em aberto só o que precisa ser feito e fechar o resto, cada um com uma
observação de quando volta. Ficaram três: a MnS obrigatória, conferir numa geração os
consertos de 15/dez e a documentação de apoio (P25).

A MnS a gerar passou a ser obrigatória: sem `--target`, e sem a MnS registrada no banco, a
geração para antes de qualquer chamada ao LLM. Nenhum banco em uso registra a MnS, então na
prática o `--target` é obrigatório. O P25 também foi feito. O README e o NODES.md ainda
descreviam o commit inicial, com os nós como stubs e um laço de nova tentativa por operação
que não existe mais. O `.env.example` dizia que o RAG era opcional, mas desde 13/dez a geração
para sem ele. Duas notas de configuração ficaram como estão, porque não causam erro.

## 15/dez/2026 — a pasta dos YAMLs oficiais passa a `official/`

A padronização das pastas entre os repos (PLANO) foi decidida pelo usuário para este repo: os
YAMLs oficiais da 3GPP ficam em `data/inputs/official/<MnS>/`, não mais em `legacy/`. O nome da
pasta diz o que o arquivo é; o papel de legado vem da flag `--legacy-openapi`, que fica. Só a
pasta mudou, sem lógica: os nomes dos arquivos e a pasta das specs ficaram como estavam. Os
documentos de antes desta data citam o caminho antigo.

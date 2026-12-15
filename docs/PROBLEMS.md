# Problemas em aberto — OpenAPI Generator

Lista de rastreio dos defeitos conhecidos do pipeline. Cada entrada diz o que
acontece, de onde vem, como foi constatado e em que estado está. A intenção é
não perder um problema de vista entre uma sessão e outra, e não repetir
diagnóstico já feito.

O `RASTREIO.md` conta a história das decisões e o que se descobriu; aqui fica
apenas o que ainda está quebrado, ou o que foi resolvido e merece ficar
registrado como resolvido. Quando um problema é fechado, ele não é apagado — a
entrada recebe o estado e a evidência de que foi corrigido, porque um defeito
que reaparece é mais fácil de reconhecer do que de redescobrir.

Versionado desde o commit `c16ce9b` (antes a pasta `docs/` ficava no `.gitignore`).

Os itens do `openapi_rulesbank` citados aqui (N.x, D.x) estão em
`openapi_rulesbank/docs/problems/04_Problems_ProvMnS.txt` (documento vivo, criado em
09/nov, lido aqui como estava em 18/nov),
com o histórico em `03_…` (congelado em 09/nov) e nos legados `01_…` e `02_…`. O
`openapi_rulesbank/docs/problems/PROBLEMS_openapi_generator.md` é uma cópia deste
arquivo de 02/nov, não atualizada: a fonte é este. Os itens do `openapi_analysis`
(A.x) estão em `openapi_analysis/docs/PROBLEMS.md`.

Última atualização: 2026-12-15 (a MnS a gerar passou a ser obrigatória; P25 feito: README,
NODES.md, `.env.example` e docstrings no desenho atual; em aberto, só conferir numa geração os
consertos de 15/dez).
Antes: 2026-12-15 (lista revisada a pedido do usuário: "Em aberto" só com o que
precisa ser feito, a MnS obrigatória, a conferência dos consertos de 15/dez e o P25; o resto
fechado, aceito, fora do escopo ou não é erro, cada um com a observação de quando volta).
Antes: 2026-12-15 (`required: false` opcional registrado em "Não são defeitos";
lugar com colchetes nas correções consertado, P44; a chave
nova com pontos fica como está, de propósito; P47 feito: a acusação de "não referenciado" sai para schema que
uma regra define, e a correção não o remove; P45 feito: cada erro conhecido diz a sua MnS, e só os da MnS
gerada são usados; P46 fechado: a versão da capa continua o padrão, e a flag
`--info-version` escolhe outra; P45: conserto proposto, um campo `mns` por entrada e o filtro
pela MnS alvo, não feito; P47: o Reflector mandou remover o `CmNotificationTypes`, que a
regra 120 exige, por não ser referenciado; no P41, as 10 queixas de callback da rodada 1 eram
falsas, o `Resource` das 16:42 começou por uma queixa do Reflector contra o lugar certo, e o
227 → 232 vem do `required: false` opcional, que varia entre execuções).
Antes: 2026-12-14, noite (P45: os erros conhecidos do ProvMnS foram aplicados à geração do PerfMnS, porque o documento vale por spec, não por MnS; P46: o `info.version` é a versão da capa da spec, não a do YAML da MnS).
Antes: 2026-12-14 (P41: a revisão não lê o `x-ai-generation`, as regras deixadas
de fora levam a decisão no bloco de regras, a convenção do membro `object` está no guia e há
uma garantia da composição em código; a geração das 16:57 foi medida pelo analysis, com
205/205 e 232/232, mas não convergiu; P44 aconteceu nela e continua aceito, com cuidado; P43
visto numa execução real).
Antes: 2026-12-13, noite, depois da geração de 13/dez (os 7 erros de 11/dez não
estão no YAML novo, conferido à mão e pela conferência rápida, sem o analysis; P41 o laço oscila
e não converge, P42 o `disputed` escrito dentro da operação, P43 o custo gravado no YAML sem a
última revisão; o `$` da chave do callback continua certo, P15).
Antes: 2026-12-13, noite (passo 6, itens 1 a 9 feitos no código, com testes:
P34, P36, P35, P15, P31 com alcance reduzido, P39, P37, P38, P40; nada medido ainda; ver PLANO,
passo 6, "Feito em 13/dez"; depois o P31 completo, como o rulesbank, e o P36 com as aspas
postas pelo escritor do YAML).
Antes: 2026-12-13, tarde (P40: erros conhecidos do banco num documento à parte,
aplicado sempre — a decisão 1 passa a ser corrigida por ele; os outros problemas do banco o
usuário corrige pela errata; nada se corrige pela spec sozinha; a precedência continua valendo,
para decisões).
Antes: 2026-12-13 (P39: nenhuma regra é descartada pela nota — a reprovada vai
a revisão, a aprovada continua `ok` — e a nota é lida do campo certo; passo 6, item 6).
Antes: 2026-12-11, noite (decisões 2 e 3 do P33 investigadas e decididas: a
chave do callback com `$` por regra explícita, e o `$` de hoje vinha do exemplo do prompt
(P15, reaberto); o `requestBody.required` já é convenção do guia, e o que faltou foi o P36 —
P35 refeito; depois as decisões 4 e 5: a conferência rápida alinha o barato e nunca é citada
como medida, e o `servers` mantém o vazio com a lacuna explicada. 13/dez: decisão 1 — vale a
precedência (banco > spec), os 2 erros ficam até a errata; a precedência passa a ser escrita
nos prompts, porque hoje nenhum a diz; nenhuma decisão pendente).
Antes: 2026-12-11, tarde (reorganizado: o que está aberto fica em "Em aberto"
e nas entradas logo abaixo; todo o resto foi para Resolvidos com o motivo; P38 novo, o
`servers` com `default` vazio; P31 aberto em parte; cinco decisões pendentes no P33).
Antes: 2026-12-11 (a execução de 25/nov medida pelo `openapi_analysis` em
11/dez: 97,6% do oficial reproduzido certo, 97,8% do gerado certo, 7 erros, 5 do
generator e 2 da regra do banco (N.8), com causa achada: P33–P37; o banco está fechado lá, e o R3 diz o que fica
permanente; R2, P3/P7, P10 e P29 confirmados e movidos para Resolvidos; quatro decisões
pendentes no fim do P33).
Antes: 2026-11-25 (P32 feito e rodado: uma peça por chamada, o código põe
cada uma no endereço, contexto por peça, correção por edição; a Phase C saiu; 77% de
contrato na conferência rápida, contra 59% em 24/nov, e os 16 schemas).
Antes: 2026-11-24, noite (primeira execução com o banco de 18/nov: P30
os defeitos e os consertos A–F, P31 o contexto que os modelos recebem, P32 a proposta de
uma peça por chamada; plano em [PLANO.md](PLANO.md)).
Antes: 2026-11-24 (rulesbank de 17–18/nov: P26 desfeito, banco de
18/nov, estados do R3; P27 `default` × `4XX`/`5XX` consertado; P28 errata do generator
e P29 montar o `oneOf` decididos; P24 confirmado; releitura dos problemas antigos: a
maioria é do fluxo daqui, não do banco; plano em [PLANO.md](PLANO.md)).
Antes: 2026-11-16 (decisões de 12–13/nov do rulesbank e do analysis:
D.10 substituída por N.37/A.7, estados do R3, P14, P16; P26 novo).
Antes: 2026-11-12 (consertos rápidos: P10 parcial, P17, P18, P20, P22,
P23 parcial). Antes: 2026-11-10 (análise do código: causa do P10, P17–P25; alinhamento
com as decisões do rulesbank até 09/nov: R1, R3, P7, P9, P11–P16, D.10).
Antes: 2026-11-08 (P11–P16 — mudanças do banco do rulesbank a conferir aqui).
Antes: 2026-10-06 (P10 — vazamento do relatório do Patcher, medido pelo openapi_analysis);
2026-09-20 (correção por blocos, contexto do documento).

---

## Execução de referência

Mesmo banco (`rules_bank_28532-i20_full_20260915_214107.json`, 122 regras),
mesma spec (`28532-i20.md`), mesmo alvo
(`data/inputs/legacy/ProvMnS/rel_18_TS28532_ProvMnS.yaml`), sem legacy,
`openai/gpt-5.6-luna` via OpenRouter, RAG disponível.

| | base 15/set | 19/set | **20/set** |
|---|---|---|---|
| Saída | `…235054` | `…161507` | `…184338` |
| **Contrato** | 32/191 (17%) | **87/191 (46%)** | 80/191 (42%) |
| Metadata | — | 43% | **5/7 (71%)** |
| Regras cobertas | 97/122 | 121/122 | 121/122 |
| Schemas do alvo presentes | 5/16 | 16/16 | **16/16** |
| `$ref` quebrados | 16 | 0 | **0** |
| `components` dentro de `paths` | sim | sim | **não** |
| Laço de correção | 3 rodadas, pendências | 3 rodadas, 8 pendentes | **2 rodadas, converge** |
| Custo / tempo | US$ 0,166 / 537s | US$ 0,143 / 358s | **US$ 0,096 / 234s** |

**Execução de 24/nov (banco novo; não comparável linha a linha com as de cima).** Banco de
18/nov (`rules_bank_28532-i20_full_20261118_201117.json`, 126 regras), mesma spec, sem legado,
`--target ProvMnS`, com todos os consertos até `58eb91e`. Saída
`data/outputs/test_pipeline/provmns_20261124_215042.yaml`, log
`data/outputs/logs/run_provmns_20261124_215042.log`. Conferência rápida (`eval`): contrato
**113/191 (59%)**, metadata 5/7, schemas do alvo **12/16** (faltam `MoiChange`, `NotifyEvent`,
`NotifyMoiAttributeValueChanges`, `NotifyMoiChanges`), 0 schemas inventados, 70/70 `$ref`
sozinhos. Laço: **3 rodadas, 4 correções pendentes, não convergiu**. 50 chamadas, US$ 0,214,
350 s. Ainda não medida pelo `openapi_analysis`. Defeitos e causas: P30, P31.

**Execução de 25/nov (P32) — a referência atual.** Mesmo banco, spec e alvo de 24/nov,
código até `064a948`. Saída `data/outputs/test_pipeline/provmns_20261125_005351.yaml`, log
`data/outputs/logs/run_provmns_20261125_005351.log`. **Medida pelo `openapi_analysis` em
11/dez** (relatório `openapi_analysis/data/outputs/reports/ProvMnS/generator/2026-12-11_14-12-46.txt`,
juiz `judge-v30` com `openai/gpt-5.6-luna`, 33 chamadas, US$ 0,17):

| | |
|---|---|
| validade OpenAPI 3.0 | válido (o oficial também) |
| **do oficial, reproduzido certo** | **200/205 campos (97,6%)**: 154 iguais, 31 diferentes mas certos, 5 omitidos com o mesmo sentido, 10 melhores |
| **do gerado, certo** | **224/229 campos (97,8%)**: 154 iguais, 31 diferentes mas certos, 33 melhores, 6 extras úteis |
| erros | 3 errados, 2 faltando, 2 extras errados — 5 do generator, 2 da regra do banco (N.8); P33 |
| indecisos | 0 |

A conferência rápida (`eval/comparison.py`) dá 147/191 (77%) no mesmo YAML. **Não é medida:**
ela compara listas por posição e conta como diferença o que a análise julga equivalente
(ordem de parâmetros, de `enum` e de `required`, P37). A medida é a do analysis.

**Execução de 13/dez — gerada, ainda não medida.** Mesmo banco, spec e alvo de 25/nov, código
de `f816be5` mais o P36 (b) (aspas em todo código de status, sem commit na hora da execução).
Saída `data/outputs/test_pipeline/provmns_20261213_200517.yaml`, log
`data/outputs/logs/run_provmns_20261213_200517.log` (em nível INFO: o log não tem o texto de cada
correção, só o lugar; as de 24 e 25/nov foram em DEBUG; a próxima volta a DEBUG). 26 peças,
118/118 regras cobertas, 16 schemas, todos os do oficial. Laço: **3 rodadas, 1 correção
pendente, não convergiu** (P41). 57 chamadas, 227 s e US$ 0,175 até a última gravação do YAML;
a última revisão veio depois e não está somada (P43).

| Os 7 erros de 11/dez (P33) | No YAML de 13/dez |
|---|---|
| 1, 2 — `value` em `MoiChange.required` e `PatchItem.required` | sem `value`, como o oficial; o erro conhecido foi aplicado e o Validator descartou as correções que o desfariam (o `MoiChange` em 3 passadas, o `PatchItem` nas 4) (P40) |
| 3 — `notifyMOICreation` com `application/json: {}` | `$ref` para `NotifyMoiCreation` (P34) |
| 4, 5 — `requestBody.required` faltando em 2 callbacks | `required: true` nos 5 (P35) |
| 6, 7 — `$request: {}` sobrando | não existe (P36) |

O corpo dos 5 callbacks é igual ao do oficial; a chave é `{$request.body#/…}` e a do oficial
`{request.body#/…}` — o `$` é o certo pela norma (P15). Conferido também: o `servers` com os
três `default` vazios e a lacuna explicada na `description` (P38); as respostas de erro apontam
para os tipos de erro da TS 28.623 (P9); as chaves de status saem `'200'`, `'204'`, `'4XX'`,
`'5XX'` e `default` sem aspas (P36). Conferência rápida (P37): contrato 168/191 (88%), igual à de
25/nov depois do P37; saíram os 2 extras errados (`value`), entraram 9 extras — 3 são as correções
dos callbacks (contadas como extra só pela chave com `$`) e 6 o registro dos erros conhecidos em
`x-ai-generation`. Nada disso é medida: o julgamento é do analysis, ainda não rodado.

A coluna de 20/set é a execução mais saudável até aqui — o laço converge
sozinho pela primeira vez, sem `$ref` quebrado e sem corrupção estrutural — e
mesmo assim o contrato **caiu 4 pontos**. As duas causas estão medidas e
nenhuma é dos consertos: 18 das 28 folhas perdidas são o posicionamento dos
parâmetros (ver **R1**, defeito do banco) e 10 são o `NotifyEvent` que saiu
degradado. Registrado para não confundir "execução saudável" com "melhor
número".

O PerfMnS (17 regras, 1 operação) sai em 18/19 (95%). A diferença de escala é o
que expôs os defeitos abaixo.

**Nota de instrumento:** uma tentativa de medir rodou com o Qdrant fora do ar. O
pipeline degrada em silêncio nesse caso — loga `RAG skipped` e segue — e o
resultado teria misturado a falta de RAG com o efeito da correção. Foi
interrompida. Convém uma flag que faça a ausência de RAG abortar uma execução de
medição em vez de degradá-la.
*Consertado (24/nov), sem flag, por decisão do usuário:* o Loader para a execução no
início quando falta o corpus compartilhado (com o retriever padrão), a coleção da
referência OpenAPI ou a indexação da spec (`RetrievalUnavailable`).

### O banco de referência (09/nov, depois 18/nov; medido em 11/dez)

O rulesbank fechou um run completo da ProvMnS **com a errata** (`--aux
user_errata_28532.md`, commit `2c6a675` de lá):
`openapi_rulesbank/docs/run_provmns_20261109/banco.json`
(`rules_bank_28532-i20_full_20261109_102214.json`, 121 regras, 0 incluídas à força,
`unresolved_missing` vazio, 8 em `rules_never_completed`). Medido lá pelo
`openapi_analysis`: 87,7% do oficial reproduzido certo (93/106), com 13 regras erradas
de fato depois da revisão do juiz (ver R3). Não está em `data/inputs/rules/ProvMnS/`.

Três cuidados ao rodar com ele:

- **o banco não traz `metadata.target`.** O `main.py` cai no vazio e o título volta a
  ser o do documento; passar `--target ProvMnS`;
- **o alvo é o Rel-18 18.2.0** — o `rel_18_TS28532_ProvMnS.yaml` daqui já é esse. O
  rulesbank registra que o `TS28532_ProvMnS.yaml` sem prefixo é o 17.5.0 e não vale
  para a i20;
- **os números daqui e os de lá não se comparam.** O `eval/comparison.py` conta folhas
  do YAML (191 de contrato); o `openapi_analysis` conta regras oficiais (106 na
  ProvMnS desde o `698cbf8` de lá, que fez do `additionalProperties` da raiz uma regra
  só).

**Atualização (16/nov) — esperar o banco seguinte para medir.** Entre 12 e 13/nov o
rulesbank aplicou consertos para quase todo o R3 (N.7, SpecificProblem, N.32–N.36),
ainda sem run. Medir o generator com o banco de 09/nov atribuiria ao resultado
defeitos que o banco já consertou. A medição fica para o próximo run da ProvMnS e da
PerfMnS com `--aux`, e é feita pelo `openapi_analysis` (camadas 1 a 3); o
`eval/comparison.py` fica como conferência rápida.

**Atualização (24/nov) — o banco seguinte existe para a ProvMnS.** Run completo de 18/nov
lá, com a errata (código até `a018e3c`): `rules_bank_28532-i20_full_20261118_201117.json`,
em `openapi_rulesbank/data/outputs/rules_bank/ProvMnS/Final_rules/` e já copiado para
`openapi_analysis/data/inputs/rulesbank/ProvMnS/`. 126 regras, `rules_never_completed`
e `unresolved_missing` vazios, ainda sem `metadata.target` (passar `--target ProvMnS`).
Ainda não medido no analysis. O estado de cada item está no R3. A PerfMnS com `--aux`
ainda não rodou lá. A ordem antes de medir está em [PLANO.md](PLANO.md).

**Atualização (11/dez) — o banco está fechado e foi medido.** A análise do banco no
`openapi_analysis` foi fechada em 24/nov e não tinha nada aberto em 10/dez
(`openapi_analysis/docs/RULES_rules_bank.md`). O banco de 18/nov é o de referência; o que
ele traz e a análise julga errado fica permanente na entrada daqui (R3). A PerfMnS só tem
bancos parciais (29/out), e a análise a marca como "não pedida": fica para depois
(decisão do usuário, 11/dez; PLANO, "Depois").

---

## Em aberto (15/dez)

Só o que realmente precisa ser feito. Revisado em 15/dez, a pedido do usuário: o que não é
erro, ou já foi feito e conferido, saiu desta lista e está na tabela seguinte, com uma
observação para o caso de o problema aparecer de novo.

| O que falta | Por quê | PLANO |
|---|---|---|
| Conferir numa geração os consertos de 15/dez: P45 no PerfMnS; P47, os colchetes e a MnS obrigatória no ProvMnS | Testados só sem LLM. Custa LLM; só com o ok do usuário | passo 7 |

## Fechados ou fora da lista (15/dez)

Cada linha diz por que saiu e quando volta. A entrada própria de cada um continua abaixo, com o
histórico.

| Item | Estado | Observação: volta se… |
|---|---|---|
| P33 | **fechado**: medido em 14/dez pelo `openapi_analysis` (205 de 205 do oficial certos, 0 errados); nenhum dos 7 erros de 11/dez voltou | uma medição mostrar um dos 7 de novo |
| P34, P35, P15, P36 | **fechados**: medidos na mesma análise, sem erro; P35 conferido no YAML (`required: true` nos 5 callbacks) | uma medição mostrar o erro de novo |
| P38 | **fechado**: o `servers` fica no cabeçalho, que a análise não pontua; conferido à mão no YAML de 14/dez (`default` vazio e a lacuna explicada na `description`) | — |
| P40 | **fechado**: o fim da geração de 14/dez registra que o documento segue os 2 erros conhecidos | o fim disser que o documento não os segue |
| P37 | **fechado** (13/dez): instrumento daqui, testado | — |
| P31 | **fechado**: as fontes da busca são as do rulesbank (13/dez), e o documento medido em 14/dez não tem erro | — |
| P31 (resto) | **não é erro**: a escolha por similaridade no Planner e nas passadas do Reflector sobre o documento é uma ideia de melhoria, sem efeito visto | uma geração mostrar contexto errado num desses nós |
| P39 | **fechado**: feito e testado; nenhuma geração teve regra em disputa, então não foi exercido | uma regra em disputa for descartada |
| P41 | **fechado**: as causas de oscilação achadas (`operationId`, `from`, `x-ai-generation`, composição do `Resource`, `CmNotificationTypes`) estão consertadas; a última geração não convergiu só por causa do P44 | a revisão oscilar por outra causa |
| P42 | **fechado** (14/dez): erro conhecido e aceito; resolve-se sozinho | ficar frequente, ou o campo chegar ao documento |
| P43 | **fechado**: visto nas três gerações de 14/dez | — |
| P44 | **aceito**, com cuidado, por decisão do usuário: já aconteceu algumas vezes | tirar media types do documento final; o caminho está na entrada |
| P45 | **feito** (15/dez): cada erro conhecido diz a sua MnS; a conferência numa geração está em "Em aberto" | o aviso falso voltar |
| P46 | **fechado** (15/dez): a versão da capa é o padrão, e `--info-version` escolhe outra | — |
| P47 | **feito** (15/dez); a causa de o Reflector ter dito "não tem regra" não foi achada; a conferência está em "Em aberto" | um schema definido por regra sumir do documento |
| P28 | **não é erro**: a errata do usuário é uma função planejada e adiada | quando o usuário decidir fazê-la (PLANO, passo 3) |
| P21 | **fora do escopo**: só acontece com documento legado, e o projeto não usa legado | o legado passar a ser usado |
| P8, P9 | **não são erro**: duas checagens de guarda; o erro que elas pegariam nunca apareceu | o erro aparecer numa geração |
| MnS obrigatória | **feito** (15/dez), pedido do usuário: sem `--target` e sem a MnS no banco, a geração para antes de qualquer chamada ao LLM; testado sem LLM | — |
| P25 | **feito** (15/dez): README, NODES.md, `.env.example` e as docstrings descrevem o desenho atual. Duas notas de configuração ficaram como estão, porque não causam erro: o `MODEL` padrão em `settings.py` é `gpt-4.1-mini` (o `.env` dá o modelo das medições), e o Planner usa `with_structured_output` sem `method="function_calling"` | alguma delas causar erro |

Também não é defeito: a medição é de **uma** execução, de **uma** MnS, com um juiz ainda não
calibrado por uma pessoa (a calibração é do `openapi_analysis`).

---

## P8 — Convenção de nomes entre chave de callback e nome de schema — não é erro (15/dez)

**Estado:** aberto, não iniciado.
**Origem:** `openapi_rulesbank/docs/problems/02_Problems_ProvMnS_LEGACY_ate_20261107.txt` §3.7, verificado lá contra
cinco YAMLs.

As duas formas convivem no mesmo documento e **não são a mesma string**:

| | forma | exemplo |
|---|---|---|
| chave do callback | lowerCamelCase, siglas preservadas | `notifyMOIAttributeValueChanges` |
| nome do schema | UpperCamelCase, siglas normalizadas | `NotifyMoiAttributeValueChanges` |

O generator recebe as duas do banco e não as reconcilia. Se escrever a chave com
a forma do schema, ou o `$ref` com a forma da chave, a referência não resolve e
vira mais um caso de P2.

É regra de **forma**, não de conteúdo: não depende de que serviço ou tipo seja, e
por isso cabe numa checagem determinística sobre o documento montado — comparar
as duas grafias ignorando caixa e apontar quando a que foi escrita não é a que
aquela posição pede.

**Lado do banco (10/nov):** com a errata, o banco de 09/nov traz as duas formas
certas (N.19 e grafias da errata lá: chaves `notifyMOI…`, schemas `NotifyMoi…`).
O risco daqui continua sendo o generator trocar uma pela outra ao escrever. A
checagem não foi feita.

**Execução de 25/nov (11/dez):** as grafias saíram certas (chaves `notifyMOI…`, schemas
`NotifyMoi…`, todos os `$ref` resolvem), e a análise não acusa nada disso. A checagem
continua útil como guarda e fica para depois (PLANO, "Depois").

---

## P9 — `$ref` de resposta de erro apontando para o schema de sucesso — não é erro (15/dez)

**Estado:** a origem foi eliminada no banco; a checagem daqui não foi iniciada.
(Não confundir com o "P9" do rulesbank, que é o conserto dessa mesma origem.)

**Lado do banco (10/nov):** a regra que produzia isto (o corpo de **sucesso** sem
código posto em `default`) foi corrigida lá (P9 de lá; D.1/N.25, 08/nov): corpo de
resultado sem código não gera regra, e corpo de erro sem código vai para `default`
com o tipo de erro. No banco de 09/nov, o PUT (162) não tem `default` de sucesso. A
checagem determinística abaixo continua útil como guarda: o Patcher ou a correção
podem produzir a mesma troca sem regra que a peça.
**Origem:** `openapi_rulesbank/docs/problems/02_Problems_ProvMnS_LEGACY_ate_20261107.txt` §3.19(c).

A resposta `default` do PUT saiu com `$ref` para o schema do próprio recurso,
onde o alvo tem o schema de erro do documento importado. É erro de conteúdo, não
de degradação: o endereço está certo e o valor aponta para outra coisa.

O que o torna detectável sem saber nada da spec: **a resposta de erro de uma
operação não referencia o mesmo schema que o corpo de sucesso dessa operação.**
São contratos diferentes por definição. É candidato do Reflector, determinístico.

**Execução de 25/nov (11/dez):** nenhuma resposta de erro aponta para `Resource` nem para
outro schema de sucesso; a análise não acusa nada disso. A checagem fica para depois
(PLANO, "Depois").

---

## P21 e P25 — Achados da leitura do código (10/nov/2026) que seguem abertos

**Estado (11/dez):** dos achados de 10/nov só P21 e P25 seguem abertos. P17–P20, P22–P24 e
P26 estão em Resolvidos, com a nota de origem do grupo.

### P21 — Regra anexada a uma operação `keep`/`discard` nunca é escrita — fora do escopo (15/dez)

**Estado (11/dez):** aberto, latente (só com legado; as execuções rodam sem). Com o P32, a
Phase C e a Phase B2 saíram, e as peças de schema, segurança e callback são escritas por conta
própria; o que resta é o `attach` da Phase A, que ainda pode anexar regras de operação a uma
operação `keep` ou `discard`, e o Patcher a pula (`patcher.py`, "keep or discard"). O texto
abaixo é de 10/nov.

Com legado, o Pass 1 produz operações `keep`, e o Patcher as pula sem chamar o LLM
(`patcher.py:611`). Mas o fallback da Phase C (anexar à operação `[0]`), a Phase B2
(segurança em todas) e os `attach` das Phases A e C podem cair numa delas, e as
regras somem sem registro. Hoje está latente, porque as medições rodam sem legado.

### P25 — Documentação de apoio descreve o desenho antigo — feito (15/dez)

**Feito (15/dez).**
- `README.md` reescrito: o que o pacote faz, a CLI com os argumentos (o `--target`
  obrigatório e o `--info-version`), o Qdrant obrigatório, o `x-ai-generation`, os erros
  conhecidos, o uso como biblioteca, os testes e o `eval`.
- `NODES.md` reescrito: o que cada nó faz hoje, os dois laços, as garantias em código e onde
  mexer.
- `.env.example`: dizia que o RAG era opcional e citava a `QDRANT_COLLECTION`, que não é mais
  lida. Agora diz que o Qdrant é obrigatório e mostra as variáveis das coleções.
- Docstrings: `__init__.py`; `graph/state.py`, com quem escreve cada campo e os campos que
  sobraram do primeiro desenho; `ValidationVerdict`, que nenhum nó usa; e o Reflector, que
  dizia rodar uma vez.
- Já estavam resolvidos antes, conferido no código: o passo "On retry" e o
  `_build_correction_task` do Patcher não existem mais, e o Planner não fala mais em "três
  destinos".
- Não mexido, porque não causa erro: o `MODEL` padrão (`gpt-4.1-mini`) e o
  `with_structured_output` do Planner sem `method="function_calling"`. Os campos sem
  consumidor continuam no código; só a documentação diz isso.

O texto abaixo é de 11/dez.

**Estado (11/dez):** aberto. Só as docstrings de `graph/state.py` e
`graph/openapi_gen_graph.py` foram atualizadas com o P32; o resto da lista abaixo não foi
conferido de novo.

- `README.md` diz que "todos os nós exceto o loader são stubs" e que os prompts
  estão "a preencher". Não mostra a CLI `main` nem o `eval`;
- `NODES.md` descreve stubs, retry por operação e constantes que não existem mais
  (`MAX_OP_ITERATIONS`, `VALIDATION_ERROR_THRESHOLD`);
- docstrings: `graph/state.py` e `__init__.py` ainda falam em retry por operação;
  o passo 5 do Patcher ("On retry") e o `_build_correction_task` são inalcançáveis,
  porque o modo de construção só roda com `validation_errors` vazio; os campos
  `reflected_fragment` e `validated_fragments_by_op` e o `ValidationVerdict` não
  têm consumidor; o Validator preenche `missing_rules: []` por herança; o Planner
  fala em "três destinos" e lista quatro;
- configuração: `MODEL` tem como padrão `gpt-4.1-mini` (as medições usam o luna); o
  Planner usa `with_structured_output` sem `method="function_calling"`, diferente
  dos outros nós;
- o RASTREIO, em "O que ainda falta", ainda diz que o Reflector e o Validator são
  stubs (são implementados desde 23/ago). Esse trecho fica como registro histórico,
  e a nota de 10/nov lá corrige;
- *(11/dez)* nada da documentação de apoio descreve o desenho do P32: o plano de peças
  (`TargetOperation.kind`), o `utils/pieces.py` que põe cada peça no endereço, a
  conferência por peça com uma nova tentativa e a correção por edição (`set`/`remove`,
  `where`, `value`). O README e o `NODES.md` devem descrever isso, e não só deixar de
  descrever os stubs.

---

## P28 — O generator não tem errata do usuário — não é erro, adiado (15/dez)

*Era o grupo P27–P29; P27 e P29 estão em Resolvidos (11/dez).*

**Estado (11/dez):** decidido (24/nov), adiado por decisão do usuário (PLANO, passo 3). É a
única via para o `required` com `value` que vem do banco fechado (decisão 1 do P33). Desde o
P32 a Phase C não existe, o Patcher escreve por peça e a correção é por edição: onde o texto
abaixo cita a Phase C ou "construção e correção", vale o desenho novo.

O rulesbank tem `--aux`: um ou mais arquivos markdown com texto livre, cada um cortado em
16.000 caracteres, num bloco único (`ERRATA_BLOCK`, `prompts/user_context.py` lá) que entra
igual em todos os prompts que decidem uma regra. Uma regra que segue a errata nunca é
julgada de novo contra o texto. Aqui não havia entrada nenhuma: o `main.py` só tem
`--spec-doc`, `--rules-bank`, `--target`, `--legacy-openapi` e `--output`.

**Decisões do usuário (24/nov):**

1. **A errata é lida por LLM, como no rulesbank.** Foi descartado um formato fixo que o
   código lesse direto (por exemplo uma seção `## Error responses` com `form: ranges`): o
   usuário pode errar o formato, e essa é a falha mais fácil de acontecer. Também foi
   descartada uma chamada extra que traduzisse a errata numa instrução estruturada (é a
   chamada que o rulesbank descartou em 13/nov: uma decisão nova que falha sem aviso).
2. **Todos os nós com LLM leem a errata:** Loader (capa e `servers`), Planner (Pass 1,
   Phase A, Phase C), Patcher (construção e correção), Reflector e Validator. Com um alcance
   parcial, um nó que não vê a errata "corrige de volta" o que veio dela: foi o que
   aconteceu no rulesbank em 09/nov (o Reflector marcou o 204 do PATCH, que vinha da
   errata, por não estar na seção).
3. **Cada prompt tem uma versão com errata.** Para não manter duas cópias à mão (são uns
   10 prompts, e um conserto feito num e esquecido na cópia é o padrão que já se viu aqui),
   o código monta a versão com errata como o prompt de hoje mais um bloco comum. Sem
   errata, o prompt fica exatamente como está.
4. **Precedência:** a errata do usuário é sempre a maior. Depois: banco de regras > texto
   da spec > YAML legado > convenções.
5. **O YAML tem de sair válido.** A validade (forma OpenAPI 3.0, `$ref` local com alvo,
   regras semânticas; `utils/openapi_validity.py`) não é uma fonte na precedência: é uma
   exigência sobre o resultado. Uma entrada da errata que deixaria o YAML inválido não é
   aplicada dessa forma; o gerador escreve a forma válida mais próxima, se houver, e
   registra no `x-ai-generation` o que não pôde ser aplicado e por quê.

**As respostas de erro com errata (P27).** A tabela continua rodando. Sem errata, as
regras que ela deixa de fora não chegam ao Patcher, como hoje. Com errata, elas não são
apagadas: vão ao Patcher marcadas como postas de lado pela convenção, para escrever só se
a errata pedir. Se a errata não falar de respostas de erro, vale a convenção; se pedir os
ranges, o Patcher os escreve, e o Reflector, que também lê a errata, aceita. O
`x-ai-generation` registra os arquivos de errata usados e as regras postas de lado que o
Patcher escreveu.

**Dois avisos do rulesbank que entram no desenho:**

- **N.38b lá:** com a errata em todos os prompts, as renomeações de tipo foram aplicadas
  também aos nomes das notificações. O bloco diz que cada entrada vale só para o que nomeia.
- **A errata é a do generator.** A do rulesbank não vem para cá: o banco já a aplicou, e
  ela seria aplicada duas vezes.

As checagens em código (shape, validade, serialização, lacunas declaradas) continuam; os
candidatos que geram são julgados pelo Reflector já com a errata, menos a validade, que
vale sempre.

---

## P31 — O contexto que os modelos recebem é, em boa parte, errado ou ruído — fechado (15/dez)

*Era o grupo P30–P32; P30 e P32 estão em Resolvidos (11/dez).*

**Estado (11/dez): aberto em parte.** O P32 resolveu, conferido no código:

- **Patcher:** recebe as cláusulas de origem das regras da peça, pelo número da cláusula; a
  busca por similaridade só entra quando nenhuma cláusula é achada. A referência OpenAPI vem
  pelo construto da peça;
- **Phase C:** saiu;
- **nome de schema:** o padrão aceita `-` e `.`;
- **`parsed_spec_sections`:** passou a ser lido pelo Patcher;
- **Reflector, revisão por operação:** usa o mesmo contexto que o Patcher recebeu para aquela
  operação.

Continua como em 24/nov, sem efeito medido em 25/nov:

- **Planner, Pass 1 e Phase A:** a spec vem por similaridade, com a consulta
  "MÉTODO path — dois `source_name`" (`_rag_query`);
- **Reflector, passadas sobre o documento inteiro** (schemas e documento), e o contexto de
  reserva da revisão por operação: similaridade com "até 4 operações e 4 nomes de schema"
  (`document_rag_context`), k=6. O Validator não usa a spec, só a referência OpenAPI.

Se vale trocar esses dois pela cláusula de origem, como no Patcher, depende de um efeito que
ainda não foi visto. Fica em "Depois" no PLANO.

**As specs citadas (11/dez) — entra no plano (PLANO, passo 6.5).** O contexto de uma peça é a
cláusula de origem das regras, mas o que a cláusula **cita** de outra spec não chega: a
12.1.1.4.1a.4 diz que `op`, `path` e `value` seguem o "3GPP JSON Patch format (TS 32.158
[15])", e é a 6.3.3 da 32.158 que diz "When removing a secondary resource, the "value" property
is absent". O dado existe: a `3gpp_rel18_all` tem todas as séries (a 32.158 com 141 trechos);
o generator só consulta a `3gpp_rel18_28` (`QDRANT_COLLECTION`). O rulesbank já faz isso
(`tools/rag_tools.py` lá): o corpus é a primeira coleção que existir de
`["3gpp_rel18_all", "3gpp_rel18_28"]`; a spec processada sai inteira do corpus, porque o texto
dela vem da coleção própria; a spec citada é buscada pelo número (`spec_number_of`: "TS 32.158
[15]" → `32158`) como filtro, e as regras de projeto também com `annex: False`. Lá quem acha as
citações é uma chamada de LLM (Fase 1 do analisador); aqui o código acha, porque a cláusula de
origem já está na mão. Alcance: as peças do Patcher, o passo de `servers` e a revisão por
operação (que usa o contexto da peça). **Não muda a precedência:** a spec citada é contexto, e
a regra do banco continua acima dela (decisão 1 do P33).

**Antes (24/nov):** conferido com as buscas reproduzidas com as mesmas consultas da execução.

| Onde | O que recebe | Evidência |
|---|---|---|
| Patcher, trechos da spec | 4 trechos do corpus da série 28 inteira, pela consulta "método path — dois nomes" | PUT e PATCH: trechos da **TS 28.831** (relatório técnico, propostas de CR para `modifyMOIAttributes`); GET e DELETE: o mapeamento **YANG/Netconf** (12.1.3), não a solução REST. Nada sobre os schemas que a chamada escreve |
| Planner, referência OpenAPI | consulta com o nome 3GPP ("Resource", "Insert", "GET /{className}={id} — getMOIAttributes") | para "Resource" volta o *External Documentation Object*; 16 a 20 mil caracteres sem relação em cada uma das ~20 chamadas da Phase A e da Phase C |
| Phase C | um LLM decide quais operações usam um schema | errou o `NotifyEvent` ("no operation claims it"), que a regra do callback `notifyEvent` do PUT referencia |
| A spec da execução | o Loader tem todas as seções normativas (`parsed_spec_sections`) e um índice próprio | só a capa e o `servers` usam; o `parsed_spec_sections` não é lido por nenhum nó |
| Nome de schema | `_rule_group_key` aceita `[A-Za-z0-9_]+` | um nome com `-` ou `.` (os NRM têm `resources-nrNrm`) não é agrupado: a regra vira `unplaced-rules` |

**Não está adaptado à forma nova do RAG.** O `qdrant_3gpp_rag` indexa por trecho
`spec_number`, `clause`, `defines` e `annex` (por exemplo, `MoiChange` definido em
12.1.1.4.1a.4, `CorrelatedNotification` em 12.1.1.4.1a.3). E **cada regra traz a cláusula de
origem** (`section_title`, "12.1.1.4.1a.3 Type CorrelatedNotification") e a frase
(`rule_text`); ao Patcher só chega a frase. O contexto exato de uma chamada são as cláusulas
de origem das regras que ela recebe, que o generator já tem pelo número, sem busca por
similaridade.

**Junto com o tamanho:** cada chamada do Patcher recebeu as regras da operação somadas às de
todos os schemas ligados a ela pela Phase C (GET 49, PUT 70, PATCH 54, DELETE 15: 188
entregas para 118 regras; o mesmo schema a 3 ou 4 chamadas), e o documento inteiro como
"document so far".

---

## P33–P38 — A execução de 25/nov medida pelo `openapi_analysis` (11/dez/2026)

### P33 — O resultado da medição e os 7 erros — fechado (15/dez)

**Estado:** medido (11/dez). Os 7 erros têm causa achada; os consertos estão no PLANO, passo
6. Os números estão em "Execução de referência".

A medição é a do analysis, com as decisões dos dois `RULES` de lá
(`openapi_analysis/docs/RULES_rules_bank.md` e `RULES_generator.md`): parâmetros
identificados por (`in`, `name`); `enum` e `required` comparados como conjuntos; a expressão
de um callback é um campo; prosa nunca é erro; `operationId` só no gerado é extra útil; um
schema `{}` é equivalente. O juiz ainda não foi calibrado por uma pessoa (é tarefa do
analysis).

| # | Onde | Veredito | Causa | Entrada |
|---|---|---|---|---|
| 1 | `MoiChange.required` com `value` | errado | a regra do banco pede assim; TS 32.158 §6.3.3 e o exemplo de `remove` dizem que não | R3; P40 (erro conhecido) |
| 2 | `PatchItem.required` com `value` | errado | idem | R3; P40 |
| 3 | `notifyMOICreation`: `application/json: {}` | errado | a regra só nomeia o schema em `openapi_mapping.references`, que o Patcher não recebe | P34 |
| 4 | `notifyMOICreation`: `requestBody.required` | faltando | o guia manda; o modelo escreveu em 3 dos 5 callbacks; a revisão pediu, a edição não achou o lugar | P35, P36 |
| 5 | `notifyEvent`: `requestBody.required` | faltando | idem | P35, P36 |
| 6 | `notifyMOICreation`: `$request: {}` | extra errado | o `_set_at` criava os passos que faltavam (rodada 3); consertado em `d56b0e2`, fica no YAML até gerar de novo | P36 |
| 7 | `notifyEvent`: `$request: {}` | extra errado | idem | P36 |

**Conferido no YAML, além da análise:** 0 schemas inventados e 0 `$ref` locais sem destino;
nenhuma chave de relatório; `NotifyEvent` completo (`allOf`, `required [specificProblem]`);
`Resource` com o `oneOf` montado e o `additionalProperties` no membro `object`; parâmetros do
GET na operação e DELETE só com `scope` e `filter`; só `default` nos 4 métodos e `4XX` +
`5XX` nos 5 callbacks (P27); grafias de chave e schema certas (P8); nenhuma resposta de erro
apontando para schema de sucesso (P9).

**Decisões do usuário** (registradas em 11/dez; todas tomadas em 11 e 13/dez, depois da
investigação de cada uma):

1. **`required` com `value` em `MoiChange` e `PatchItem`** (erros 1 e 2) — **decidida (13/dez):
   é erro conhecido, corrigido pelo documento de erros conhecidos (P40).** O erro está no banco:
   a regra põe `value` no `required` porque a tabela marca "M", que é qualificador de suporte,
   não presença (TS 32.158 §6.3.3: "When removing a secondary resource, the "value" property is
   absent"; o oficial dá `[op, path]` e `[notificationId, op, path]`). O usuário aceitou esse
   resíduo no rulesbank (04, N.8, 18/nov), o banco está fechado, e o analysis o decidiu como
   errado (`RULES_rules_bank.md` §5.8). A precedência continua valendo: ela ordena decisões, e
   isto é erro conhecido. *Antes (13/dez, mais cedo): "vale a precedência; os 2 erros ficam até
   a errata" — substituída.*
2. **`$` na chave do callback** (P15) — **decidida (11/dez): com `$`, por regra explícita no
   guia.** A chave é a expressão da regra escrita na gramática do OpenAPI (`$request.…`); se a
   regra a traz sem `$`, ele é acrescentado. O exemplo do prompt deixa de ser a fonte. Motivo e
   evidência no P15.
3. **`requestBody.required`** (P35) — **decidida (11/dez): não há o que decidir.** O guia já
   manda `required: true` salvo regra que diga opcional, e isso concorda com 28 dos 29 corpos
   dos YAMLs oficiais. O modelo não cumpriu em 2 callbacks, e a correção se perdeu (P36).
   Ajustada pelo usuário: o código do Patcher completa o campo; o Reflector e o Validator não o
   cobram. Evidência no P35.
4. **Conferência rápida** (P37) — **decidida (11/dez): alinhar só o barato e nunca citá-la
   como medida.** É uma conferência local e grátis entre execuções; a medida é a do analysis.
   O propósito ficou escrito no próprio módulo (`eval/comparison.py`). Detalhe no P37.
5. **`servers` com `default` vazio** (P38) — **decidida (11/dez): manter o vazio, com a lacuna
   explicada na `description` da variável.** Detalhe no P38.

### P34 — O Patcher não recebe o schema que a regra nomeia em `references` — fechado (15/dez)

**Estado:** feito (13/dez), não medido: a linha `references` no bloco da regra (PLANO, passo 6, "Feito em 13/dez"). *Antes: aberto (11/dez), causa achada no código.*

O `_build_rules_block` (`nodes/patcher.py`) passa ao modelo o texto da regra e
`openapi_object`, `openapi_field` e `openapi_value` do mapeamento, mas não
`openapi_mapping.references`. No banco de 18/nov, as 11 regras de `request_body` (6, 17, 18,
21, 22, 30–35) têm como valor só o media type (`application/json`) e nomeiam o schema **só**
em `references` (`[{file: '', schema_name: 'NotifyMoiCreation'}]`). Em 10 delas o modelo
acertou o `$ref` pelo texto da regra ou pela cláusula; no `notifyMOICreation` escreveu
`application/json: {}` (erro 3 do P33). Nada no prompt dá o schema; é sorte.

É genérico: qualquer regra cujo destino está em `references` perde essa informação, em
qualquer MnS. O conserto é passar `references` no bloco da regra, como os outros campos do
mapeamento.

### P35 — `requestBody.required`: o guia manda, o modelo não escreveu em 2 callbacks — fechado (15/dez)

**Estado:** feito (13/dez), não medido (`utils/request_body.py`). Decidido em 11/dez (decisão 3 do P33, ajustada pelo usuário): **o código do Patcher
completa `required: true`; o Reflector e o Validator não cobram o campo** (PLANO, passo 6.3). *O diagnóstico de antes ("sem regra, a decidir") estava errado.*

O oficial escreve `required: true` no corpo dos 5 callbacks. O modelo escreveu em 3
(`notifyMOIDeletion`, `notifyMOIAttributeValueChanges`, `notifyMOIChanges`) e não em 2
(`notifyMOICreation`, `notifyEvent`), e a análise julga os dois que faltam como perda.

**O que se apurou (11/dez):**

- **norma OpenAPI 3.0.1** (*Request Body Object*): `required` é opcional e, ausente, vale
  `false`;
- **spec:** não diz que o corpo é obrigatório. A coluna "S" das tabelas de request body
  (12.1.1.3.2.1.3.1-2, 12.1.1.3.2.4.3.1-2) é o qualificador de suporte do tipo, não a presença
  do corpo: o `NotifyEvent` é "O" e o oficial escreve `required: true` nele também;
- **YAMLs oficiais:** 28 dos 29 corpos têm `required: true` (ProvMnS v17.5, v17.7, v18.2;
  FaultMnS, PerfMnS, FileDataReporting, StreamingData); a exceção é um PATCH da FaultMnS;
- **o guia daqui já tem a convenção:** `schemas/rule_types.py`, `request_body`: "Mark it
  `required: true` unless a rule says the body is optional". O guia chega a todas as peças
  (`rule_type_guide` no prompt do Patcher). Nenhuma regra do banco traz `required`, e não
  precisa: é convenção do generator, coerente com o 3GPP e geral;
- **a revisão pegou:** na rodada 1 o Validator pediu `required: true` no `notifyMOICreation`
  (log, 00:56:23), junto com o `$ref NotifyMoiCreation` (erro 3). As edições caíram em "could
  not set", porque o lugar veio com a chave entre aspas (P36).

**Solução (decisão do usuário, 11/dez):** ao pôr a peça, o código do Patcher completa
`required: true` num `requestBody` que não o tem, quando nenhuma regra diz que o corpo é
opcional — a convenção que o guia já dá, aplicada em código, sem chamada nova. O Reflector e o
Validator não cobram esse campo: o código o garante, e uma rodada de correção só para ele não
compensa. Determinístico e geral. Os erros 4 e 5 deixam de depender do P36 (o 3 depende do P34
e, pelo laço, do P36).

### P15 (reaberto 11/dez) — A chave do callback: o `$` vinha do exemplo do prompt — fechado (15/dez)

**Estado:** feito (13/dez), não medido. Decidido em 11/dez (decisão 2 do P33): **com `$`, por regra explícita no guia.** A
fazer (PLANO, passo 6.4). A entrada antiga do P15 está em Resolvidos, no P11–P16.

O banco escreve a chave sem `$` (`{request.body#/notificationRecipientAddress}`), e o gerado
saiu com `$` nos 5 callbacks. **A causa é o nosso prompt:** a tarefa da peça de callback
(`patcher_prompts.py`, `_TASKS["callback"]`) dá como exemplo
`{ "{$request.body#/notificationRecipientAddress}": … }`, e o modelo seguiu o exemplo, não a
regra. Hoje o resultado depende de qual dos dois o modelo segue.

**O que se apurou (11/dez):**

- **norma OpenAPI 3.0.1:** a chave de um *Callback Object* "is a runtime expression"; pela
  ABNF de *Runtime Expressions*, `expression = ( "$url" | "$method" | "$statusCode" |
  "$request." source | "$response." source )`, e uma expressão é embutida numa string entre
  `{}`. O exemplo de callback da norma é `{$request.body#/id}`. Sem o `$`,
  `{request.body#/…}` não é expressão pela norma;
- **3GPP:** todos os YAMLs oficiais conferidos escrevem sem `$` (60 ocorrências: ProvMnS,
  FaultMnS e FileDataReporting, todas as versões); a 28.532 só traz a expressão no anexo,
  também sem `$`. É convenção de fato do 3GPP, fora da gramática;
- **validador:** aceita as duas (não confere a chave); o oficial e o gerado são válidos;
- **análise de 11/dez:** julgou a forma com `$` **melhor** que a oficial.

**Solução:** o guia diz que a chave do callback é a expressão que a regra dá, escrita na
gramática do OpenAPI (`$request.…`, `$response.…`), e que, se a regra a traz sem `$`, ele é
acrescentado; nada mais da expressão muda (o campo e o ponteiro vêm do banco). O exemplo do
prompt fica coerente com essa regra e deixa de ser a fonte dela. Vale para qualquer spec e
qualquer expressão. Teste: o texto do guia chega à peça de callback; uma regra sem `$` e uma
com `$` dão a mesma instrução. **O custo:** o documento fica diferente da convenção de fato do
3GPP nesse ponto.

### P36 — A correção não acha o lugar quando o Validator o escreve diferente — fechado (15/dez)

**Estado:** feito (13/dez), não medido: o código acha a chave com aspas ou sem as chaves; os pedidos de serialização são descartados pelos prompts (ver a nota no PLANO, passo 6, sobre as aspas dos códigos de status). *Antes: aberto (11/dez).* **É o conserto de maior efeito do passo 6:** na rodada 1 a
revisão pediu exatamente as correções dos erros 3, 4 e 5 (o `$ref` do corpo do
`notifyMOICreation` e o `required: true` dos dois callbacks), e todas caíram em "could not set"
por causa do lugar entre aspas. O `$request: {}` está consertado no código (`d56b0e2`), mas fica
no YAML de 25/nov até gerar de novo. Conserto do resto no PLANO, passo 6.

Na execução de 25/nov o laço não convergiu (3 rodadas, 10 correções pendentes) por três
motivos, todos da forma do `where`, não do conteúdo:

- **o lugar entre aspas:** na rodada 1, 12 das 13 correções vieram com a expressão do callback
  entre aspas simples (`'{$request.body#/…}'`); o código não achou a chave e não mexeu (certo,
  mas a correção se perdeu);
- **o lugar sem as chaves:** na rodada 3 o Validator escreveu `$request.body#/…` sem `{}`; o
  `_set_at` de então criou os passos que faltavam e deixou `$request: {}` (erros 6 e 7 do
  P33). Desde `d56b0e2` uma edição só cria o último passo, e esse caso é recusado; a correção
  continua perdida;
- **correções de serialização:** as 10 pendentes da última revisão pedem "pôr `4XX` entre
  aspas", que é questão do YAML escrito (o `yaml.dump` já decide isso), não do documento.

A forma do conserto (o código reconhecer a chave existente com ou sem aspas/chaves; o
Validator receber as chaves exatas do lugar; descartar pedidos de serialização) se decide no
passo 6, com teste.

### P37 — A conferência rápida diverge dos critérios do analysis — fechado (13/dez)

**Estado:** feito (13/dez): conjuntos e (`in`, `name`); no YAML de 25/nov, 77% → 88% de contrato (só ordem; não é medida). Decidido em 11/dez (decisão 4 do P33). O propósito do
módulo já está escrito na docstring de `eval/comparison.py` (11/dez).

**É só local:** nada no pipeline importa o `eval` (`eval/__init__.py`); roda à parte
(`python -m openapi_generator.eval gerado.yaml referência.yaml`) e no teste
`tests/eval/test_comparison.py`, sem LLM. Serve para comparar uma execução com a anterior antes
de pagar a medição. **Nunca é citada como medida**; a medida é a do `openapi_analysis`.

**Decisão:** alinhar só o barato: comparar `enum` e `required` como conjuntos e os parâmetros
por (`in`, `name`), com teste. O resto do critério do analysis (equivalências, prosa) precisa
de juiz e fica lá.

O `eval/comparison.py` compara listas por posição: parâmetros pelo índice (não por `in` e
`name`), e `enum` e `required` como listas ordenadas. Os `RULES` do analysis decidem o
contrário. Por isso dá 77% no YAML de 25/nov, quando a análise dá 97,6%; quase toda a
diferença é ordem. Os dois indicadores não se contradizem: o da conferência rápida mede outra
coisa. Ou ela passa a comparar como o analysis, ou deixa de ser citada como número.

### P38 — `servers` com `default` vazio nas variáveis — fechado (15/dez)

**Estado:** feito (13/dez), não medido (`explain_empty_defaults`). Decidido em 11/dez (decisão 5 do P33): **manter o `default` vazio e explicar a lacuna
na `description` da variável.** A fazer (PLANO, passo 6.8). Fica fora do placar do analysis,
que não pontua o cabeçalho.

O cabeçalho do documento (`info`, `servers`) não entra no placar do analysis, mas o juiz julga
cada campo. No YAML de 25/nov:

| Variável | Oficial | Gerado | Juiz |
|---|---|---|---|
| `MnSRoot.default` | `http://example.com/3GPPManagement` | `''` | **errado**: a 4.4.2 da TS 32.158 diz que `MnSRoot` tem esquema, autoridade e raiz, e um vazio muda a URL padrão |
| `MnSVersion.default` | `XXX` | `''` | indeciso: a spec dá exemplos (`v1500`), não um valor |
| `URI-LDN-first-part.default` | `''` | `''` | igual |

O vazio é **de propósito**: o prompt do passo de `servers` (`patcher_prompts.py`, "Leave a
variable's `default` empty unless the text states a value") proíbe inventar host ou versão, e
o `http://example.com/…` do oficial não está no texto da spec. O OpenAPI 3.0 exige um `default`
e aceita a string vazia; o documento é válido.

**O que se apurou (11/dez):**

- **norma OpenAPI 3.0.1** (*Server Variable Object*): `default` é obrigatório e é o valor usado
  na substituição; a string vazia é válida;
- **spec 28.532:** as três variáveis só remetem à 4.4.2 da TS 32.158, sem valor;
- **TS 32.158, 4.4.2** (lida numa cópia local, Rel-17 h60): `{MnSRoot} := {scheme}://
  {URI-DN-prefix}/{root}`; dá só exemplos (`http://operatorA.com/3gppManagement/ProvMnS/v1600/…`);
  `MnSVersion` é segmento opcional (exemplos `v1500`, `v1600`);
- **YAMLs oficiais:** todos usam valores de documentação: `MnSRoot`
  `http://example.com/3GPPManagement` (domínio reservado para exemplos), `MnSVersion` `XXX` (um
  usa `''`). Não vêm da spec;
- **a 32.158 está indexada, mas o generator não a consulta:** ela está na `3gpp_rel18_all`
  (141 trechos, só a versão `32158-h60`, com a 4.4.2 e a 6.3.3), e o generator só busca na
  `3gpp_rel18_28` (`QDRANT_COLLECTION`), que não a tem; o passo de `servers` só vê "See clause
  4.4.2". Corrigido em 11/dez (antes eu tinha dito que ela não estava indexada). O plano passa a
  consultar as specs citadas (P31, PLANO passo 6.5); isso não muda esta decisão, porque a 4.4.2
  dá só exemplos, mas a `description` pode passar a citar a cláusula lida.

**Decisão:** manter a regra de não escrever valor que a spec não dá (copiar o
`http://example.com/…` seria embutir uma convenção do 3GPP que o generator não deriva), e o
código acrescentar à `description` de cada variável com `default` vazio uma frase fixa: a spec
não dá o valor, que depende da instalação — como o `placeholder_servers` faz para o servidor
inteiro. Frase fixa, escrita pelo código, para ser lida como a ferramenta falando. **Custo:** a
URL padrão continua `/ProvMnS//…` (o juiz chama o `MnSRoot` vazio de errado, fora do placar).

Também fora do placar, e **não é defeito** pelos `RULES` do analysis (prosa): faltam as
`description` dos 5 parâmetros de query do GET e do corpo do PATCH.

---

## P39 — A nota das regras do banco (13/dez/2026)

### P39 — Regra reprovada pelo banco é descartada pela nota, e a nota é lida do campo errado — fechado (15/dez)

**Estado:** feito (13/dez), não medido: sem `drop`; a nota lida de `reflector_score`; o modelo registra a decisão sobre cada regra em revisão (`disputed`).

O `_rule_verdict` (`nodes/patcher.py`) decide como cada regra entra no prompt:

- regra que passou na validação do banco: `ok`, qualquer que seja a nota;
- regra reprovada (incluída à força pelo banco): **descartada** (`drop`, nunca chega ao prompt)
  se o banco sugeriu descartar, ou se foi marcada (`reflection_flagged`) com nota abaixo de
  `RULE_RESCUE_CONFIDENCE` (0,7); senão `review` (vai como DISPUTED, com a objeção e o
  raciocínio, e o modelo decide).

Dois defeitos:

1. **Descartar está errado** (decisão do usuário, 13/dez): uma regra com nota baixa é para ser
   revista, e o Patcher decide se inclui; não é para sumir antes de alguém a ver;
2. **a nota é lida de `reflection_confidence`**, mas o banco grava `reflector_score`: nenhuma
   das 126 regras do banco de 18/nov tem o campo lido, então a nota é sempre "sem nota". Hoje
   sem efeito, porque as 126 passaram na validação (a nota só é olhada nas reprovadas).

**A nota do banco não indica acerto** (banco de 18/nov): `PatchItem.required` com `value` tem
1.0 e não é marcada; `MoiChange.required` tem 0.98 e é marcada só por sugerir dividir a regra;
as duas estão erradas (P33). As notas baixas caem em regras certas: o `filter` do DELETE tem 0.0
(o analysis julgou melhor que o oficial), o PUT 0.25. Por isso as aprovadas continuam `ok`
(decisão do usuário): marcá-las como em revisão convidaria o modelo a tirar regras certas.

**Solução:** o caso `drop` sai; toda regra reprovada vai a `review`, com a nota, a objeção e o
raciocínio; a aprovada continua `ok`. A nota é lida de `reflector_score`, aceitando
`reflection_confidence` se existir.

## P40 — Os erros conhecidos do banco (13/dez/2026)

### P40 — Erros conhecidos do banco: um documento à parte, aplicado sempre — fechado (15/dez)

**Estado:** feito (13/dez), não medido. Formato confirmado pelo usuário (13/dez): estruturado e
aplicado pelo código, em `known_errors/ts_28532.yaml` (detalhe no PLANO, passo 6, "Feito em 13/dez").

**A distinção (do usuário, 13/dez):** a precedência (errata > banco > spec > legado >
convenções) ordena **decisões**, isto é, escolhas entre formas válidas. Um **erro conhecido**
não é escolha: é algo que as decisões do projeto já julgaram errado, com evidência. Corrigi-lo
não passa por cima da precedência, que continua valendo.

**A decisão:**

- **erros conhecidos** ficam num documento à parte, do projeto, versionado (fora de
  `data/inputs/`, que não é versionado), um por spec, escolhido pelo número da spec gerada.
  Entra sempre, sem o usuário passar nada. O código é genérico; o conteúdo é dado, como a
  errata do rulesbank;
- uma entrada só entra com a evidência: a decisão que a julgou (a seção dos `RULES` do
  `openapi_analysis`, ou o item do rulesbank), o texto normativo e o oficial como confirmação.
  Depois da geração, uma checagem confere que o documento seguiu cada entrada;
- **os outros problemas do banco** o usuário olha e corrige na geração pela errata (P28);
- **não se corrige pela spec sozinha** (decisão do usuário, 13/dez): nem correção automática
  nem detecção de contradições pela spec. Motivo: quem leria seria um modelo, e no próprio
  projeto o juiz do analysis errou 16 de 33 julgamentos na revisão de 09/nov antes da revisão
  humana; os revisores do banco leram a mesma spec e deram nota 1.0 ao `value` no `required`;
  e o bloco de presença do N.8 do rulesbank regrediu e foi revertido. A precedência não muda.

**As entradas de hoje** (banco de 18/nov), dos casos decididos em
`openapi_analysis/docs/RULES_rules_bank.md` §5.8 e §5.6:

| Lugar | Correção | Evidência |
|---|---|---|
| `components.schemas.MoiChange.required` | tirar `value` | §5.8 ("errado, TS 32.158 §6.3.3"); 32.158 §6.3.3: "When removing a secondary resource, the "value" property is absent"; oficial `[notificationId, op, path]` |
| `components.schemas.PatchItem.required` | tirar `value` | idem; oficial `[op, path]` |

Os outros casos errados do §5.8 já não chegam ao documento: o `Scope.required` (o banco dá
`[]`, e o generator não escreve lista vazia, P30 C), `className`/`id` repetidos no DELETE e o
`Resource` sem `oneOf` (consertados no banco de 18/nov). A regra geral do §5.6 ("`M` sozinho
não decide": é suporte, não presença) entra só como explicação das entradas, nunca aplicada
sozinha.

---

## P41–P44 — A geração de 13/dez e a investigação do laço (13–14/dez/2026)

### P41 — O laço de correção oscila e não converge — fechado (15/dez)

**O que acontece.** Em 3 rodadas, a correção desfaz e refaz os mesmos lugares, e termina com 1
correção pendente (`Routing → done with 1 fix(es) outstanding`):

| Lugar | Rodada 1 | Rodada 2 | Rodada 3 | No fim |
|---|---|---|---|---|
| `components.schemas.PatchItem.properties.from` | — | removido | posto de volta | presente, como o oficial |
| `paths./{className}={id}.put.operationId` | — | trocado | trocado de novo | `modifyMoiAttributes` |
| `paths./{className}={id}.patch.operationId` | trocado | trocado de novo | — | `patchMoiAttributes` |
| schema do `json-patch` do PATCH (os dois media types) | — | `type` e `items` | o `schema` inteiro | igual ao oficial |

O de 25/nov fez o mesmo com os `operationId` (o PUT para `modifyMoiAttributes`, depois o PATCH
para `modifyMoiAttributesPatch`) e também não convergiu. O oficial não tem `operationId`.

**De onde vem.** Desconhecido. O log desta execução está em INFO e não tem o texto de cada
problema confirmado nem de cada correção, só o lugar; sem isso, qualquer causa seria suposição.

**A fazer: investigar a fundo**, antes de qualquer conserto (PLANO, passo 7.1): uma execução em
DEBUG, lida rodada a rodada, e o log de 25/nov, que está em DEBUG e teve a mesma troca de
`operationId`.

**O que a sonda mostrou (13/dez, noite).** Feita com o grafo e o LLM de verdade
(`tests/investigation/review_loop_provmns.py`), mas com o banco reduzido a 36 regras: o PUT sem
callbacks, o PATCH, os parâmetros de path, `PatchItem`, `PatchOperation` e `Resource`. Foram 34
chamadas e US$ 0,087, com o log em DEBUG (`data/outputs/logs/review_loop_provmns_20261213_215008.log`).
A revisão convergiu em 3 rodadas, sem correção pendente. Não é a execução completa: o
`PatchItem.from` não foi removido, e o P42 não aconteceu. O que se viu, por nó:

- **Patcher (construção).** O PUT e o PATCH saíram com o mesmo `operationId`
  (`modifyMOIAttributes`), porque cada peça é escrita sem ver o nome das outras. Daí vem a troca
  de nomes: nenhuma norma nem regra dá o nome, então cada rodada inventa um diferente, e nada
  torna um nome inventado melhor que outro.
- **Patcher (construção), com o contexto disponível.** O schema do `json-patch` saiu como um
  item, não como lista, e o `additionalProperties` ficou de fora. O contexto para acertar
  estava lá; o modelo errou mesmo assim, e as rodadas seguintes consertaram.
- **Reflector.** Acusou "parâmetro de path não herdado" sem que fosse um erro. A parte que ele
  lê na primeira passada leva só a operação, sem os `parameters` do path, e o prompt não diz
  que a operação os herda. Também levanta de novo, a cada rodada, o erro conhecido do banco
  (P40), porque não recebe a lista dos erros conhecidos. O problema do `json-patch` só apareceu
  na rodada 2: a primeira passada não é exaustiva.
- **Validator.** Pôs o `additionalProperties` na raiz do `Resource` e, na rodada seguinte, o
  moveu para dentro do `oneOf[0]`. Foi uma mudança de lugar, não uma reversão. O prompt dele não
  tem o texto sobre composição que o do Reflector tem.

**O que diz a norma sobre o nome (13/dez).**

- O OpenAPI 3.0.1 deixa o `operationId` opcional e exige só que ele seja único. Para o nome, só
  recomenda seguir as convenções de programação.
- Nenhuma especificação da série 28 ou 32 fala de `operationId`, e nenhum dos 20 YAMLs oficiais
  do workspace o tem. O banco não tem nenhuma regra sobre ele.
- A única convenção escrita da 3GPP é a da série 29 (TS 29.501 §5.3.18, TS 29.122 §5.2.9.13): a
  operação "should be assigned an Operation ID", e os exemplos estão em UpperCamelCase
  (`GetNFInstance`, `UpdateIndSubsc`).

**Decisão (usuário, 13/dez): a opção b2.**

- O Patcher dá o nome uma vez, ao construir a peça.
- O código o põe em UpperCamelCase e o torna único: quando dois nomes coincidem, acrescenta o
  método (`ModifyMOIAttributesPut`, `ModifyMOIAttributesPatch`); se ainda coincidirem, as palavras
  fixas do path.
- Depois disso, a revisão nunca muda o nome:
  - o Validator descarta a correção que o aponta;
  - o Patcher, na correção, põe de volta o nome que uma edição trocou ou apagou;
  - os prompts do Reflector e do Validator dizem que o nome não é problema.

Código: `utils/operation_ids.py`, usado pelo Assembler, pelo Patcher (correção) e pelo
Validator. Teste: `tests/unit/test_operation_ids.py`. Feito e testado (13/dez); falta medir
numa execução real.

**Limitação aceita (usuário, 13/dez): erros com o contexto disponível.** Há erros que o modelo
comete mesmo com tudo o que precisa no prompt, como o `json-patch` escrito como um item e o
`additionalProperties` esquecido. Na sonda e na geração de 13/dez, as rodadas seguintes os
consertaram, e o usuário decidiu deixá-los como limitação conhecida, sem conserto próprio.
Isso não é garantido: se uma execução esgotar as 3 rodadas antes de consertá-los, eles ficam no
documento. Não é o mesmo que os "erros conhecidos" do P40, que são do banco e estão em
`known_errors/*.yaml`.

**Consertos de contexto (13–14/dez).** Todos genéricos, sem commit até o registro:

1. **Reflector: os `parameters` do path** entram na parte de cada operação, junto com os schemas
   que eles apontam. O prompt ganhou um parágrafo dizendo que a operação herda os parâmetros do
   path, como diz o OpenAPI.
2. **Reflector: erros conhecidos.** Os problemas num lugar que um erro conhecido corrige são
   descartados em código, com o mesmo critério do Validator. *Correção do que estava escrito
   aqui antes:* o Validator não recebia a lista no prompt; ele também só filtrava em código.
3. **O item 3 antigo estava com o diagnóstico errado.** Dizia que o Validator tinha movido o
   `additionalProperties` por falta do texto sobre composição. O log mostra outra coisa. Na
   rodada 1, o Reflector apontou o lugar errado e o Validator, que não recebia regra nenhuma,
   não tinha como conferir. Na rodada 2, o campo foi movido para o lugar que a regra 26 indica,
   e isso estava certo. O conserto que vale é dar as regras ao Validator (item 5).
4. **Guia dos tipos, `schema_property`** (`schemas/rule_types.py`). Uma regra de
   `properties.<nome>` se cumpre declarando a propriedade como a regra diz. Uma condição sobre
   quando a propriedade aparece descreve a propriedade e não pede para reestruturar o schema.
   Só uma regra cujo `openapi_field` é `allOf`, `oneOf` ou `anyOf` faz do schema uma
   composição. O guia vai para todo nó que lê regras.
5. **Validator e correção do Patcher: as regras do lugar.** O Validator não recebia o texto
   das regras (desde que foi criado, `fead9a5`), e a correção do Patcher não recebia o guia
   dos tipos. Os dois passam a receber só as regras dos lugares que os problemas ou as
   correções tocam, com a lógica da primeira passada do Reflector
   (`reflector.rule_ids_for_places`):
   - um schema leva as regras dele e as dos schemas que referencia;
   - um lugar dentro de um callback leva a operação inteira;
   - outro lugar de uma operação leva as regras dela, do path e dos schemas que ela alcança fora
     dos callbacks;
   - o próprio path leva só as regras do path;
   - o nível do documento (`servers`, `info`) não leva nenhuma regra;
   - um texto que não é endereço leva todas as regras;
   - entram também as regras citadas pelo número.

   O guia vai só com os tipos das regras selecionadas. No banco completo, com o documento de
   13/dez, um problema no `PatchItem` leva 6 regras (antes seriam as 126). A operação PUT leva
   44, e um lugar nos callbacks do PUT, 84.
6. **DEBUG.** Cada passada do Reflector registra o texto de cada problema que achou. Antes, o
   log só tinha as contagens.

**Como se chegou aos consertos 4 e 5 (13–14/dez): sondas e bancadas.** Todas usam o banco
reduzido a 36 regras e `gpt-5.6-luna` no OpenRouter. Os logs estão em `data/outputs/logs/`.

- **Sondas inteiras com os consertos 1 e 2** (`review_loop_provmns_*`):
  - com os consertos: 0 de 3 convergiram, e em 3 de 12 revisões o Reflector usou a regra 31
    contra o `PatchItem.from`;
  - sem os consertos (código do commit `9143031`): 3 de 3 convergiram, e em 0 de 8 revisões
    isso aconteceu.

  Duas sondas "sem" rodaram por engano no OpenAI `gpt-4.1-mini`, porque a cópia do código não
  achou o `.env`. Elas foram descartadas e refeitas.
- **Bancada da passada do PATCH** (`tests/investigation/reflector_patch_pass.py`). Reproduz só
  a primeira passada do Reflector sobre o PATCH, num documento construído pelo grafo real.
  Testou recorte antigo ou novo com prompt antigo ou novo, 10 chamadas por combinação, e
  custou US$ 0,07. A queixa da regra 31 apareceu em 1 de 10 no código antigo e em 1 de 10 no
  novo. **Ela já existia antes dos consertos**, e a diferença das sondas era variação. Os
  consertos fizeram o que se propunham: zeraram as queixas de parâmetro de path e de
  `operationId`.
- **Bancada do guia e do Validator** (`tests/investigation/guide_and_validator.py`, US$ 0,066):
  - a passada do PATCH soltou a queixa do `from` em 3 de 10 chamadas sem a frase no guia, e
    em **0 de 10** com a frase;
  - o Validator, recebendo a queixa, continua aceitando-a e reestruturando o schema, o que é
    esperado, porque o papel dele é não rever. Mas o `op` ficou sem o `$ref` para
    `PatchOperation` em 7 de 10 correções do código antigo e em **1 de 10** do novo.
- **Sonda inteira com todos os consertos** (`review_loop_provmns_20261213_234238_guide.log`,
  US$ 0,061): convergiu em 3 revisões e 2 correções, as duas certas (`json-patch` como array;
  `additionalProperties` do `Resource` movido para o `oneOf[0]`, como no oficial). No fim, o
  `PatchItem` ficou igual ao oficial, o PUT com 200, 201, 204 e `default`, e os `operationId`
  únicos. É uma sonda só, não prova estabilidade.

**Efeito colateral do conserto 5, pendente.** Com as regras em mãos, o Validator leu a regra 34
("`value` é obrigatório"), que é exatamente o erro conhecido do banco (P40). Em 6 das 10
correções, ele escreveu `required: [op, path, value]`. O filtro de erros conhecidos só protege
o lugar `PatchItem.required`. Se a correção reestrutura o schema, o `value` entra no `required`
de cada alternativa e escapa do filtro. **Conserto proposto:** o bloco de regras marca as
regras que um erro conhecido corrige, com o texto da correção. A marca casa o lugar de cada
entrada de `known_errors` com o endereço da regra, e vale para todos os nós. **Feito (14/dez):**
`known_errors.rule_correction` e uma linha `correction :` no `_build_rules_block`, que todos os
nós usam (a construção do Patcher, as duas passadas do Reflector, o Validator e a correção).
No banco completo, ela marca só as regras 90 (`MoiChange.required`) e 114
(`PatchItem.required`). Os filtros em código continuam como garantia. Não foi testada com LLM.

**Estado.** Aberto em parte. Os consertos estão feitos e testados, os 235 testes passam e as
bancadas mostram efeito. A marca dos erros conhecidos foi feita em 14/dez. Falta medir numa
geração completa com a análise.

**Geração completa de 14/dez** (banco completo de 18/nov, DEBUG,
`data/outputs/logs/run_provmns_20261214_163225.log`). Foram 55 chamadas, 201 s e US$ 0,167.
Uma primeira tentativa parou antes do LLM, com o Qdrant fora do ar.
- **Convergiu** em 3 rodadas.
- **Rodada 1:** três correções certas. Os dois `json-patch` viraram array, e o
  `additionalProperties` do `Resource`, que a construção escreveu como propriedade, foi para o
  lugar certo.
- **Rodada 2, regressão:**
  - o Reflector revisou o `x-ai-generation.error-responses`, o registro do gerador, e acusou que
    as regras 37, 38, 42, 43, 44, 45, 49 e 50 pediam `4XX` e `5XX`. Essas são as respostas
    deixadas de fora por decisão (P27), como no oficial;
  - o lugar não é endereço da API, então caiu no "todas as regras";
  - o Validator mandou acrescentar `4XX` e `5XX` nas quatro operações, e a correção aplicou.
- **Rodada 3:** 12 queixas de aspas em `4XX` e `5XX`, que são formatação. O Validator recusou
  corretamente.
- **Conferência rápida:** o contrato ficou igual ao de 13/dez (143 de 166 exatos), mas os
  extras subiram de 85 para 91, que são essas respostas. A análise não foi rodada. Ela ignora
  os blocos `x-` e não foi afetada pelo registro.

**Consertos (14/dez), testados sem LLM:**
- a revisão (Reflector, Validator e correção do Patcher) lê o documento sem o
  `x-ai-generation`, e problemas ou correções nesse lugar são descartados em código
  (`utils/review_view.py`);
- as regras que o Planner deixa de fora pela escolha das respostas de erro levam no bloco de
  regras a decisão e o motivo, para todos os nós. A lista é recalculada pela mesma função pura
  do Planner (`select_error_responses`). No banco completo, ela marca as mesmas 8 regras.

Falta uma nova geração para medir.

**Geração de 14/dez, 16:42** (`run_provmns_20261214_164248.log`): 62 chamadas, 205 s e
US$ 0,115.
- **Convergiu.** O `x-ai-generation` não foi revisado, e o documento saiu sem `4XX`/`5XX`.
- **Nova oscilação, no `Resource`:**
  - o `required: [id]` já estava no lugar certo, dentro do `oneOf[0]`. Na rodada 2, o
    Reflector o acusou de estar no lugar errado, pelo endereço da regra 72
    (`components.schemas.Resource.required`), e a correção pôs uma cópia na raiz do schema,
    ao lado do `oneOf`;
  - na rodada 3, o `composition_check` acusou a composição mal montada, e a correção o tirou.
- **Conferência rápida:** 146 de 166 exatos e 84 extras.

**De onde vinha a oscilação do `Resource`.**
- As regras 67 a 72 são endereçadas ao `Resource` sem dizer onde ficam dentro dele. A regra 73
  dá o `oneOf: [object, anyOf: [...]]`.
- O lugar certo é dentro do membro `object` do `oneOf`, como no oficial. Escritas ao lado da
  composição, as regras valeriam para todas as alternativas, e os membros que não são esse
  objeto falhariam nelas.
- Essa convenção só existia no prompt `_COMPOSITION` da construção do Patcher e no código do
  `composition_check`. A correção do Patcher e o Validator não a viam.

**Consertos (14/dez), testados sem LLM:**
- O guia de `schema_property` (`schemas/rule_types.py`) ganhou a convenção. Com isso, todos os
  nós que recebem o guia a veem. A frase: quando o `oneOf`/`anyOf` do schema lista um só membro
  `object`, as regras endereçadas ao schema (`properties.<nome>`, `required`,
  `additionalProperties`) são o conteúdo desse membro e vão dentro dele, nunca ao lado da
  composição.
- Uma garantia em código fica em `_apply_corrections`, no Patcher. Se uma correção deixa mal
  montada a composição de um schema que estava bem montado, as edições desse schema são
  desfeitas, e o log registra.
- Testes: `tests/unit/test_composition_guard.py` e `tests/unit/test_review_view.py`. Os 246
  testes passam.

**Geração de 14/dez, 16:57** (`run_provmns_20261214_165721.log`,
`provmns_20261214_165721.yaml`): 63 chamadas, 253 s e US$ 0,154.
- **O erro do `Resource` não voltou.** O `required: [id]` ficou dentro do `oneOf[0]` em todas
  as rodadas, e a garantia em código não precisou agir.
- **Não convergiu.** Terminou com 3 correções pendentes, não aplicadas:
  - duas trocas de media type para `vnd.3gpp.…` (P44);
  - a remoção do `CmNotificationTypes`, que existe no oficial e tem a regra 120 no banco (P47).
- **Rodada 1:**
  - consertou o `default` do PUT, que a construção escreveu como `$ref` direto a um schema;
  - consertou os `json-patch`, que viraram array;
  - 10 correções de callback deram "não aplicável", porque o lugar veio com colchetes. Eram
    queixas falsas: o Reflector leu o `content.application/json.schema.$ref` de dentro das
    respostas `4XX`/`5XX` como se a resposta inteira fosse um `$ref` para um schema. Os
    callbacks já tinham Response Objects completos, que nenhuma edição mudou no YAML final, e
    o valor pedido era igual ao que já estava lá. Por isso a falha não fez mal.
- **Rodadas 2 e 3:** o P44 tirou e devolveu os media types `3gpp-…`. O detalhe está no P44.
- **O documento final é igual ao da geração das 16:42:** 146 de 166 exatos e 86 extras. Os 2
  extras a mais são `required: false` explícitos em parâmetros de query do DELETE.
- **Análise** (`openapi_analysis`, relatório
  `data/outputs/reports/ProvMnS/generator/2026-12-14_17-10-23.txt`, 38 chamadas, US$ 0,188):
  - OpenAPI válido;
  - 205 de 205 itens do oficial reproduzidos certo;
  - 232 de 232 itens do gerado certos;
  - 0 errados, 0 faltando e 0 extras errados.
  - Em 13/dez tinham sido 205/205 e 227/227.
- **Por que 227 virou 232.** São 5 campos `required: false` nos parâmetros de query do GET
  (`scope`, `filter`, `attributes`, `fields`, `dataNodeSelector`):
  - o oficial os escreve;
  - o documento de 13/dez não os escrevia, e a análise os contou como "omitido, mesmo
    significado", porque o `required` de um parâmetro de query vale `false` por padrão;
  - o de 14/dez os escreve, e eles passaram a "igual ao oficial".
  - Não muda o significado, mas a escolha varia entre execuções:

    | Execução | GET | DELETE |
    |---|---|---|
    | 13/dez | não escreve | escreve |
    | 14/dez, 16:42 | escreve | não escreve |
    | 14/dez, 16:57 | escreve | escreve |

  - Isso faz o total do gerado e o "igual ao oficial" variarem entre execuções. Para comparar
    gerações, o número que vale é o lado do oficial (205 de 205).
  - Não é defeito, e nada será mudado (15/dez, decisão do usuário). A análise está em "Não
    são defeitos".

**Estado (14/dez).** O `operationId`, o `from`, o `x-ai-generation` e a composição do
`Resource` não oscilaram mais. A revisão ainda não converge sempre: na geração das 16:57, o
que impediu foi o P44. Foi uma geração e uma análise.

### P42 — O Patcher escreve `disputed` dentro da operação — fechado (14/dez)

**O que acontece.** Na peça PUT, as duas tentativas devolveram o campo `disputed` **dentro** da
operação (`paths./{className}={id}.put.disputed`), não no campo da resposta. A checagem de forma
acusou nas duas (`disputed is not a field of an Operation`), a peça entrou depois da última
tentativa, e o Assembler tirou o campo (`shape error`). O documento saiu certo; custou uma
chamada a mais e uma peça aceita com erro de forma. A peça PUT não tinha regra em disputa
(`6 validated, 0 disputed`), e nas outras 25 peças não aconteceu.

**De onde vem.** Desconhecido. O campo é novo (`PatcherPiece.disputed`, `de8297d`, P39). Não
se sabe por que o modelo o pôs dentro da operação, por que só no PUT, nem por que numa peça sem
regra em disputa; o log em INFO não guarda o que o modelo recebeu e devolveu.

**A fazer: investigar a fundo**, antes de qualquer conserto (PLANO, passo 7.2).

**Fechado (14/dez) como erro conhecido e aceito, por decisão do usuário.** O problema se
resolve sozinho: a checagem de forma acusa, e o Assembler tira o campo. Custa uma chamada a
mais e não muda o documento. Não aconteceu em nenhuma das sondas de 13/dez. A causa continua
desconhecida. Se voltar a aparecer com frequência, ou se algum dia o campo chegar ao documento,
ele reabre.

### P43 — O custo gravado no YAML não inclui o fim da execução — fechado (15/dez)

**O que acontece.** O valor gravado não está errado, mas está incompleto: é o custo até a
última gravação do YAML. O bloco `x-ai-generation.usage` registra 57 chamadas e US$ 0,175, mas a
revisão e a validação depois da rodada 3 (Reflector por operação, sobre o documento, Validator)
rodaram depois da última gravação e não estão somadas. O total real é maior e não aparece em
lugar nenhum: o log também só mostra o que o Assembler soma.

**De onde vem (achado).** Só a gravação do YAML (`_write_final_yaml`, em `nodes/assembler.py`,
chamada pelo Assembler a cada peça e pelo Patcher a cada correção) grava o `usage`. Uma execução termina por uma revisão (sem correção ou com o limite de rodadas),
e depois dela nada grava: nem o `finish_node` nem o `main.py`. Vale para as execuções
anteriores também, conferido nos logs: em 24/nov a última gravação (US$ 0,2136, 50 chamadas) foi
39 s antes do fim; em 25/nov (US$ 0,1495, 56 chamadas), 56 s antes; em 13/dez (US$ 0,1748, 57
chamadas), 29 s antes. Os custos registrados aqui para essas execuções são, portanto, mínimos.

**Consertado (13/dez).** O `finish_node`, último nó do grafo, grava o documento mais uma vez,
depois da última chamada, só para pôr o total do pipeline inteiro no `x-ai-generation.usage`; o
conteúdo do documento é o mesmo. O log ganha a linha `Finish → run total: …`. Se nenhum documento
foi gravado, nada é escrito. Todo cliente de LLM do pipeline sai de `get_llm()`, que liga o
contador, então nenhuma chamada fica fora; o contador soma as chamadas cuja resposta traz uso de
tokens (o OpenRouter traz em todas). Teste: `tests/unit/test_run_total.py` (uma chamada depois da
última gravação entra no total do arquivo e do log). Ainda não visto numa execução real; os
custos de 24/nov, 25/nov e 13/dez continuam mínimos, porque foram gravados antes.


### P44 — O Reflector troca os media types `3gpp-…` pelos `vnd.3gpp.…` do texto — aceito (14/dez)

**O que acontece.** Em 2 de 40 chamadas da bancada do PATCH (13/dez), incluindo uma com o
código antigo, e numa sonda inteira (com1), o Reflector acusou que
`application/3gpp-merge-patch+json` e `application/3gpp-json-patch+json` deveriam ser
`application/vnd.3gpp.merge-patch+json` e `application/vnd.3gpp.json-patch+json`.

**De onde vem.** A TS 28.532 se contradiz. O texto das cláusulas (linhas 5186 a 5322 de
`28532-i20.md`) escreve `vnd.3gpp.…`, citando a TS 32.158. A tabela (linhas 5823 a 5829)
escreve `3gpp-…`. O banco seguiu a tabela, e o oficial também. Quando o Reflector se apoia no
texto, ele contradiz a regra do banco, que pela precedência deveria vencer.

**Pode sair errado.** É raro, mas não é inofensivo. Na sonda com1, o documento final perdeu
os dois media types `3gpp-…` e ficou só com `merge-patch+json` e `json-patch+json`.

**Aceito (14/dez), por decisão do usuário**, como erro conhecido. Se aparecer numa geração
completa, o caminho é genérico: uma frase dizendo que o texto da especificação não derruba
uma regra do banco que ele contradiz (a precedência já diz isso, mas o Reflector às vezes
ignora).

**Aconteceu numa geração completa (14/dez, 16:57).** Continua aceito, por decisão do usuário,
mas com cuidado: já aconteceu algumas vezes (2 de 40 chamadas da bancada, a sonda com1 e agora
uma geração completa), e pode ser preciso resolver no futuro.
- **Rodada 2:**
  - o Reflector seguiu o texto da TS 28.532 e pediu para trocar
    `application/3gpp-merge-patch+json` e `application/3gpp-json-patch+json` pelos
    `vnd.3gpp.…`;
  - a correção removeu os dois media types, mas não conseguiu criar os novos, porque as chaves
    têm pontos;
  - por uma rodada, o documento ficou sem eles.
- **Rodada 3:**
  - o Reflector acusou a falta deles pelas regras 18 e 22, e eles voltaram;
  - em seguida pediu a troca de novo, e a revisão terminou sem convergir, com a troca pendente.
- **Resultado:** o documento final saiu certo só porque a rodada seguinte devolveu os media
  types. Se a remoção tivesse caído na última rodada, eles teriam saído do documento, como na
  sonda com1.

**Se for resolver,** o caminho continua o genérico: uma frase dizendo que o texto da
especificação não derruba uma regra do banco que ele contradiz. Há dois pontos ligados, que
também apareceram nesta geração:
- a correção não acha um lugar cuja chave tem pontos;
- a correção não acha um lugar escrito com colchetes (10 correções de callback "não
  aplicáveis" na rodada 1). Nessa rodada, as queixas eram falsas e pediam o que já estava no
  documento, então a falha não fez mal (P41).

Os dois foram reproduzidos sem LLM, chamando direto a função que aplica as edições
(`_set_at`):
- `…callbacks.notifyMOICreation['{$request.body#/notificationRecipientAddress}'].post.responses.4XX`
  não é encontrado, mas o mesmo lugar escrito com ponto, sem colchetes, é;
- `…requestBody.content.application/vnd.3gpp.json-patch+json`, uma chave nova com pontos,
  também não é criado.

**Colchetes: consertado (15/dez), testado sem LLM.** É erro de verdade, mas só do endereço
que a revisão escreve, não do documento.
- **Na norma e no oficial não há colchetes.** A chave do callback é
  `'{request.body#/notificationRecipientAddress}'`, entre aspas só porque começa com `{`
  (TS 28.532 i20, linhas 11716 a 11884; oficial do ProvMnS, linhas 88 a 172). O `$` que o
  gerado tem a mais é o P15, decidido.
- **Os colchetes vêm do Reflector e do Validator,** que escrevem o endereço de uma chave com
  pontos à moda do JSONPath: `notifyMOICreation['{$request.body#/…}']`. O código dividia esse
  endereço nos pontos e não achava a chave, então toda correção legítima dentro de um callback
  escrita desse jeito se perdia.
- `nodes/patcher.py`: `place_steps(where)` transforma `['chave']` ou `["chave"]` num passo
  entre aspas antes de dividir nos pontos. O `_locate` junta os pedaços da chave, e o
  `_key_in` tira as aspas (P36). Um índice de lista, como `oneOf[0]`, continua como era.
- Usada nos três lugares que dividem um endereço: `_set_at`, a remoção em
  `_apply_corrections` e `known_errors._place`.
- Testes: `tests/unit/test_bracket_places.py`, 7 testes. Um deles aplica o endereço do log de
  14/dez ao YAML daquela geração e é pulado quando o YAML não está na máquina. Os 269 testes
  passam.

**A chave nova com pontos continua sem conserto, de propósito.** Hoje essa falha impede que a
troca errada de media type do P44 seja aplicada. Ela só deve ser consertada junto com o P44.
### P45 — Os erros conhecidos valem por spec, não por MnS (14/dez/2026) — feito (15/dez)

**O que acontece.** Na geração do PerfMnS de 14/dez, 23:22 (`perfmns_20261214_232213.yaml`,
banco de 7/nov `rules_bank_28532-i20_full_20261107_144516.json`, `28532-i20.md`,
`--target PerfMnS`), o gerador aplicou ao documento do PerfMnS as duas entradas de
`known_errors/ts_28532.yaml`, que são do ProvMnS:
- `Known errors → moichange-required-value at components.schemas.MoiChange.required: place not found`;
- o mesmo para `patchitem-required-value`;
- no fim: `Finish → the document does not follow known error(s) ['moichange-required-value',
  'patchitem-required-value']; see x-ai-generation.known-errors`;
- o YAML gravou as duas em `x-ai-generation.known-errors` com `result: place not found`.

**De onde vem.** O documento de erros conhecidos é escolhido pelo número da spec
(`utils/known_errors.py`, `known_errors_path(spec_number)` → `ts_28532.yaml`). A TS 28.532
define várias MnS (ProvMnS, PerfMnS, HeartbeatNtf, StreamingDataMnS, FileDataReportingMnS), e
o documento não diz a qual MnS cada entrada pertence. Por isso toda geração da 28.532 recebe as
entradas do ProvMnS. Além disso, "lugar não encontrado" conta como "não segue" em `not_followed`.

**Efeito.** O documento não foi alterado, porque o lugar não existe no PerfMnS. Mas:
- o aviso do fim é falso: diz que o documento não segue erros que não se aplicam a ele;
- o registro no `x-ai-generation` é falso pelo mesmo motivo, e quem lê o YAML ou o analysis
  pode tomá-lo como defeito;
- se uma MnS tiver um schema com o mesmo nome e outro conteúdo, a entrada seria aplicada onde
  não deve.

**É um problema de verdade, mas pequeno (conferido em 15/dez).** O aviso não quer dizer que
a geração deixou de usar os erros conhecidos. Quer dizer que ela usou os do ProvMnS onde eles
não valem. O documento não muda; o que sai errado é o relato. Não basta silenciar o "lugar não
encontrado": no ProvMnS, é esse aviso que diria que um schema corrigido sumiu do documento.

**Conserto proposto (15/dez), não feito.** Cada entrada diz a MnS a que pertence, e o gerador
só carrega as da MnS que está gerando.
1. **Dado:** um campo obrigatório `mns` em cada entrada de `known_errors/ts_<spec>.yaml`. As
   duas de hoje recebem `mns: ProvMnS`. Fica um documento por spec, porque a evidência é da
   spec e pode valer para mais de uma MnS. Uma entrada que vale para várias MnS lista todas.
2. **Leitura:** `load_known_errors(spec_number, mns)` devolve só as entradas daquela MnS.
   - Uma entrada sem `mns` fica de fora, com aviso, como já acontece com a que não tem
     evidência. Assim nenhuma entrada vale para todas as MnS por descuido.
   - O log diz quantas ficaram de fora por serem de outra MnS.
3. **Chamada:** o Loader passa a MnS alvo que já está no estado (`target_mns`). Sem alvo, não
   carrega nenhuma entrada, porque não há como saber a quem elas valem.
4. **Sem mudança no resto:** "lugar não encontrado" continua contando como "não segue",
   porque agora só aparece para uma entrada da MnS certa.
5. **Testes, sem LLM:**
   - PerfMnS recebe zero entradas;
   - ProvMnS recebe as duas;
   - uma entrada sem `mns` fica de fora;
   - o comparativo da MnS não diferencia maiúsculas, como o `--target`.
6. **Conferência:** depois do conserto, uma geração do PerfMnS não deve ter
   `x-ai-generation.known-errors` nem o aviso do fim. Custa LLM; só com o ok do usuário.

A solução é genérica: vale para qualquer spec que defina várias MnS, e nada no código nomeia
uma MnS.

**Feito (15/dez), testado sem LLM.** Como proposto, com uma decisão do usuário: o próprio
arquivo de erros conhecidos diz no cabeçalho que cada entrada tem de ter o `mns`, senão não é
usada.
- `known_errors/ts_28532.yaml`: as duas entradas têm `mns: ProvMnS`. O cabeçalho explica o
  campo, a lista para várias MnS e que uma entrada sem ele não é usada.
- `utils/known_errors.py`:
  - `load_known_errors(spec_number, mns, directory)` devolve só as entradas da MnS, sem
    diferenciar maiúsculas;
  - uma entrada sem `mns` fica de fora com aviso;
  - as de outra MnS ficam de fora e são contadas no log;
  - sem MnS alvo, nenhuma entrada é usada.
- `nodes/loader.py`: passa a MnS alvo (`target_mns`).
- Testes em `tests/unit/test_known_errors.py`: o PerfMnS não recebe nenhuma entrada, o ProvMnS
  recebe as duas, uma entrada sem `mns` fica de fora, uma entrada pode listar várias MnS, e
  uma geração sem MnS não usa nenhuma. Os 257 testes passam.
- **Falta:** ver numa geração do PerfMnS que o aviso e o registro falso sumiram. Custa LLM; só
  com o ok do usuário.

### P46 — O `info.version` é a versão da capa da spec, não a do YAML da MnS (14/dez/2026) — fechado (15/dez)

**O que acontece.** O PerfMnS gerado em 14/dez, 23:22 (`perfmns_20261214_232213.yaml`, de
`28532-i20.md`), saiu com `info.version: 18.2.0`. O oficial do PerfMnS publicado com a
`28532-i20` é o `TS28532_PerfMnS.yaml` com `version: 18.1.0`, que é a versão que o anexo da
spec dá para ele. No ProvMnS o erro não aparece, porque a versão dele coincide com a da capa
(18.2.0).

**De onde vem.** `utils/servers.document_metadata` lê a capa da spec com um LLM e devolve a
versão do DOCUMENTO (a TS 28.532 V18.2.0). `nodes/loader.py` escreve essa versão em
`info["version"]`. Mas cada OpenAPI da 28.532 tem a sua própria versão: no anexo, os títulos
`OpenAPI document "TS28532_<MnS>.yaml"` trazem o YAML de cada MnS com o seu `version:`. Na
i20: ProvMnS 18.2.0, PerfMnS 18.1.0, HeartbeatNtf 18.1.0, StreamingDataMnS 18.1.0,
FileDataReportingMnS 18.2.0.

**Efeito.** O documento gerado se apresenta com uma versão que a MnS não tem. Quem compara o
gerado com o oficial pela versão erra:
- o `openapi_analysis` deixou de usar o `info.version` do gerado na conferência de versão por
  causa disso; ele usa `x-ai-generation.rules-bank.source-document`;
- o número errado aparece lá só como diferença no cabeçalho, que não entra na nota.

**Caminho possível (não decidido).** Tirar a versão do anexo da spec, pela MnS do `--target`,
quando o anexo traz o YAML. O `openapi_analysis` já faz essa leitura sem LLM, em
`services/spec_annex.py`. Na `28532-k00` o anexo não traz mais os YAMLs (eles foram para o
3GPP Forge), e então não há de onde tirar a versão da MnS. Ali é preciso decidir o que gravar:
a versão da capa, marcada como tal, ou nada.

**Fechado (15/dez), por decisão do usuário.**
- **O padrão continua como era:** a versão da capa da spec. A leitura do anexo foi descartada.
  A versão da MnS só está no YAML oficial do anexo, que o gerador não lê (P24), e na k00 o
  anexo nem traz os YAMLs.
- **Quem quiser outro número usa a flag `--info-version`** (por exemplo, `--info-version
  18.1.0` para o PerfMnS da i20).
  - A versão escolhida substitui a da capa e também a de um documento legado.
  - O Loader registra a troca no log.
  - Sem a flag, ou com ela em branco, nada muda.
- **Código:**
  - `main.py`: o argumento `--info-version`, que vai ao estado como `info_version`;
  - `graph/state.py`: o campo `info_version`;
  - `nodes/loader.py`: a função `_set_info_version`, chamada por `_seed_final_openapi`.
- **Testes:** `tests/unit/test_info_version.py`, 6 testes sem LLM. Os 252 testes passam.

### P47 — O Reflector manda remover um schema que o banco exige, por não ser referenciado (14/dez/2026) — feito (15/dez)

**O que acontece.** Na geração de 14/dez, 16:57 (`run_provmns_20261214_165721.log`), rodada 3:
- a checagem estrutural do Reflector acusou `components.schemas.CmNotificationTypes`:
  `nothing in the document references this schema`;
- a segunda passada confirmou a acusação como erro: *"This schema definition has no
  corresponding schema rule and is not accounted for by any legacy fragment, so it is an
  invented component that must be removed."*;
- o Validator mandou remover o schema (`fix remove at components.schemas.CmNotificationTypes`).

A remoção só não foi aplicada porque as rodadas acabaram. Com mais uma rodada, o documento
perderia um schema que o banco exige.

**Por que a acusação é falsa.**
- O banco tem a regra 120 (seção 217, cláusula 12.1.1.4.4.3 "Enumeration
  CmNotificationTypes"), que pede o schema com o `enum` dos cinco tipos de notificação.
- A regra está no plano, como peça própria (`piece 11/26 (schema CmNotificationTypes)`), então
  ela estava no bloco de regras que a segunda passada recebeu.
- O oficial também define o schema sem referenciá-lo (no YAML do ProvMnS, o nome só aparece na
  definição).

**Por que só apareceu agora.** A acusação estrutural é antiga, mas a confirmação é nova.
- **A checagem existe desde `9c41a81`.** Rodada no documento de 13/dez, ela devolve o mesmo
  candidato. O log de 13/dez é INFO e só conta os candidatos (`1 candidate(s)`), sem dizer
  quais. A linha de cada candidato em DEBUG entrou em `8b43f1e`. Por isso ele parece novo
  nos logs de 14/dez.
- **A confirmação aconteceu uma vez.** Nas quatro gerações completas (13/dez, 14/dez 16:32,
  16:42 e 16:57), o candidato chegou à segunda passada em toda rodada, e só a rodada 3 das
  16:57 o confirmou. O prompt já diz que uma regra que define um schema é cumprida com o
  schema definido, referenciado ou não.
- **Causa não confirmada.** Nenhuma das mudanças de 13 e 14/dez mexe no que a segunda passada
  recebe sobre schemas. O bloco dela continua sendo o das peças do plano (`_format_rules`). O
  mais provável é variação do modelo, mas um caso só não permite afirmar.

**Caminho possível (não decidido).** Em código e genérico: a checagem estrutural não acusa
como "não referenciado" um schema que uma regra do banco define, como `_as_rule_gaps` já faz
para os `$ref` sem alvo; e a correção não remove um schema que uma regra define.

**Feito (15/dez), testado sem LLM, por decisão do usuário.** As duas partes, que se
completam: a primeira tira o gatilho, a segunda segura o caso de o modelo pedir a remoção por
outro caminho. O schema continua sendo gerado; o que muda é que a revisão não o apaga.
- **`nodes/reflector.py`:** `_without_unreferenced_rule_schemas` tira o candidato "nothing in
  the document references this schema" quando uma regra do banco define o schema
  (`rule_schemas`). Os outros candidatos no mesmo schema continuam. Um schema sem regra
  continua acusado como inventado, pela checagem própria.
- **`nodes/patcher.py`:** em `_apply_corrections`, depois da garantia da composição, uma
  remoção de schema que uma regra define é desfeita, com aviso no log. Uma edição dentro do
  schema continua passando.
- **Testes:** `tests/unit/test_rule_schema_kept.py`, 5 testes. Os 262 testes passam.
- **Conferido nos documentos reais:** no de 13/dez e no de 14/dez, 16:57, o único candidato
  estrutural era o do `CmNotificationTypes`, e ele sai.
- **O que não se resolve:** a causa de o Reflector ter afirmado "não tem regra" com a regra
  120 no bloco. O conserto tira o gatilho e impede o dano, mas não explica a afirmação.

---

## Não são defeitos (registrado para não reabrir)

**`required: false` escrito ou omitido nos parâmetros que não são de path (15/dez).**
- **O que se viu:** entre execuções, o gerador às vezes escreve `required: false` nos
  parâmetros de query e às vezes o omite:

  | Execução | GET | DELETE |
  |---|---|---|
  | 13/dez | omite | escreve |
  | 14/dez, 16:42 | escreve | omite |
  | 14/dez, 16:57 | escreve | escreve |

- **Por que não é defeito:** no OpenAPI 3.0, o `required` de um parâmetro que não é de path é
  opcional e vale `false` quando omitido (Parameter Object, Fixed Fields). As duas formas
  dizem a mesma coisa. O oficial escreve `required: false` no GET.
- **O que a análise fez com isso:**
  - omitido, o campo entra como "omitido no gerado, mesmo significado";
  - escrito, entra como "igual ao oficial";
  - nos dois casos conta como certo: 205 de 205 do oficial em 13/dez e em 14/dez.
- **O único efeito é no total do lado do gerado,** que conta só o que o gerado escreve: 227 em
  13/dez e 232 em 14/dez, com os mesmos 100%. Para comparar gerações, o número que vale é o lado
  do oficial.
- **Decisão do usuário:** não fixar a forma, nem no guia nem em código.

**`default` e `4XX` + `5XX` na mesma operação — preferência do usuário (12/nov).**
Histórico: até 09/nov eu contava `4XX`/`5XX` no lugar de `default` como convenção; em
10/nov registrei aqui a D.10 do rulesbank, que tornava errado um dos lados quando a
operação tinha os três. **A D.10 foi substituída em 12/nov**, nos dois repositórios:

- **rulesbank (N.37):** não é defeito do banco. A spec escreve o erro de cada método
  em dois lugares — a tabela de mapeamento, sem código (→ `default`), e a tabela do
  método, `ErrorResponse 4xx/5xx` (→ `4XX` e `5XX`) — e o banco gera as três regras
  para o usuário conhecer tudo o que a spec escreve. **A escolha entre elas é de quem
  gera o YAML** ("errata do openapi_generator, se ele quiser");
- **openapi_analysis (A.7):** declarar os três é preferência do usuário, não erro.
  Na medição, com os três presentes, o `default` é julgado como qualquer regra e os
  ranges contam como "extra, descartável (decisão do usuário)", fora do placar; o
  juiz recomenda, com citação, qual forma usar em cada operação.

| A operação tem (critério do analysis, 12/nov) | `default` | `4XX` / `5XX` |
|---|---|---|
| só `default` | julgado como qualquer regra | — |
| só `4XX` + `5XX` | — | melhoria |
| `4XX` + `5XX` + `default` | julgado como qualquer regra | extra, descartável (decisão do usuário) |
| `default` + um só range | certo | o range: extra errado |
| um só range, sem `default` | faltando | o range: errado |

**Aqui: decidido em 24/nov (P27).** O generator escreve o item mais certo de cada caso,
pela convenção do analysis, a não ser que a errata do generator (P28) diga outra coisa. O `eval/comparison.py` não aplica esse critério e não
vai aplicar: ele vive no `openapi_analysis`, que é a medida oficial.

**Regras que o banco não produziu.** Media types do PATCH (§3.2), respostas 200 e
204 do PATCH (§3.3), media types alternativos do GET 200 (§3.4), e as 15 ausentes
do §3.19. Sem regra não há de onde tirar, e supri-las no generator seria embutir
conhecimento de uma spec específica.
*Atualização (10/nov):* o princípio vale igual, mas a lacuna mudou de lugar. Desde
07/nov o rulesbank recebe esses fatos pela **errata** (entrada do usuário, `--aux`,
"tudo o que a spec não dá"). O banco de 09/nov já traz os media types do PATCH, o
200 e o 204 do PATCH e os três media types do GET 200. O generator continua sem
supri-los: eles chegam como regra.

**O `anyOf` de NRMs em `Resource`** (§3.10). Lacuna declarada e não-extraível: a
lista cresce a cada release e as specs de origem não são citadas pelo documento.
Decisão registrada do lado do banco de não embutir lista; vale aqui igual.
*Atualização (10/nov):* a errata passou a dar a composição (`oneOf [objeto, anyOf
dos 19 NRMs]`), mas o banco de 09/nov ainda não a produz (N.31, R3). Quando
produzir, chega como regra; o generator continua sem embutir lista.
*Atualização (24/nov):* o banco de 18/nov produz (`oneOf` e `anyOf` com os 19 `$ref`). A
lista chega como regra; o que falta aqui é montar a composição (P29).
*Atualização (11/dez):* montada (P29, em Resolvidos).

**Diferenças que o analysis julga equivalentes ou certas (11/dez).** Decididas nos `RULES`
de lá (`RULES_generator.md` e `RULES_rules_bank.md` §6.8); não são defeitos daqui, mesmo que a
conferência rápida as conte (P37):

- a **ordem** dos parâmetros (identificados por `in` e `name`), dos valores de um `enum` e
  dos nomes de um `required` (comparados como conjuntos);
- `required: false` explícito num parâmetro, contra a omissão (o padrão do OpenAPI);
- `MoiChange.properties.path` como `string`, contra o `$ref Uri` do oficial: equivalente;
- `PatchItem.properties.value` escrito de outra forma: diferente, mas certo;
- um `operationId` que só o gerado tem: extra útil;
- prosa (`description`, `summary`) diferente da oficial: nunca é erro;
- um schema `{}` (qualquer tipo) contra a forma do oficial com o mesmo sentido: equivalente;
- no DELETE, `scope`, `filter`, `200` e `204` como a regra dá: julgados melhores que o
  oficial;
- a chave do callback com `$` (`{$request.body#/…}`): julgada melhor que a oficial e, pela
  ABNF do OpenAPI, a forma certa; o generator passa a escrevê-la assim por regra explícita
  (P15, decisão 2 do P33).

---

## Resolvidos

### R1 — O banco endereça ao path parâmetros que o texto atribui a uma operação — fechado (11/dez)

**Fechado (11/dez).** Conferido no banco de 09/nov e de 18/nov e confirmado na execução de
25/nov. O texto abaixo é o histórico.

**Estado:** resolvido no banco (conferido em 10/nov no banco de 09/nov) e **confirmado na
execução de 25/nov**: os cinco `query_parameter` do GET saíram no GET, e o DELETE só com
`scope` e `filter`; nenhum erro de parâmetro na análise de 11/dez. **Era defeito do
`openapi_rulesbank`, não do generator.**
**Impacto:** 18 das 28 folhas de contrato perdidas em 20/set.

**Conferido em 10/nov.** No banco de 09/nov os sete `query_parameter` endereçam a
operação: `paths./{className}={id}.get` (scope, filter, attributes, fields,
dataNodeSelector) e `paths./{className}={id}.delete` (scope, filter). O generator
já os põe na operação desde 01/out (`_rule_group_key`: o endereço decide). Os
`path_parameter` do path item continuam em `paths./{className}={id}`. A exceção
nova, `className` e `id` repetidos no DELETE, é outro defeito do banco (R3, N.35).

Cinco regras de `query_parameter` trazem um `rule_text` que nomeia a operação
explicitamente, e um `openapi_mapping` que endereça o path:

```
rule_text : "The HTTP GET operation supports an optional query parameter
             named scope ..."                          (idem filter,
                                                        attributes, fields,
                                                        dataNodeSelector)
openapi_object : paths./{className}={id}        ← o path, vale para todo método
deveria ser    : paths./{className}={id}.get    ← o que o texto diz
```

O texto está certo e o mapeamento está errado — **erro de mapeamento, não de
leitura**, o mesmo padrão que o `02_Problems_ProvMnS_LEGACY_ate_20261107.txt` §3.19 registrou para o
enum fragmentado.

A prova de que o Extractor sabe fazer certo está no próprio banco: a regra do
`filter` no DELETE mapeia para `paths./{className}={id}.delete`, com o nível da
operação. E o alvo confirma a divisão: `className`/`id` no path (valem para
todos os métodos), os cinco de query dentro do GET.

**O generator está correto e não deve mudar.** Ele escreve onde a regra
endereça, que é o comportamento desejado; "consertar" aqui exigiria saber que
estes cinco parâmetros pertencem ao GET — conhecimento de uma MnS específica,
proibido.

**Conserto no rulesbank, genérico:** quando o `rule_text` nomeia um método HTTP,
o `openapi_object` deve endereçar aquela operação e não o path. Texto e
mapeamento têm de concordar, e a discordância é verificável automaticamente.

### R3 — Defeitos do banco de 09/nov que vão aparecer no documento gerado — fechado (11/dez)

**Fechado (11/dez).** O banco está fechado e cada item foi conferido na execução de 25/nov
(ver a atualização de 11/dez abaixo). O único que chega ao documento como erro, o `required`
com `value` em `MoiChange` e `PatchItem`, é a decisão 1 do P33. O texto abaixo é o
histórico.

**Estado:** do lado do `openapi_rulesbank`. Registrado aqui para que, ao rodar com
aquele banco, nada disso seja diagnosticado como defeito do generator ou "consertado"
nele. Pela regra de sempre, o generator escreve o que a regra diz.

**Atualização (16/nov), pelo `04_Problems_ProvMnS.txt` de 13/nov:** quase tudo tem
conserto aplicado lá, **a verificar** no próximo run. A coluna nova diz o estado.

| Item lá | O que o banco traz | O que sai aqui | Correto (decisão lá) | Estado lá (13/nov) |
|---|---|---|---|---|
| N.35 | `className`/`id` também em `paths./{className}={id}.delete` | parâmetros duplicados no DELETE: parece a volta do "Parâmetros duplicados" resolvido aqui, mas a origem agora é a regra | só no nível do path | a verificar: o Validator recebe a regra do nível do path e descarta a cópia |
| N.7 + SpecificProblem | `$ref` local para `ErrorResponseDefault/Get/Patch` e `SpecificProblem` (nunca completados) | `$ref` local para tipo que ninguém define (alimenta P7) | arquivo externo (`TS28623_ComDefs.yaml`, `TS28532_FaultMnS.yaml`) | a verificar: a errata passou a valer em todas as camadas (Fase 1 inclusive), e a origem que ela dá completa o `$ref` |
| N.34 | `additionalText` = `$ref AdditionalText` | mais um `$ref` local sem definição | `string` | a verificar: só vira pendente um tipo que a própria seção usa |
| N.36 | `MoiChange.value/oldValue` = `object` | rejeita escalares | `{}` (any type) | a verificar: tabela de mapeamento de tipos no prompt ("any type" → `{}`) |
| N.8 | `PatchItem` required com `value`; `Scope` com `scopeLevel` | required a mais | `[op, path]`; `Scope` sem required | em andamento (condição escrita em outra seção levada à seção do tipo) |
| N.31 | `Resource` sem o `oneOf`/`anyOf` da errata | composição faltando | `oneOf [objeto, anyOf NRMs]` | aberto; a Fase 3 passou a receber a errata |
| N.32, N.33 | GET 4XX/5XX com `ErrorResponseGet`; DELETE sem 4XX/5XX | as mesmas formas | 4XX/5XX como a tabela do método escreve (`ErrorResponse`) | a verificar: a linha da errata sobre `default` saiu (12/nov) |
| N.37 | `default` **e** 4XX + 5XX na mesma operação | as três respostas | **não é defeito** (12/nov): o banco gera as três; a escolha é de quem gera o YAML | decidido; ver "Não são defeitos" |

**Atualização (24/nov), pelo run de 18/nov lá** (04, "RUN DE 18/nov"; conferido regra a
regra contra 09/nov e 16/nov, ainda sem medição do analysis):

| Item lá | Estado no banco de 18/nov | Efeito aqui |
|---|---|---|
| N.7 + SpecificProblem | OK: os 4 `default` com `TS28623_ComDefs.yaml`, `SpecificProblem` com `TS28532_FaultMnS.yaml`; `rules_never_completed` vazio | nenhum `$ref` local sem definição vindo do banco; o P7 que sobrar é do generator |
| N.32, N.33, N.34, N.35, N.36 | OK | — |
| N.31 | OK no banco: `oneOf = [object, anyOf: [<19 $ref>]]` e uma regra `anyOf` própria no raiz | **o generator não sabe montar** (P29) |
| N.8 | aceito pelo usuário: `PatchItem` `[op, path, value]`, `MoiChange` com `value` a mais; `Scope` `[]` | `required` a mais nesses dois: é do banco, não "consertar" aqui |
| N.38, N.39, Resource `[id]` | OK (callbacks com `notificationRecipientAddress` e grafia `notifyMOI…`; path `/{className}={id}`) | — |
| GET 200 | erro do run: duplicado (164 e 189); a causa foi refeita lá depois do run | o GET 200 pode sair com media types repetidos ou partidos; é do banco |
| N.37 | as três respostas de erro em PUT, GET, PATCH e DELETE; só `4XX` + `5XX` nos 5 callbacks | a escolha agora é daqui (P27) |

**Atualização (11/dez) — o banco está fechado; o que fica permanente na entrada.** A análise
do banco terminou (ver "O próximo banco de referência"), e a análise de 11/dez do YAML de
25/nov mostra o que do banco de 18/nov chega ao documento:

- **N.8, `required` com `value`:** a análise julga **errado** o `value` em
  `MoiChange.required` e em `PatchItem.required` (`RULES_rules_bank.md` §6.8 lá: TS 32.158
  §6.3.3 dá `required [op, path]`, e o exemplo de `remove` da 12.1.1.4.1a.4 vem sem `value`).
  O banco mantém assim (aceito pelo usuário lá) e está fechado, então o erro é **permanente na
  entrada**. É erro conhecido (decidido no analysis), corrigido aqui pelo documento de erros
  conhecidos (P40, decisão 1 do P33, 13/dez). São 2 dos 7 erros de 11/dez;
- **N.8, `Scope.required`:** a análise julga errado o `required` no `Scope`; o banco de 18/nov
  dá `[]`, e desde o conserto C (P30) o generator não escreve `required` vazio. Não aparece em
  11/dez;
- **N.35, `className`/`id` repetidos no DELETE:** extra errado na análise do banco; o
  generator não os repetiu (DELETE só com `scope` e `filter`);
- **N.31, `Resource`:** o `oneOf` saiu montado (P29) e não há erro dele em 11/dez;
- **MoiChange.path** (`string` contra o `$ref Uri` do oficial) e **PatchItem.value**: julgados
  equivalente e diferente-mas-certo (§6.8 lá); não são defeitos ("Não são defeitos").

Fora o N.8, nada do banco aparece como erro em 11/dez: os outros 5 erros são do generator
(P33).

O banco **declara** os `$ref` que não completou, em `metadata.rules_never_completed`
(seção, regra, motivo). O generator não lê esse campo (P16). É a informação que o P7
pede para distinguir "schema que se perdeu" de "tipo que vem de fora". O
`openapi_analysis` já a usa para julgar esses `$ref` (A.5 lá).

Também do rulesbank, 13/nov: a errata passou a ter precedência explícita em todas as
camadas — errata > texto da spec > YAML legado > convenções — e os nomes da TS 28.532
e o conteúdo do YAML oficial saíram das definições de tipo de regra, porque entregavam
a resposta ao LLM e inflavam a medição. O equivalente aqui é o P26.
*Atualização (24/nov):* essa retirada foi **desfeita lá em 17/nov** (`1d5990b`), depois
de três regressões no run de 16/nov; o P26 daqui fica a desfazer pelo mesmo critério.

### P11–P16 — Mudanças do banco do rulesbank a conferir aqui (08/nov/2026) — fechado (11/dez)

**Fechado (11/dez), menos o P15.** P11, P12, P13, P14 e P16 conferidos na execução de
25/nov. O P15 (o `$` na chave do callback) foi reaberto como entrada própria, no P33–P38. O texto abaixo é o
histórico.

**Estado (11/dez):** conferido na execução de 25/nov e na análise de 11/dez. Só o P15 segue
aberto (reaberto como entrada própria).

- **P11:** sem erro de serialização na análise;
- **P12:** `Resource.additionalProperties` saiu `array of object`, dentro do membro `object`
  do `oneOf`; sem erro;
- **P13:** os `required` saíram como as regras dizem; o que sobra é o `value` em
  `MoiChange`/`PatchItem`, que é do banco e permanente (R3, decisão 1 do P33);
- **P14:** resolvido pelo P27 (só `default` nos 4 métodos, `4XX` + `5XX` nos 5 callbacks); a
  análise não acusa nada;
- **P15:** o banco escreve a chave **sem** `$` (`{request.body#/notificationRecipientAddress}`,
  como o Rel-18), mas o gerado saiu **com** `$` (`{$request.body#/…}`) nos 5 callbacks: o
  modelo mudou o que a regra diz. A análise julgou a forma com `$` **melhor** que a oficial
  (é a gramática de expressão em tempo de execução do OpenAPI). Decidido: com `$`, por regra
  explícita (P15 reaberto);
- **P16:** os dois campos vão para `x-ai-generation`, e nenhuma lacuna declarada no banco de
  18/nov.

**Antes:** a verificar. Nada foi rodado no gerador com elas.

**Atualizado em 10/nov** com o run de 09/nov do rulesbank (`04_Problems_ProvMnS.txt`
de lá) e a leitura do código daqui:

| | No banco (09/nov) | No generator (código de 10/nov) |
|---|---|---|
| P11 | OK (D.3): GET scope `form/true`, attributes e fields `form/false`, filter e dataNodeSelector sem nada; DELETE scope `form/true` | **consertado (16/nov)**: o guia do `query_parameter` diz que o sufixo vira os campos `style` e `explode` do Parameter Object, ao lado do `schema`, e que sem sufixo não se escreve nenhum; e uma checagem no Reflector (`_serialisation_checks`) compara a regra com a declaração e acusa a diferença. A checagem é geral (campos do Parameter Object e formato do banco, nenhum nome de spec) e compara o que a declaração **significa**: omitir um padrão do OpenAPI que a regra pede não é acusado. O candidato leva o rótulo `SERIALISATION DIFFERS FROM ITS RULE — nothing was changed`. Com as regras do banco de 09/nov, o YAML oficial passa sem aviso (`tests/unit/test_bank_gaps.py`). Antes: nada no guia de tipos (`rule_types.py`) nem no prompt fala de `style`/`explode`. O valor chega como `array of string; style: form; explode: false`, e o Patcher tem de adivinhar que o sufixo vira dois campos do Parameter Object. Aberto aqui |
| P12 | OK (N.27): `Resource.additionalProperties` = `array of object` | o guia já descreve `additionalProperties`; medir |
| P13 | OK em 6 de 8 tipos (N.8); `PatchItem` e `Scope` ainda com required a mais (R3) | o generator escreve o que a regra diz; medir |
| P14 | OK (N.25): `default` com o tipo de erro, PATCH `oneOf`. N.32 e N.33 a verificar; N.37 decidido (12/nov): o banco gera `default` **e** 4XX/5XX | o guia já manda escrever `default`/`4XX` como estão, então hoje saem as três. A escolha entre elas é **a decidir com o usuário** (ver "Não são defeitos") |
| P15 | OK (N.9): `{request.body#/notificationRecipientAddress}`, sem `$`, igual ao Rel-18 | a chave ainda tem um ponto, e a remoção na correção divide caminhos por ponto (P19) |
| P16 | campo presente; **vazio** em 09/nov. Há outro campo que o generator também não lê: `rules_never_completed` (8 entradas) | **consertado (16/nov)**: os dois campos vão para `x-ai-generation.rules-bank` (`rules-never-completed`, `unresolved-missing`); a regra que o banco não completou leva no prompt a marca DECLARED BY THE RULES BANK, com ordem de escrever o `$ref` como veio e não definir o tipo; e o candidato "schema não definido" desses tipos vira DECLARED GAP no Reflector (`utils/bank_gaps.py`). Os tipos da lacuna são todos os `$ref` locais da regra que nenhuma regra define — no PATCH o motivo cita um tipo e o `oneOf` tem dois. Antes: não lido. O `openapi_analysis` já usa o `rules_never_completed` (A.5 lá); aqui, registrar os dois em `x-ai-generation` e tratar o `$ref` declarado incompleto como lacuna, não como schema a inventar (P7) |
**Origem:** `openapi_rulesbank`, `docs/problems/03_Problems_ProvMnS.txt` (itens citados) e
`docs/RASTREIO.md`, 08/nov/2026. Todas mudam o que o banco escreve; um banco novo da ProvMnS
(run com `--aux` user_errata_28532.md) é o que vai mostrar o efeito aqui.

- **P11 — `style`/`explode` no valor do `query_parameter` (D.3 lá).** Quando a spec escreve a
  serialização, o valor passa a ser `<schema>; style: <s>; explode: <b>` (ex.: `array of string;
  style: form; explode: false` em `attributes`/`fields` do GET; `scope` com `form`/`true`). Conferir
  se o Patcher escreve `style` e `explode` no Parameter Object a partir do valor; sem isso
  `attributes`/`fields` saem com o padrão `explode: true`, que serializa diferente do que a spec pede
  ("comma-separated list").
- **P12 — o mapa do `Resource` (N.27 lá).** A linha `n/a | map(array(object))` passa a ser UMA regra
  `components/schemas/Resource · additionalProperties` com valor `array of object` (antes saía
  `properties.n/a` e era descartada). Conferir que vira `additionalProperties: {type: array, items:
  {type: object}}`.
- **P13 — `required` (N.8 lá).** O banco passa a pôr em `required` só os atributos M que a spec não
  torna condicionais; o `Resource` sai `[id]` (TS 32.158 7.6). Nada muda no contrato da regra; só o
  conteúdo. Conferir que o gerador não completa o `required` por conta própria.
- **P14 — corpo de erro sem código em `default` (D.1/N.25 lá).** O banco deixa de inventar 4XX/5XX/400
  para a linha `error` das tabelas IS e passa a dar `default` (PATCH: `oneOf` de ErrorResponseDefault e
  ErrorResponsePatch). Os 4XX/5XX das cláusulas de método continuam. Liga com a divergência
  `4XX`/`5XX` contra `default` anotada no RASTREIO ("O que ainda falta") e com o P9.
- **P15 — chave do callback (N.9 lá).** O banco passa a escrever `{request.body#/notificationRecipientAddress}`
  em vez de `{request.body#/notificationTarget}`. O P10 viu chaves `$request.body#/notificationTarget`
  vazando no path item; reconferir com o banco novo.
- **P16 — `metadata.unresolved_missing` (N.26 lá).** Campo novo nos metadados do banco: regras que o
  Validator pediu e o Extractor nunca criou (seção, pedido, origem). O gerador hoje lê só `target` e
  `source_document` dos metadados; decidir se usa essa lista (por exemplo, como lacuna declarada) ou a
  ignora.

Também ainda não medido aqui: o corte do documento passou a ser o `split_sections` do
`qdrant_3gpp_rag` (commit `b2afeb7`, 08/nov; N.29 do rulesbank). Na i20 o gerador ganha os 7 títulos
sem estilo que antes não lia (ex.: 12.1.1.4.1a.10, 12.1.1.2.6) e os títulos de nível 1.

### P17 — O Validator ainda trunca o documento em 24 000 caracteres

**Fechado.** Consertado em 12/nov (`c1cac5a`), com teste; nenhum sinal dele na execução de
25/nov.

**Consertado (12/nov):** o Validator recebe o documento inteiro
(`tests/unit/test_validator_document.py`).

`validator.py:30-36` (`_document_yaml(limit=24000)`). É o defeito que "Reflector
cego e truncado" dá como resolvido, mas o conserto só chegou ao Reflector. O
documento de 20/set tinha 26 756 caracteres, então o Validator escrevia consertos
sem ver o final dele. Com o P7 inflando os schemas, a parte cortada cresce. Também
não há aviso no log quando o corte acontece.

### P18 — Resposta estruturada `None` derruba a execução fora da correção

**Fechado.** Consertado em 12/nov (`e2b5697`), com teste.

**Consertado (12/nov):** todas as 11 chamadas com saída estruturada (Planner ×3,
Reflector ×3, Validator, Patcher ×3, capa) passam por `utils/structured.py`
(`invoke_structured`), que lança `EmptyStructuredOutput` no `None`. Cada chamada cai
no `except` e no fallback que já tinha para uma chamada que falhou. A checagem
própria da correção saiu (`tests/unit/test_structured_none.py`).

O PROBLEMS registrou que `with_structured_output` pode devolver `None` em vez de
lançar, mas a proteção só existe em `_apply_corrections`. Nos outros pontos, o
`None` é usado direto e vira `AttributeError`:
- `reflector.py:540` (`final.issues`, fora do `try`);
- `validator.py:125` (`verdict.fixes`, fora do `try`);
- `planner.py:447`, `527` e `633` (`verdict.source_rule_ids`,
  `attach.attach_to_indices`).

No Planner isso derruba a execução antes do primeiro YAML.

### P19 — Caminho pontuado não sobrevive a uma chave com ponto *(confirmado)*

**Fechado.** Consertado em 16/nov (`_locate`), com teste. A dificuldade com o `where` que o
Validator escreve diferente do documento continua, agora como P36.

**Consertado (16/nov):** a remoção declarada resolve o caminho contra as chaves que
o documento tem (`_locate`, `patcher.py`): junta segmentos, a junção mais longa
primeiro, e recua quando o resto do caminho não resolve abaixo dela
(`tests/unit/test_correction_removal.py`). O `where` do Reflector e do Validator
continua na mesma notação; só é lido pelo modelo, e a remoção é o único lugar onde
o código o resolve.

A remoção declarada (`patcher.py:532`) faz `path.split(".")`. A chave de callback
`{request.body#/notificationRecipientAddress}` (P15) se divide em
`{request` + `body#/…}`, então nenhuma remoção dentro de um callback resolve: só
sai o aviso "declared a removal of … which the document does not have". O `where`
do Reflector e do Validator usa a mesma notação e herda a mesma ambiguidade. O
conserto é uma notação que delimite as chaves, ou que resolva o caminho contra o
documento.

### P20 — A Phase B do Planner casa paths por substring *(confirmado)*

**Fechado.** Consertado em 12/nov (`77f8fa2`), com teste.

**Consertado (12/nov):** `_same_path` (`planner.py`) aceita o mesmo path, ou um que
termine nele (um prefixo de servidor que o LLM da Phase A tenha posto), e nunca um
path aninhado. Usado na Phase B e no Pass 1 (`tests/unit/test_planner_paths.py`).

`planner.py:566-569`: `op.path in raw_path or raw_path in op.path`. Um
`path_parameter` endereçado a `paths./alarms/{alarmId}` é anexado também às
operações de `/alarms`, que não têm essa variável. O `_rule_touches_op` do Pass 1
(`planner.py:265-268`) faz o mesmo. Não aparece na ProvMnS, que tem um path só, mas
aparece em FaultMnS, FileDataReporting e Streaming. O comentário justifica o
substring por um prefixo de servidor que não existe mais nos endereços do banco. O
conserto é usar igualdade.

### P22 — `probable_gaps` não chega ao estado *(confirmado)*

**Fechado.** Consertado em 12/nov (`77f8fa2`), com teste.

**Consertado (12/nov):** `extraction_plan` foi declarado em `OpenAPIGenState`, e o
Planner grava as regras não encaixadas em `x-ai-generation.unplaced-rules`, só
quando há alguma (`tests/unit/test_planner_gaps.py`). Falta o `unresolved_missing`
e o `rules_never_completed` do banco no mesmo bloco (P16).

O Planner devolve `extraction_plan`, mas a chave não existe em `OpenAPIGenState`, e
o LangGraph a descarta: no estado final ela não existe. As regras que o Planner não
encaixou ficam só como contagem no log. É a "perda silenciosa" que o RASTREIO
descreve (19/ago), agora por outro caminho. O conserto é declarar o campo e levá-lo
ao bloco `x-ai-generation`, junto com o `unresolved_missing` e o
`rules_never_completed` do banco (P16).

### P23 — A coleção `spec_tmp_*` vaza fora da CLI — *consertado (24/nov)*

**Fechado.** Consertado em 24/nov.

**Consertado (24/nov):** o `rag/spec_index.py` guarda, no processo, os nomes das coleções
que criou e ainda não removeu (registrado logo depois de criar). O `finally` do `main.py`
chama `drop_live_spec_collections()`, que remove todas, qualquer que seja o desfecho: a
execução que lança, que nunca chega ao `finish` e cujo nome o `main.py` não sabe, deixa
de vazar. A mesma função roda no fim do processo (`atexit`), para quem monta o grafo
direto (`openapi_chatbotUI`): ali a coleção de uma execução que falhou dura até o
processo terminar, não para sempre. Uma indexação que falha no meio remove o que criou.
`tests/unit/test_spec_collection_cleanup.py` (4 testes). Não cobre um processo morto à
força (sem `atexit`); as duas órfãs que já estão no Qdrant não são removidas por isso.

**Consertado em parte (12/nov):** o grafo termina num nó `finish` (Validator →
finish → END) que remove a coleção, então todo host que monta o grafo a remove
(`tests/unit/test_finish_node.py`). **Continua aberto:** uma execução que **lança**
nunca chega ao `finish`. E o `finally` do `main.py` também não cobria esse caso,
ao contrário do que o comentário dizia: com a exceção, `result` fica vazio e o nome
da coleção é desconhecido. Coleções `spec_tmp_*` órfãs de execuções que falharam
continuam possíveis, na CLI e fora dela. **Visto em 24/nov:** o Qdrant tinha duas
(`spec_tmp_db1ce5c757ea`, `spec_tmp_0eb39241a1fd`). A limpeza no caminho de erro entrou
em 24/nov (acima).

O docstring do Loader diz que o Assembler remove a coleção. Quem remove é o
`finally` de `main.py:188-194`. O `openapi_chatbotUI` monta o grafo direto com
`build_openapi_gen_graph` e nunca a remove, então cada execução deixa uma coleção
no Qdrant. O fim do grafo é o Validator → END; a remoção pode ir para lá.

### P24 — O anexo entra pelo corpus compartilhado *(confirmado e consertado 24/nov)*

**Fechado.** Consertado em 24/nov (`e588959`); o anexo da spec gerada fica fora de todas as
buscas.

**Consertado (24/nov):** o Loader tira o número da spec do nome do arquivo
(`28532-i20.md` → `28532`; `rag.retriever.target_annex_exclusion`) e grava em
`rag_exclude` (estado) `[{"spec_number": "28532", "annex": True}]`. O Planner, o
Patcher (operação e `servers`) e o Reflector embrulham o retriever com `excluding`, que
repassa esse `exclude` ao `qdrant_3gpp_rag.retrieve`. Exclui por número, não por arquivo:
outra versão da mesma spec tem o mesmo anexo. Os anexos de outras specs ficam. Um
retriever plugado pelo chamador que não aceita `exclude` segue como está, com aviso.
**Conferido no Qdrant:** uma consulta sobre o `CorrelatedNotification` trazia 7 trechos
do Anexo A da 28.532 entre 8; com o `exclude`, nenhum. Testes:
`tests/unit/test_rag_scope.py`.

**Conferido no Qdrant (24/nov):** `3gpp_rel18_28` (a coleção padrão, `QDRANT_COLLECTION`)
e `3gpp_rel18_all` têm **72 trechos do Anexo A da TS 28.532** cada, com
`metadata.annex: true`: os YAMLs oficiais, entre eles o `TS28532_ProvMnS.yaml` (por
exemplo o `CorrelatedNotification` inteiro, parte 13/20). As consultas do Planner
(`planner.py:350`), do Patcher (`patcher.py:438` e `:738`) e do Reflector
(`reflector.py:264`) passam sem `filters`. O modelo pode receber o YAML alvo no meio do
contexto: copiar a resposta e inflar a medição.

**A flag já existe na biblioteca; o generator não a usa.** O `retrieve` do
`qdrant_3gpp_rag` tem `exclude` (grupos de condições a deixar de fora; a docstring dá o
exemplo `[{"spec_number": "28532", "annex": True}]`). O `rag/retriever.py` daqui só repassa
`filters`, e nenhuma das quatro chamadas passa um ou outro.

**É o primeiro a consertar antes de medir** (PLANO, "Antes de medir"): o `retriever.py`
repassa o `exclude`, e as consultas excluem **o anexo da spec que está sendo gerada**
(`spec_number` dela, `annex: True`). Os anexos de outras specs ficam: a biblioteca avisa
que o anexo de outra spec pode ser a única definição de um tipo (TS 28.623 Anexo C).

Texto de 10/nov:

O `normative_only` protege só a coleção da execução. Planner, Patcher, Reflector e
o passo de `servers` consultam `3gpp_rel18_28` (`QDRANT_COLLECTION`) **sem filtro**
(`retriever.py:236`). Se esse corpus indexou a TS 28.532 com o Anexo A, uma busca
como "resource URI structure server root …" (passo de `servers`) pode trazer o
`servers:` do próprio alvo. O rulesbank resolveu o caso dele filtrando
`annex: False` nas buscas (N.30 lá), e o `openapi_analysis` marca o anexo no índice.
Falta conferir se o corpus daqui tem esse campo e passar o filtro.

### P26 — Nomes da TS 28.532 e do YAML alvo nos textos que vão ao LLM (16/nov) — DESFEITO (24/nov)

**Fechado.** Desfeito em 24/nov pelo critério do rulesbank (o exemplo de uma regra geral
fica).

**Estado (24/nov): desfeito.** As sete trocas voltaram sem alteração (reversão do
código de `b092dc6`; a frase de `style`/`explode` do P11 fica), e o
`test_prompts_neutral.py` saiu. Os textos novos da branch não tinham trocado exemplo
nenhum. 64 testes passam (eram 96; os 32 a menos são os casos do teste apagado).

**Por que o conserto foi um erro.** A
decisão do rulesbank em que ele se apoiava foi desfeita lá em 17/nov (`1d5990b`, "Bring
back the 25 rule-definition texts removed in eadd5da"; RASTREIO de lá, seção de 13/nov
marcada DESFEITO; 04, N.38, N.39 e Resource). O run de 16/nov lá mostrou que as notas e
os exemplos não eram só registro, e sim **exemplos resolvidos de regras gerais**. Três
regressões batem exatamente com o que saiu:

- **N.39:** o path saiu `/{URI-LDN-first-part}/{className}={id}`, com a variável que a
  TS 32.158 4.4.2 põe no servidor, porque o exemplo servidor × path saiu;
- **Resource:** o `required` virou `[id, attributes]` (pela tabela), porque saiu a citação
  da TS 32.158 7.6, que é regra de projeto geral e não texto da 28.532;
- **N.38:** a chave do callback voltou a `{request.body#/notificationTarget}`, porque saiu o
  exemplo `notificationRecipientAddress`. (Em 18/nov viram que o código de 09/nov também
  errava às vezes, e o conserto de verdade foi decidir a chave por código na Fase 2; o
  exemplo voltou mesmo assim.)

**O critério que ficou lá, e que passa a valer aqui:** *o exemplo de uma regra geral
fica.* O argumento "dá a resposta ao LLM" não vale quando o valor vem de uma norma geral
(TS 32.158, TS 28.622, a referência OpenAPI) ou do próprio texto da spec. Só seria
problema um valor que é escolha do autor do YAML e que nenhum texto diz. Medir a
generalização se faz rodando outra MnS ou outra spec, não tirando exemplos que
funcionam. Os prompts com nomes da 28.532 são revistos com esse critério, e não retirados.

**Aqui, as sete trocas de 16/nov são todas de valor tirado da spec ou de norma:**

| Trocado em 16/nov | De onde vem o valor | Pelo critério |
|---|---|---|
| chave `{$request.body#/notificationRecipientAddress}` (`rule_types.py`) | texto da spec + TS 28.622 | volta (é o exemplo do N.38 de lá) |
| `See clause 4.4.2 of TS 32.158` (`patcher_prompts.py`) | TS 32.158 | volta (é a causa do N.39 de lá) |
| `TS28623_ComDefs.yaml#/components/schemas/Float` (`patcher_prompts.py`) | anexo da spec | volta |
| paths `/{className}={id}`, `/subscriptions` (`operation.py`) | texto da spec | volta |
| capa `28.532`, `18.0.0`, `18` (`loader_prompts.py`, `LoaderDocumentMetadata`) | capa da spec | volta |
| `source_name` `(scope, filter)`, `(notifyMOICreation)`; "deprecated in Rel-18"; comentário do Planner | texto da spec | volta |
| `tests/unit/test_prompts_neutral.py` | impõe o critério antigo | sai |

Fica: a frase sobre `style`/`explode` que entrou depois em `rule_types.py` (P11). Os
textos novos da branch `align/nov-rulesbank-analysis` (lacuna declarada, conteúdo
retirado, serialização) não trocaram exemplo algum (conferido ao desfazer).

Registro de 16/nov, como foi decidido então:

**Estado (16/nov):** consertado, com um teste que monta todo o texto que vai ao
modelo — os templates dos prompts, o guia de tipos e os JSON schemas das saídas
estruturadas — e falha se aparecer um nome da 28.532 ou do YAML alvo
(`tests/unit/test_prompts_neutral.py`). Os exemplos viraram formas neutras
(`'{$request.body#/<field>}'`, `'<OtherSpec>.yaml#/components/schemas/<Type>'`,
"duas cifras, ponto, três cifras" para o número da spec).

**Origem:** decisão do rulesbank de 13/nov ("nomes da 28.532 nas definições de
regra"): um exemplo com o nome ou o valor do YAML oficial entrega a resposta ao LLM
num run da 28.532 e enviesa o de qualquer outra spec. A mesma regra vale aqui.

**Chegavam ao modelo:** a chave de callback no `guidance` do guia de tipos, o
`$ref` externo e a cláusula da TS 32.158 no prompt do Patcher, e o número, a versão
e a release da spec no prompt e no schema da leitura da capa
(`LoaderDocumentMetadata`). **Não chegavam**, mas foram trocados também: o
`source_name` do guia (só `destination` e `guidance` são interpolados), o exemplo de
path em `TargetOperation` (não é schema de saída estruturada) e um comentário do
`planner_prompts`. Lista do achado de 16/nov:

- `schemas/rule_types.py`: a chave de callback `{$request.body#/notificationRecipientAddress}`
  (é literalmente a resposta do P15), `notifyMOICreation`, e `scope, filter` como
  nomes de parâmetro;
- `prompts/patcher_prompts.py:159`: `TS28623_ComDefs.yaml#/components/schemas/Float`
  como exemplo de `$ref` externo (o arquivo que o P7 discute);
- `schemas/operation.py:32`: `/{className}={id}` como exemplo de path (é o path do
  alvo da ProvMnS);
- `prompts/patcher_prompts.py:396` ("TS 32.158") e `prompts/loader_prompts.py:40`
  ("28.532"): exemplos de forma (referência a cláusula, número de spec), de menor
  efeito.

Conserto: exemplos neutros, que mostrem a forma sem o valor de uma spec real.

### P17–P26 — Nota de origem dos achados da leitura do código (10/nov)

**Estado (12/nov):** P17, P18, P20 e P22 consertados, com teste; P23 consertado em
parte. Commits `e2b5697` (P18), `77f8fa2` (P20, P22) e `c1cac5a` (P17, P10 parcial,
P23 parcial), já no `master`. P19, P21, P24 e P25 seguem abertos. Nada disso
foi medido numa execução real. Vêm de uma leitura do código inteiro
contra este documento e o RASTREIO. Os três marcados *(confirmado)* foram
reproduzidos num script (LangGraph real, `_rule_group_key` real). Os outros são
leitura de código. Todos são genéricos: nenhum depende de MnS.

Os 16 testes do repositório passam, mas cobrem só o parser de seções e a métrica.
Os pontos determinísticos onde nasceram os defeitos deste arquivo (P4, P5, os bugs
do modo de correção, P17, P19, P20, P22) não têm teste: `_rule_group_key`, os dois
merges, a remoção declarada, `_structural_checks` e `_unreviewed_yaml`. Os
notebooks de `tests/unit/` não rodam no pytest.

### Releitura de 24/nov — o que é do fluxo daqui e o que depende do banco — histórico

**Histórico (11/dez).** O estado de cada linha da tabela está agora na entrada própria; as
abertas estão em "Em aberto".

Em 24/nov eu tinha dito que a maioria dos problemas antigos só se resolveria depois de
medir, porque dependia do banco. Relidos contra o código, quase todos são defeitos do fluxo
do generator. O banco mudou só as entradas de alguns (a origem do P9, parte do P7) e
R1, P12, P13 e P15, que só precisam ser conferidos numa execução.

| Problema | O que está errado no fluxo | Conserto daqui | Quando |
|---|---|---|---|
| P24 | as consultas ao corpus compartilhado não passavam a flag `exclude` que o `qdrant_3gpp_rag` já tem; o Anexo A da 28.532 (os YAMLs oficiais) está lá | repassar `exclude` e excluir o anexo da spec gerada | **consertado (24/nov)** |
| P7, P3 | o prompt do Patcher e a checagem do Reflector mandavam definir todo tipo referenciado sem definição | definir só o que uma regra tem como alvo; checagem de schema sem regra | **consertado (24/nov)** |
| RAG em silêncio | sem o Qdrant, `retriever.py` devolvia `[]` e seguia | a execução aborta no início (sem opção) | **consertado (24/nov)**: `_require_retrieval` no Loader confere o corpus compartilhado (com o retriever padrão), a referência OpenAPI e a indexação da spec; falta uma, `RetrievalUnavailable` |
| R2 | uma chamada do Patcher com 17 schemas perde detalhe | diagnosticar repetindo só a chamada do PUT; se degradar, schemas em chamadas separadas | com a medição |
| P21 | regra anexada a uma operação `keep`/`discard` nunca é escrita | corrigir o anexo nesses casos (só com legado) | depois |
| P23 | a coleção `spec_tmp_*` ficava quando a execução falhava | limpeza também no caminho de erro | **consertado (24/nov)** |
| P8, P9 | nenhuma guarda contra trocar a grafia de callback × schema, ou um erro apontar para o schema de sucesso | duas checagens determinísticas para o Reflector | depois |
| P10 | consertado em boa parte (relatório removido, shape check) | confirmar | com a medição |
| P25 | README, NODES.md e docstrings no desenho antigo | atualizar | depois |

A ordem está em [PLANO.md](PLANO.md).

### P27 — `default` × `4XX`/`5XX`: o generator escreve o item mais certo de cada caso — fechado (11/dez)

**Fechado (11/dez).** Confirmado na execução de 25/nov e na análise de 11/dez: só `default`
nos 4 métodos, `4XX` + `5XX` nos 5 callbacks, nenhuma operação no caso "default ou 4XX +
5XX" e nenhum erro de resposta. O texto abaixo é o histórico.

**Estado:** decidido pelo usuário (24/nov) e consertado (24/nov):
`utils/error_responses.py` (`select_error_responses`), chamado no início do Planner; 12
testes em `tests/unit/test_error_responses.py`, um deles com o banco de 18/nov. Ainda não
rodado numa execução real.

**O problema.** O banco gera as três respostas quando a spec as escreve (N.37 lá), e a
escolha é de quem gera o YAML. No banco de 18/nov, PUT, GET, PATCH e DELETE trazem
`default` + `4XX` + `5XX`, e os 5 callbacks só `4XX` + `5XX`. Hoje o generator escreve
tudo o que o banco manda.

**Decisão (24/nov).** Seguir a convenção do analysis (A.7), escrevendo em cada caso o item
que conta como certo, a não ser que a errata do generator (P28) diga outra coisa:

| Banco declara na operação (ou callback) | O generator escreve | Deixa de fora |
|---|---|---|
| só `default` | `default` | — |
| `4XX` + `5XX` com o mesmo valor, sem `default` | `4XX` + `5XX` | — |
| `default` + `4XX` + `5XX` | `default` | `4XX`, `5XX` (extra, descartável) |
| `default` + um só range | `default` | o range (extra errado: faltou o par) |
| um só range, sem `default` | o range, como o banco trouxe (decisão: opção a) | — |
| outros (`4XX` ≠ `5XX`, range repetido, `1XX`–`3XX`) | tudo como o banco escreveu | — |

- A seleção é determinística, no Planner, por operação e por callback, antes do plano.
- O que fica de fora não chega ao Patcher, e o Reflector não o cobra como faltando.
- Cada regra deixada de fora fica registrada no `x-ai-generation`, com o caso e o motivo.
- Sem `default`, todo caso escreve o que o banco trouxe, com o `4XX` igual ou diferente do
  `5XX`: o valor só pesa na medição, não na escolha. Por isso o código não compara valores.
- Um código dado por mais de uma regra, ou um range `1XX`–`3XX` na mesma operação, deixa a
  operação inteira como o banco escreveu. O código é lido sem diferenciar maiúscula.
- Com o banco de 18/nov: os 4 métodos saem só com `default`; os callbacks, com `4XX` + `5XX`.

**Descartado:** escrever um range sozinho como `default` (muda o código que o banco
declarou); seguir a recomendação do juiz por operação (chamada de LLM, menos previsível).

### P30 — Os defeitos da execução de 24/nov e os consertos pontuais (A–F) — fechado (11/dez)

**Fechado (11/dez).** B–F feitos (24/nov); o A ficou dispensado pelo P32. Na execução de
25/nov nenhum dos cinco defeitos voltou: os 16 schemas, nenhum shape error na construção,
documento válido. O texto abaixo é o histórico.

**Estado:** diagnosticado pelo log e pelo YAML. Consertos B, C, D, E e F feitos (24/nov),
um commit cada; o A não, porque o P32 o substitui. Não rodado numa execução real.

**O que funcionou:** o anexo da 28.532 ficou fora de todas as buscas (P24); as 8 regras
`4XX`/`5XX` dos métodos ficaram de fora e registradas, os callbacks mantiveram os ranges
(P27); nenhum schema inventado (P7); o `Resource` saiu com o `oneOf` montado certo (P29),
com um erro dentro dele (abaixo).

**Os cinco defeitos, todos do generator:**

1. **Faltam 4 schemas que têm regra** (`MoiChange`, `NotifyEvent`,
   `NotifyMoiAttributeValueChanges`, `NotifyMoiChanges`). Em duas etapas:
   - na construção, uma resposta escreveu schemas **dentro** do `CorrelatedNotification`: a
     rodada 1 da correção removeu `components.schemas.CorrelatedNotification.MoiChange`,
     `.NotifyMoiChanges`, `.NotifyEvent`, `.CmNotificationTypes`, `.ScopeType`,
     `.SourceIndicator` e `.Insert`. O shape check só olha o primeiro nível de
     `components`, então isso entrou;
   - na correção, nas 3 rodadas, o modelo devolveu esses schemas (e na 3ª o `Resource`) em
     `components.<Nome>`, e o shape check barrou todos. O contrato da saída tem `components`
     livre; a descrição pede "under `schemas`", nada obriga. O log não mostra se o próprio
     Validator mandou pôr ali (não registra o texto das correções).
2. **Palavras do schema dentro de `properties`:** o `required` do `CorrelatedNotification`
   e o `additionalProperties` do `Resource`. É o mesmo erro de chave fechada fora do lugar
   da construção (o modelo não fechou `properties`; nos schemas aninhados, também não fechou
   o schema). O laço não consertou em 3 rodadas, pelos defeitos 4 e 5 e porque o `Resource`
   corrigido voltou em `components.Resource`.
3. **`Scope` com `required: []`**, inválido em OpenAPI 3.0 (a lista precisa de um item). Vem
   da regra do banco (o resíduo do N.8 aceito lá); lista vazia quer dizer "nada é
   obrigatório", e o certo é não escrever o `required`.
4. **A remoção declarada não entende índice de lista:** `components.schemas.Resource.oneOf[0].required`
   não é encontrado pelo `_locate` (conferido com o YAML final).
5. **A validade mostra o ramo errado do erro:** para um schema inválido, o validador tenta
   Schema e Reference, e o `best_match` escolheu o ramo Reference. O revisor recebeu
   `'$ref' is a required property`; os erros reais eram `Scope.required: [] should be
   non-empty` e `CorrelatedNotification.properties.required` não é um schema.

**Os consertos pontuais propostos (A–F), um por defeito.** São consertos, não erros; só o B
é uma checagem.

| | Conserto | Defeito |
|---|---|---|
| A | contrato tipado: a saída do Patcher tem um campo `schemas`, e o código os põe em `components.schemas` | 1, na correção |
| B | shape check dentro do schema: chave que não é campo de Schema Object, ou valor que não é schema dentro de `properties`, sai do documento e vai à revisão com o conteúdo; propriedade chamada `additionalProperties`/`required` quando a regra endereça essa palavra ao próprio schema é acusada — **feito (24/nov)**: `utils/document_shape.py` desce nos schemas (`components.schemas` e o `schema` de cada media type, com `properties`, `items`, `not`, `additionalProperties` e os membros de `allOf`/`oneOf`/`anyOf`); a parte que lê regras é o candidato SCHEMA KEYWORD WRITTEN AS A PROPERTY (`utils/composition_check.py`). Os quatro YAMLs oficiais (ProvMnS e PerfMnS, Rel-17 e Rel-18) passam intactos; no YAML de 24/nov acusa `CorrelatedNotification.properties.required` e `Resource.oneOf[0].properties.additionalProperties` | 1 e 2, na construção |
| C | o guia do tipo de regra diz que `required: []` é "nada obrigatório" e não se escreve — **feito (24/nov)**, e o mesmo guia diz que uma palavra do schema inteiro fica ao lado de `properties`, nunca dentro (previne o 2 na origem; o B continua como rede) | 3 |
| D | o `_locate` entende índice de lista (`oneOf[0]`) — **feito (24/nov)**: os dois caminhos da rodada 3 resolvem no YAML real; itens de uma lista são removidos do maior índice ao menor | 4 |
| E | a validade mostra o erro mais profundo, não o do ramo Reference — **feito (24/nov)**: no YAML de 24/nov sai `Scope.required: [] should be non-empty` e `CorrelatedNotification.properties.required ... is not of type 'object'`, no lugar exato; a contagem do teste de paridade com o analysis não muda | 5 (e sem ele o laço não entende 2 e 3) |
| F | log em DEBUG do texto de cada correção do Validator e dos nomes de schema de cada fragmento — **feito (24/nov)**: também onde a correção pôs os blocos que devolveu, antes das checagens; rodar com `LOG_LEVEL=DEBUG` | o que o log de hoje não deixou provar |

Cada um conserta um sintoma. A causa comum de 1 e 2 é a resposta grande (P32). Com a
proposta do P32, o A deixa de ser necessário (o código decide o lugar); B, C, D, E e F ficam.
O E vem da porta da camada 2 do `openapi_analysis`: a conferir se lá o `best_match` tem o
mesmo efeito.

### P32 — Uma peça por chamada, e o código monta o documento — fechado (11/dez)

**Fechado (11/dez).** Feito em 25/nov (`064a948`, `d56b0e2`) e medido em 11/dez (P33). O que
ficou dele está aberto como P35 (coerência entre peças) e P36 (edições que não acham o
lugar). O texto abaixo é o histórico.

**Estado:** feito (25/nov), depois dos consertos B–F, como combinado. Testes passam (119).
Rodado em 25/nov: 77% de contrato (59% em 24/nov), os 16 schemas. O que foi feito está em "O que foi feito", no fim
desta entrada.

**Por que.** Hoje o Planner pendura cada schema nas operações que o usam (o conserto do P1,
19/set), e cada chamada do Patcher escreve uma operação e os schemas novos dela numa resposta
só. Os erros desta execução se concentram na maior resposta (PATCH: 1 path e 8 schemas), como
o R2 em 20/set (17 schemas numa resposta). Na correção, o contrato é "a path item you return
replaces that path item, a schema you return replaces that schema": para consertar uma folha,
o modelo reescreve o bloco inteiro (o `Resource` com os 19 `$ref`), e foi assim que blocos
voltaram no lugar errado.

**A lógica:** cada chamada do LLM escreve uma peça pequena, com só o contexto dela, e o
código decide onde a peça vai e monta o documento.

1. **Uma peça por chamada:** um schema; uma operação, só com as regras dela (parâmetros, corpo,
   respostas); um callback.
2. **O modelo não decide o lugar:** o endereço sai do grupo da regra
   (`schema:MoiChange` → `components.schemas.MoiChange`); a chamada devolve só o conteúdo, e o
   código o põe no endereço.
3. **Cada chamada recebe só o que precisa:** as regras da peça; as cláusulas de origem dessas
   regras, pelo número de `section_title`, a partir das seções do Loader; os nomes dos outros
   schemas, para os `$ref`, sem o conteúdo; a parte da referência OpenAPI daquele construto
   (*Schema Object*, *Parameter Object*), nunca buscada por nome 3GPP. A busca por
   similaridade fica só como complemento, filtrada pela spec gerada e sem o anexo.
4. **Conferência por peça, antes de juntar:** shape check e validade na peça; uma peça errada
   é refeita sozinha. A correção depois da revisão vira **edição por lugar** (ação, lugar e
   valor, por correção, como o Validator já entrega), aplicada pelo código sobre o YAML
   anterior, sem reescrever o bloco.

**O que fica junto e o que separa:**

- **junto**, o que tem o mesmo endereço: um schema e a composição dele (o `oneOf`/`anyOf`, o
  membro `object` com as propriedades e o membro aninhado são todos do schema raiz);
- **como contexto, só para leitura**, o que a peça precisa ver: o pai de um `allOf` local (o
  prompt manda não repetir as propriedades herdadas) e os nomes dos outros schemas. No banco
  de 18/nov os cinco `allOf` herdam de `NotificationHeader`, externo;
- **separado**, o resto: um schema não depende do conteúdo de outro, só do nome, que vem na
  regra. Schemas da mesma família (`NotifyMoiCreation`, `NotifyMoiDeletion`, …) ficam
  separados também: juntá-los volta à resposta grande; a coerência entre eles vem das regras
  de mesma forma e do mesmo prompt, e o que divergir aparece na revisão.

**A separação é exata:** as 59 regras de schema do banco são endereçadas a
`components/schemas/<Nome>`, e o agrupamento já sai do endereço por código. A Phase C (o LLM
que liga schema e operação) deixa de ser necessária. Duas condições: o banco seguir o contrato
de endereço (59 de 59 hoje; uma regra fora dele aparece em `unplaced-rules`) e o padrão de nome
aceitar `-` e `.` (P31).

**O custo:**

- **mais chamadas:** na ProvMnS, umas 25 na construção (16 schemas, 4 operações, 5 callbacks),
  contra 4 hoje. Cada uma é bem menor, e nenhuma repete o documento inteiro nem 70 regras; o
  total de tokens tende a cair. As chamadas de schema são independentes e podem rodar em
  paralelo;
- **coerência entre peças**, como o estilo das descrições. Os nomes não são problema: os
  `$ref` vêm das regras;
- **mudança de desenho** no Planner, no Patcher e no grafo. Precisa ser medida contra a
  execução de 24/nov (59% de contrato na conferência rápida), porque o P1 mostrou que mexer na
  distribuição das regras pode derrubar o resultado.

**O que foi feito (25/nov):**

- **O plano é de peças** (`TargetOperation.kind`: `schema`, `security`, `operation`, `path`,
  `callback`, com `name`), na ordem schemas, esquemas de segurança, operações, parâmetros do
  path, callbacks. O Planner continua com o Pass 1 (legado) e a Phase A (operação nova ou
  anexada); o resto sai do endereço da regra, por código. Cada regra fica numa peça só. A
  Phase C (`pass2_schema_prompt`, `PlannerSchemaAttachment`) saiu, e o esquema de segurança
  deixou de ir para todas as operações.
- **Callbacks:** a chave do grupo passa a ser `callback:<path>:<método>:<nome>`, tirada do
  `openapi_object` (`...put.callbacks.notifyEvent.post.requestBody` → o callback
  `notifyEvent` do PUT). Sem o método que registra, o callback vai para cada operação do
  path, como antes. Um callback sem operação no plano vira lacuna em `unplaced-rules`.
- **O padrão de nome** aceita `-` e `.` (`[^/\s]+`), no Planner e no `composition_check`
  (P31).
- **O Patcher escreve uma peça por chamada** e devolve só o conteúdo (`PatcherPiece`);
  `utils/pieces.py` põe o conteúdo no endereço. O que não cabe ali é posto de lado e vai à
  revisão com o conteúdo: callbacks escritos dentro da operação, e qualquer coisa além de
  `parameters` na peça de parâmetros do path.
- **Contexto por peça:** as regras da peça; as cláusulas de origem, pelo número da cláusula
  no `section_title` das regras casado com o título das seções do Loader (até 12 mil
  caracteres por cláusula e 30 mil no total). **Nunca pelo `section_id`:** cada repositório
  numera as seções que lê na própria sequência, e na 28.532 a do banco está 2 atrás da do
  Loader (a regra do `Resource` tem `section_id` 202, que aqui é a 12.1.1.4.1a.3
  `CorrelatedNotification`). As 126 regras do banco de 18/nov acham a própria cláusula pelo
  número (teste);
  os nomes dos schemas do documento; para uma operação, os parâmetros que o path declara;
  a referência OpenAPI pelo construto da peça (*Schema Object*, *Callback Object*, …), com
  4 trechos em vez de 10; a base, quando já há conteúdo no endereço. A busca por similaridade
  só entra quando nenhuma cláusula é encontrada, filtrada sem o anexo. O "document so far"
  saiu do prompt. No Planner, a referência OpenAPI também passou a ser pedida pelo
  construto (*Paths/Path Item/Operation Object*), uma vez só.
- **Conferência por peça:** shape check e a estrutura OpenAPI 3.0 da peça (sem os `$ref`
  locais, que outras peças definem). A peça errada é escrita de novo uma vez, com o que
  estava errado e a resposta anterior.
- **Correção por edição** (`PatcherCorrectionEdits`: `set` ou `remove`, `where`, `value`),
  aplicada pelo código: os `set` na ordem, depois as remoções, do maior índice ao menor.
  Um `set` cria o que falta abaixo do lugar mais fundo que existe. Uma lista só cresce no
  fim, e um passo que é meia chave com ponto (chave aberta) é recusado. Depois das edições,
  o shape check roda no documento.
- **O Assembler:** uma peça de schema substitui o que estava no nome, porque foi escrita
  sobre aquilo. Entre operações, continua valendo o primeiro.
- **A revisão:** o Reflector revisa cada operação com as regras dela, dos parâmetros do
  path, dos callbacks dela e dos schemas que ela alcança, para que cada parte seja julgada
  pelas regras que a fizeram.

**Na ProvMnS com o banco de 18/nov** (só o plano e os prompts, sem LLM): 26 peças (16
schemas, 4 operações, 1 de parâmetros do path, 5 callbacks do PUT), nenhuma lacuna, cada
uma das 118 regras numa peça (8 ficaram de fora pela escolha de respostas de erro). O
prompt do PUT tem 6 regras e 3 cláusulas (12.1.1.1.1, 12.1.1.1.2, 12.1.1.3.2.1.3.1), cerca de
21 mil caracteres no total, contra 70 regras, o documento inteiro e 16 a 20 mil caracteres
só de referência em 24/nov; o maior prompt das 26 peças tem 29 mil (sem contar a
referência OpenAPI, que no teste veio vazia). O `Resource` vem com as 8 regras dele e a
cláusula 12.1.1.4.1a.1.

**Execução de 25/nov** (`provmns_20261125_005351.yaml`, log `run_provmns_20261125_005351.log`,
mesmo banco, spec e alvo de 24/nov, `LOG_LEVEL=DEBUG`), conferência rápida contra o oficial
Rel-18:

| | 24/nov | 25/nov |
|---|---|---|
| contrato exato | 113/191 (59%) | **147/191 (77%)** |
| ausentes / diferentes / extras | 65 / 13 / 70 | 31 / 13 / 64 |
| schemas do alvo | 12/16 | **16/16** |
| `$ref` sozinhos | 70/70 | 83/83 |
| validade OpenAPI 3.0 | — | válido |
| laço | 3 rodadas, 4 pendentes | 3 rodadas, 10 pendentes |
| custo | 50 chamadas, US$ 0,214, 350 s | 56 chamadas, US$ 0,149, 240 s até a 3ª correção (a última revisão não entra na conta gravada) |

- **Construção:** as 26 peças passaram na conferência na primeira tentativa; nenhum shape
  error na construção.
- **O que ainda falta no contrato é quase todo ordem**, não conteúdo: a conferência compara
  listas por posição. Os parâmetros do GET saíram na ordem das regras (`attributes`,
  `fields`, `scope`, `filter`, `dataNodeSelector`); o oficial usa outra ordem e escreve
  `required: false` explícito. As enums `ScopeType` e `CmNotificationTypes` seguem a ordem
  que o banco dá, diferente da oficial (do banco, não daqui). Faltam de fato
  `MoiChange.properties.path.$ref` e `PatchItem.properties.value.nullable`.
- **Defeito do meu `_set_at`, consertado no mesmo dia:** na rodada 3 o Validator escreveu a
  expressão do callback sem as chaves (`$request.body#/…`), e a edição criou os passos que
  faltavam; o shape check tirou o conteúdo, mas ficou um `$request: {}` vazio em
  `notifyMOICreation` e `notifyEvent` (o documento continua válido). Agora uma edição só
  cria o último passo; algo novo e mais fundo é escrito dando o pai com o conteúdo.
- **O laço ainda não converge, por correções que não se aplicam:** na rodada 1, 12 das 13
  correções vieram com a expressão do callback entre aspas simples
  (`'{$request.body#/…}'`), e o código, certo, não achou o lugar e não mexeu; na última
  revisão, as 10 pendentes pedem "serializar `4XX` como chave entre aspas", que é questão do
  YAML escrito, não do documento. Os dois são do Reflector/Validator, a decidir (P36).

### P3 — Propriedades sem tipo no documento — resolvido (11/dez)

**Resolvido (11/dez), junto com o P7.** Na execução de 25/nov não há tipo inventado (os 16
schemas são os do alvo), e as únicas propriedades sem tipo são `MoiChange.value`/`oldValue`
e `PatchItem.value`, que a regra dá como qualquer tipo (`{}`, N.36); a análise de 11/dez as
julga certas. O texto abaixo é o histórico.

**Estado:** aberto, em queda. 3 ocorrências em 20/set (eram 5 em 19/set, 7 na
execução intermediária).

O caso original — o callback `notifyMOICreation` com `href: {}`,
`notificationId: {}`, `eventTime: {}` — não ocorre mais, porque os schemas que o
descrevem voltaram com P1. As que restam são `value` e `oldValue` dentro de
tipos importados que o Patcher materializou localmente sabendo os nomes e não
os tipos.

*Atualização (24/nov):* continua sendo o P7, consertado junto: sem tipos inventados, as
propriedades sem tipo dentro deles também somem.

**É P7 se manifestando**, e não tem conserto próprio: quando o tipo deixar de
ganhar definição local, a propriedade sem tipo vai junto.

### R2 — `NotifyEvent` sai degradado quando a operação gera muitos schemas — resolvido (11/dez)

**Resolvido (11/dez), sem diagnóstico próprio.** Com o banco de 18/nov e uma peça por
chamada (P32), `NotifyEvent` saiu completo na execução de 25/nov (`allOf`, as propriedades,
`required [specificProblem]`), e a análise de 11/dez não acusa nada nele além do
`requestBody.required` do callback (P35), que é de outra peça. Se voltar, o primeiro
suspeito é uma resposta grande de novo. O texto abaixo é o histórico.

**Estado:** aberto, não diagnosticado.
**Impacto:** 10 das 28 folhas perdidas em 20/set.

`NotifyEvent` saiu como `{type: object}` — sem o `allOf`, sem propriedades —
enquanto em 19/set saiu completo. Os schemas vizinhos do mesmo grupo
(`NotifyMoiDeletion`, por exemplo) também perderam propriedades.

A diferença observável está na chamada que os produziu: o PUT gerou **17
schemas numa única resposta** em 20/set, contra 13 em 19/set. A suspeita é de
diluição — quanto mais schemas numa resposta, menos detalhe em cada um — mas
não está verificado.

Sem relação com a correção por blocos: isto acontece na geração da operação,
antes de qualquer rodada de revisão.

**Lado do banco (10/nov):** a definição de `NotifyEvent` estava numa cláusula sem
estilo de título (12.1.1.4.1a.10), que caía na seção anterior. O rulesbank resolveu
(N.10 e N.29 lá). No banco de 09/nov, `NotifyEvent` vem completo (`allOf`, 3
propriedades, `required [specificProblem]`). A degradação daqui acontecia na
geração e não depende disso, então continua sem diagnóstico. O banco novo é o teste
que separa as duas coisas.

### P7 — Tipo importado ganha definição local — resolvido (11/dez)

**Resolvido (11/dez).** O conserto de 24/nov (só se define o tipo que uma regra tem como
alvo; `$ref` local sem regra vira lacuna) foi confirmado na execução de 25/nov: 16 schemas,
os 16 do alvo, nenhum inventado, nenhum `$ref` local sem destino; a análise de 11/dez não
acusa schema a mais. O texto abaixo é o histórico.

**Estado:** aberto, com o lado do banco **mudado** (ver "O banco de 09/nov", no fim
desta entrada). **O maior dos que restam.** Em 20/set: 23 schemas contra os 16 do
alvo — os 7 a mais são tipos importados com definição inventada. (A subseção abaixo
cita 28 e 12: são os números de 19/set.)
**Origem:** `openapi_rulesbank/docs/problems/02_Problems_ProvMnS_LEGACY_ate_20261107.txt` §3.6 e §3.19(a).

**Releitura (24/nov): o mecanismo é do fluxo daqui, e o banco só mudou quantas vezes ele
age.** Dois pontos mandam definir um tipo que nenhuma regra define:

- o prompt do Patcher (`patcher_prompts.py`, campo `components`) manda incluir um schema
  "when this operation references it and the document does not define it yet";
- o Reflector acusa "names a schema this document does not define" (`_structural_checks`),
  e a correção atende acrescentando uma definição. Só as lacunas que o banco declara
  (P16) escapam.

No banco de 18/nov os `$ref` dos tipos importados vêm com o arquivo e
`rules_never_completed` está vazio, então há menos `$ref` locais sem regra, mas qualquer
um que sobrar (um tipo que o banco esqueceu, uma grafia trocada) ganha definição
inventada como antes.

**Consertado (24/nov), como decidido:**

- o prompt do Patcher define um schema só quando uma regra recebida o tem como alvo, e diz
  que um `$ref` local para um tipo sem regra fica como está (a frase "or when this operation
  references it" saiu);
- o Reflector marca o candidato "does not define" de um tipo que nenhuma regra (nem o
  legado) define como NO RULE DEFINES IT, com a ordem de deixar a referência; um tipo que
  uma regra define continua como candidato comum (o schema se perdeu e deve voltar);
- um candidato novo, SCHEMA WITHOUT A RULE, acusa um schema definido que nenhuma regra
  define e o legado não tem, para ser removido;
- o YAML escrito lista em `x-ai-generation.unresolved-references` cada `$ref` local sem alvo,
  dizendo se uma regra define o tipo (perdido) ou não (deixado sem definição).

Conferido com dados reais: no YAML de 20/set (`…184338`) a checagem acha exatamente os 7
tipos inventados (`AttributeValueChangeSet`, `ErrorResponse`, `ErrorResponseDefault`,
`ErrorResponseGet`, `ErrorResponsePatch`, `Filter`, `Uri`); o YAML oficial, com o banco
de 18/nov, não tem nada inventado nem sem alvo. `utils/reference_gaps.py`;
`tests/unit/test_reference_gaps.py` (9 testes). Não medido numa execução real.

Texto da decisão: definir um schema só quando
uma regra o tem como alvo (`components/schemas/<Nome>`). Um `$ref` local sem regra fica
como está, visível, e é registrado como lacuna; uma checagem em código acusa ao Reflector
um schema definido sem nenhuma regra. É a decisão de 10/nov (lacuna visível em vez de
definição inventada), estendida a todo tipo sem regra e não só aos que o banco declara.
Efeito esperado: o contador de `$ref` quebrados sobe, e os schemas inventados somem
(e com eles o P3).

#### O que mudou depois de P1

Eu previa que os `$ref` para tipos importados continuassem quebrados depois da
correção da Phase C. Não foi o que aconteceu: **o Patcher passou a materializá-los
localmente**, inventando uma definição para cada. O documento tem 28 schemas onde
o alvo tem 16, e os 12 a mais são exatamente os tipos importados:

```
AttributeNameValuePairSet, AttributeValueChangeSet, DateTime, ErrorResponse,
ErrorResponseDefault, ErrorResponseGet, ErrorResponsePatch, Filter,
NotificationId, SpecificProblem, SystemDN, Uri
```

Tecnicamente válido — nenhuma referência aponta para o vazio, e por isso o
contador de `$ref` quebrados zerou. Semanticamente errado: um tipo importado com
definição local é uma cópia que diverge da original na próxima release do
documento de origem.

**A troca é ruim para diagnóstico.** Antes o defeito gritava (`$ref` apontando
para nada); agora é silencioso — um schema plausível a mais no meio de 28. Se o
número de `$ref` quebrados for usado como métrica, ele passa a dar verde para um
documento que piorou neste aspecto.

É também a raiz das propriedades sem tipo que restaram (5 ocorrências: `value` e
`oldValue` em `AttributeValueChangeSet`, `value` em outro ponto): o Patcher sabe
o nome da propriedade e não o tipo, porque o tipo está no outro documento.

Uma especificação importa tipos de outros documentos. Esses tipos não têm regra
de definição no banco — e não deveriam ter, porque quem os define é o outro
documento. Quando uma regra os referencia, o `openapi_value` costuma trazer só
`#/components/schemas/<Tipo>`, e o generator escreve isso literalmente: nasce uma
referência local para um schema que ninguém define.

O banco mediu o tamanho disso do lado dele: 33 `$ref` internos quebrados contra
9 externos corretos, e anotou que **os 33 são todos tipos importados**. Os 9 que
saíram certos vieram de seções onde o `allOf` já carregava o `$ref` completo — ou
seja, a informação chega quando está embutida no valor, e se perde quando não
está.

#### Medido no banco i20 (2026-09-19) — a informação em grande parte não está lá

Minha primeira proposta era usar o campo `references` da regra para decidir o
documento de origem. **Medi, e ele quase sempre vem sem documento:**

```
referências com `file` preenchido :  9   (NotificationHeader 4, Dn 2,
                                          NotificationId 2,
                                          AttributeNameValuePairSet 1)
referências com `file` VAZIO      : 48   (ErrorResponse 17, Resource 3,
                                          Filter 3, CorrelatedNotification 3, …)
```

Os 9 preenchidos são exatamente os 9 `$ref` externos que o rulesbank mediu como
corretos — batem um a um. Ou seja: **onde o banco sabe o arquivo, ele já acerta;
onde não sabe, ninguém sabe.** O `schema_name` vem sempre, o `file` quase nunca.

Então não há vínculo escondido para o generator aproveitar. O que **existe** e o
generator não usa é a informação negativa:

```
schemas que o banco DEFINE         : 16
schemas REFERENCIADOS e não definidos : 15
  AttributeNameValuePairSet, AttributeValueChangeSet, DateTime, Dn,
  ErrorResponse, ErrorResponseDefault, ErrorResponseGet, ErrorResponsePatch,
  Filter, NotificationHeader, NotificationId, NotificationType,
  SpecificProblem, SystemDN, Uri
```

Esses 15 o banco referencia mas nunca define — e **não é omissão, é o formato**:
tipos importados não têm cláusula neste documento. O generator hoje não distingue
"schema que se perdeu no caminho" de "schema que nunca esteve aqui", e escreve
`$ref` local para os dois.

**O que dá para fazer sem o arquivo:** separar as duas populações, que é
computável do banco inteiro (define? / referencia?). Isso não produz o `$ref`
externo correto, mas impede que a ausência seja tratada como defeito a consertar,
e dá ao Reflector a diferença entre "falta um schema" e "este tipo vem de fora".

**O que NÃO dá:** inventar o nome do arquivo. Sem `file`, escrever
`TS28623_ComDefs.yaml` seria conhecimento de uma spec específica — proibido. O
conserto completo depende de o rulesbank preencher o `file`, e é lá que ele deve
ser pedido.

#### O banco de 09/nov — o pedido foi atendido em grande parte (conferido em 10/nov)

O rulesbank implementou em 19/out uma cascata para o nome do arquivo (RASTREIO de
lá, "A solução implementada: cascata de resolução do filename"): helper_context →
anexo, lido só por regex e nunca por prompt → RAG → vazio com gap declarado. Desde
07/nov a errata dá os arquivos que só o Anexo A diz. No banco de 09/nov:

```
referências                       : 70
com `file` preenchido             : 31  (ErrorResponse 14, NotificationHeader 5,
                                         Filter 3, AttributeNameValuePairSet 3,
                                         Dn 2, NotificationId 2, Uri 1,
                                         AttributeValueChangeSet 1 — todos ComDefs)
sem `file`, tipo LOCAL (correto)  : Resource, Scope, PatchItem, NotifyMoi*, …
sem `file`, tipo IMPORTADO        : ErrorResponseDefault 3, ErrorResponseGet 3,
                                    ErrorResponsePatch 1, AdditionalText 1
                                    (+ SpecificProblem no valor)  → R3: N.7, N.34
```

O que muda aqui:

- para os tipos comuns, o `$ref` externo **chega pronto** na regra. Falta conferir
  que o generator o copia como está — o prompt diz "an external $ref is copied
  verbatim" — e que o Reflector não o trata como quebrado (o `_LOCAL_REF` só olha
  `#/components/schemas/…`, então um externo nunca é candidato: certo);
- o que sobra são os **defeitos declarados** do banco (R3). Eles estão em
  `metadata.rules_never_completed`, com o motivo. A separação "define? / referencia?"
  proposta acima continua valendo, e agora tem uma fonte melhor: o banco **diz**
  quais `$ref` ficaram incompletos. Usar esse campo é o P16;
- o mecanismo que inventa a definição local (Patcher ou correção materializando o
  tipo para o `$ref` resolver) não mudou. Com menos `$ref` locais pendentes, ele tem
  menos onde agir, mas age igual sobre os que sobram.

**16/nov — para os `$ref` que o banco declara incompletos:** o `rules_never_completed`
passou a ser lido (P16). A regra chega ao Patcher marcada como lacuna declarada, com a
ordem de não definir o tipo, e o Reflector recebe o candidato "schema não definido"
como DECLARED GAP, a não consertar. Decisão aplicada (recomendação de 10/nov): o
documento fica com a referência sem alvo, visível, em vez de uma definição inventada;
o contador de `$ref` quebrados sobe por isso, e é o esperado. Continua aberto para os
tipos importados que o banco **não** declara: aí o mecanismo é o de antes.

### P10 — Relatório do Patcher e schemas vazam para dentro da operação (regressão?) — resolvido (11/dez)

**Resolvido (11/dez).** Confirmado na execução de 25/nov: nenhuma chave de relatório
(`applied`/`skipped`/`removed`) no documento, nenhum schema dentro de operação, e o YAML é
válido; com o P32, o código põe cada peça no endereço e a correção é por edição, então o
modelo não devolve mais blocos inteiros. O texto abaixo é o histórico.

**Estado:** causa achada no código (10/nov). Consertado em parte em 12/nov: o
relatório do modelo (`applied`/`skipped`/`removed`) passa a ser removido em
qualquer profundidade (`_strip_report_keys`, que preserva chaves que são nomes,
como uma propriedade chamada `removed`), com aviso no log
(`tests/unit/test_correction_report_keys.py`). O que faltava em 12/nov (o saneador da
forma) entrou em 16/nov, abaixo. **Estado (24/nov): consertado no código; falta só
confirmar numa execução real** (a medição do PLANO, passo 5).

**Consertado (16/nov):**
- **shape check** (`utils/document_shape.py`), nos dois merges (Assembler e
  correção): o que está onde o OpenAPI 3.0 não permite não entra no documento e vira
  um *shape error* (onde estava, qual regra fere, o conteúdo). Nada é movido. Os
  erros acumulam em `shape_errors` no estado; o Reflector os recebe como candidatos
  estruturais, com o conteúdo, e decide se o documento ficou sem algo; o Validator
  recebe os mesmos erros e escreve o conserto que põe o conteúdo no lugar certo;
  o Patcher aplica na rodada de correção que já existe. Cada erro é revisto uma
  vez (o Reflector o passa adiante e o tira do estado). Decisão do usuário: o
  conserto vem do laço de revisão existente, sem chamada nova;
- **validade OpenAPI 3.0** (`utils/openapi_validity.py`): as mesmas três checagens
  da camada 2 do `openapi_analysis` (`schema`, `local_ref`, `semantics`), com a
  mesma biblioteca (`openapi-spec-validator` 0.9.0, dependência nova) e o mesmo
  stub para `$ref` externo, sobre o documento como é publicado. Os problemas entram
  como candidatos do Reflector. Paridade conferida: o YAML de 20/set 19:41 dá
  exatamente os 18 problemas que o analysis mediu (11 `schema`, 7 `local_ref`); os
  YAMLs oficiais da ProvMnS e da PerfMnS saem válidos e passam pelo shape check
  intactos.

Testes: `tests/unit/test_document_shape.py`, `tests/unit/test_openapi_validity.py`.
Não medido numa execução real.
**Origem:** `openapi_analysis` (avaliação do generator, camadas 1 e 2), 2026-10-06.
**Execução:** `data/outputs/test_pipeline/provmns_20260920_194130.yaml` — a rodada
de 20/set das **19:41**, posterior à de referência (`…184338`).

Defeitos que constam como **resolvidos** aqui (P4 e "Bugs do modo de correção do
Patcher") reaparecem nesta execução:

- **o relatório do modelo sobre o próprio trabalho vazou para o YAML.** Em
  `paths./{className}={id}.put.callbacks` há as chaves `applied` (lista de caminhos
  que o modelo diz ter alterado: `components.Resource`,
  `components.schemas.MoiChange`, `paths./{className}={id}.patch.requestBody.responses`…)
  e `removed`; em `paths./{className}={id}.put` há `skipped`, com o texto: *"The
  requested schema blocks are included under the path-item correction payload because
  the patcher response schema does not permit a separate root components block in the
  same correction object."* O filtro de `patcher.py` (~504-511,
  `k not in ("applied", "skipped", "removed")`) não pega esses níveis;
- **schemas fora de `components.schemas`.** O `skipped` acima explica: sem poder
  devolver `components` na raiz da correção, o modelo pôs os schemas dentro do
  fragmento da operação — há `components` em `put` e em `put.callbacks` (Resource,
  Scope, MoiChange, NotifyMoiChanges, PatchOperation, ErrorResponsePatch), um **path
  chamado `components`**, e `MoiChange` / `NotifyMoiAttributeValueChanges` direto em
  `components` (fora de `schemas`);
- **chaves que não são operação no path item:** `notifyMOIDeletion` e
  `$request.body#/notificationTarget` em `paths./{className}={id}`; um callback com o
  nome de uma expressão (`put.callbacks.'$request.body#/notificationTarget'`);
- **`responses` dentro do `requestBody`** do PATCH.

Medido pelo `openapi_analysis`: o documento **não é OpenAPI 3.0 válido** — 18
problemas (11 de estrutura contra o JSON Schema oficial do OpenAPI 3.0 e 7 `$ref`
internos quebrados: `MoiChange`, `AttributeValueChangeSet`, `ErrorResponsePatch` não
existem em `components.schemas`). Contrato 38/169 (22,5%), contra 62/169 da rodada de
28/ago. As duas rodadas anteriores avaliadas lá (`…232853` de 28/ago) são válidas.

O que verificar primeiro: o caminho de **correção** do Patcher — onde os campos de
relatório são filtrados (só no nível de cima?) e qual formato de resposta impede o
modelo de devolver `components` na raiz. Relatório completo:
`openapi_analysis/data/outputs/generator/ProvMnS/provmns_20260920_194130.txt`.

#### Causa (leitura do código em 10/nov)

A execução das 19:41 é anterior ao commit `98d0fdc` (20:15), mas o código atual
**não fecha** nenhum dos caminhos vistos nela:

- **o filtro olha só o primeiro nível.** `content_only` (`patcher.py:508-512`) tira
  `applied`/`skipped`/`removed` das chaves diretas de `corrected.paths` e
  `corrected.components`. Um `applied` em `paths./x.put.callbacks` passa;
- **o merge aceita qualquer chave.** O `merge` da correção (`patcher.py:496-502`) e
  o `_deep_merge` do Assembler (`assembler.py:55-80`) põem no documento o que vier:
  um path chamado `components`, uma chave que não é operação no path item, um
  schema direto em `components`. O RASTREIO de 19/set já anotava que "a guarda no
  Assembler segue não implementada". O P4 foi fechado pelo prompt, não por código;
- **a revisão não vê esses casos.** `_structural_checks` (`reflector.py:77`) não
  confere a forma do documento. `_unreviewed_yaml` (`reflector.py:360-365`) só
  recolhe, dentro de um path válido, as chaves que são método HTTP, e de
  `components` só `schemas`. Então `notifyMOIDeletion` sob o path item, ou
  `components.MoiChange`, só chegam à segunda passagem, pelo documento inteiro, e
  nunca como candidato determinístico.

O "não permite um bloco `components` na raiz", no `skipped`, não corresponde ao
schema atual: `PatcherCorrectedDocument` tem `components` na raiz. Ou a resposta é
de um estado intermediário daquela sessão, ou o modelo leu mal o schema. Os
defeitos do YAML não dependem disso: com o código de hoje eles entram igual.

**Conserto genérico (vale para qualquer MnS):** um saneador da forma do documento,
aplicado em todo merge (Assembler e correção):
- chave de `paths` começa com `/`;
- um path item só aceita os métodos, `parameters`, `summary`, `description`,
  `servers` e `$ref`;
- `components` só aceita as chaves fixas da especificação;
- os campos de relatório são removidos em qualquer profundidade.

O que for recusado é registrado no log, nunca descartado em silêncio. Além disso, o
`openapi-spec-validator` como checagem estrutural do documento final (já previsto
no NODES.md), alimentando os candidatos do Reflector.

### P29 — O Patcher não monta o `oneOf` que o banco passou a escrever (N.31 lá) — resolvido (11/dez)

**Resolvido (11/dez).** Confirmado na execução de 25/nov: `Resource` com `oneOf` de dois
membros, o `object` com `type`, `properties`, `required` e `additionalProperties`, e o
`anyOf` aninhado; a análise de 11/dez não acusa erro no `Resource`. O texto abaixo é o
histórico.

**Estado:** consertado (24/nov), opção (ii), ainda não medido numa execução real.

- **Prompt do Patcher** ("SCHEMA COMPOSITION"): cada membro pela forma da regra; as
  propriedades, o `required` e o `additionalProperties` do raiz vão dentro do membro
  `object`, nunca ao lado do `oneOf`/`anyOf` (com o motivo da norma); a regra `anyOf` do
  raiz é o membro aninhado, escrito uma vez; o `Resource` como exemplo; com dois membros
  `object`, escrever sem adivinhar.
- **Checagem em código** (`utils/composition_check.py`), candidato COMPOSITION MISASSEMBLED
  no Reflector: conteúdo do membro escrito ao lado do `oneOf`/`anyOf`, e a composição
  aninhada escrita ao lado em vez de dentro. Não move nada; o laço de correção conserta. Só
  `oneOf`/`anyOf`: no `allOf` as duas posições são legais (o Reflector já diz isso).
- **Dois membros `object`:** não checado; registrado em
  `x-ai-generation.ambiguous-compositions`.
- Conferido: o `Resource` oficial passa com o banco de 18/nov; a montagem errada é acusada
  (2 candidatos). `tests/unit/test_composition_check.py` (7 testes).

**A norma decide a montagem (análise de 24/nov).** No `oneOf` a instância casa com uma e só
uma alternativa, no `anyOf` com uma ou mais (OpenAPI 3.0.1, Schema Object; TS 29.501
5.2.4.5), e palavras-chave no mesmo nível de um schema valem todas ao mesmo tempo. Testado
com um validador JSON Schema (os `$ref` externos trocados por um schema local):

| Instância | Oficial: propriedades no membro `object`, `anyOf` aninhado | Errada: propriedades no raiz, `anyOf` ao lado do `oneOf` |
|---|---|---|
| recurso genérico `{id}` | válida | inválida (o `anyOf` do raiz exige um NRM) |
| recurso de NRM | válida | inválida (exige `id` e casa com os dois membros do `oneOf`) |

A forma errada recusa todos os recursos; a única leitura das regras do banco é a oficial.
A camada 1 do `openapi_analysis` dava as mesmas 8 regras para as duas montagens (endereça
tudo pelo raiz); o usuário informou em 24/nov que o conserto lá já foi feito
(`judge/group_parts.py` trata as chaves de um membro inline escritas no raiz).

**Decisão do usuário (24/nov): opção (ii).** O prompt do Patcher aprende a forma, e uma
checagem em código confere a montagem e acusa ao Reflector, sem mover nada, como o shape
check. Descartadas: (i) só o prompt (um erro do LLM passaria sem ninguém ver fora das
execuções medidas) e (iii) o código montar sozinho (move conteúdo, contra o que foi
decidido para o shape check).

Em 18/nov o rulesbank convencionou como escrever uma composição (RASTREIO de lá,
"`oneOf`/`anyOf` como regra"; é a forma em que o `openapi_analysis` extrai):

- `oneOf`/`anyOf` é **uma** regra no schema raiz, com a lista dos membros em ordem: tipo
  nomeado → `$ref: '<ref>'`; primitivo → o tipo; objeto inline → `object`; composição
  aninhada → `<palavra-chave>: [<membros>]`;
- uma composição aninhada é também uma regra própria no raiz;
- as propriedades, o `required` e o `additionalProperties` de um membro objeto inline são
  regras do raiz.

O banco de 18/nov traz o `Resource` assim: `oneOf = [object, anyOf: [<19 $ref>]]`,
`anyOf = [<19 $ref>]`, as 4 propriedades, `required [id]` e `additionalProperties`. O
Patcher (`patcher_prompts.py`, "SCHEMA COMPOSITION") só sabe pôr as propriedades próprias
no 2º membro de um `allOf`. Não monta o membro `object` de um `oneOf` com as propriedades
do raiz, e tende a escrever a regra `anyOf` como palavra-chave solta ao lado do `oneOf`, em
vez de membro aninhado. Sem isso, o `Resource` sai errado na medição, mesmo com o banco
certo.

**Limite do banco, não do generator:** com dois membros inline (FaultMnS
`ThresholdLevelInd`: `up` num, `down` no outro), as regras endereçadas pelo raiz não dizem
de qual membro é cada propriedade. Aí o generator não tem como remontar; registrar e não
adivinhar.

### P6 — O laço de correção não convergia (2026-09-20)

Terminava sempre por limite de rodadas, com fixes pendentes (8 na execução de
19/set). Em 20/set fecha sozinho: rodada 1 → 1 fix, rodada 2 → 1 fix, rodada 3
→ `Validator → nothing to fix`.

A causa não era o revisor. Eram duas, e as duas foram corrigidas:

- o Patcher recriava o `components` aninhado a cada fragmento, e o laço gastava
  as rodadas limpando sujeira que o gerador reproduzia (ver P4);
- a chamada de correção pedia o **documento inteiro** de volta (ver abaixo), o
  que a tornava lenta o bastante para estourar o timeout.

### P5 — O laço de correção apagava uma operação inteira (2026-09-20)

Um `remove` apontado para uma folha apagava o ancestral, porque o merge
comparava caminhos com `startswith` sobre string e testava em cada nível da
descida: `"…put.responses.default".startswith("…put")` é verdadeiro, e o PUT
saía inteiro com seus 5 callbacks.

Corrigido trocando inferência por declaração: o merge **nunca remove nada**, e
o modelo declara em `removed` o caminho exato do que tirou; a remoção navega
os segmentos até o pai e tira só a última chave. Um caminho que não resolve é
logado, não silenciado.

Verificado em 20/set: o PUT sobrevive com os 5 callbacks, e nas execuções
intermediárias o aviso `declared a removal of … which the document does not
have` apareceu sem nada ser apagado.

### P4 — `components` aninhado dentro de `paths` (2026-09-20)

O Patcher devolvia o bloco `components` dentro do campo `paths` do fragmento —
e como o fragmento é mesclado em `final_openapi["paths"]`, o que deveria ser
irmão virava um path chamado `components`. Na pior execução eram **24 schemas
presos ali**, cópia inteira do documento, com os `$ref` apontando para o topo
e quebrando.

Piorou temporariamente quando o Patcher passou a receber o documento inteiro:
vendo um documento com `paths` e `components`, ele devolvia algo com a mesma
forma. A correção foi separar no prompt o que se **lê** do que se **devolve** —
o documento é contexto, o fragmento é só o que a operação acrescenta — e
enumerar as chaves permitidas em `paths`.

Verificado em 20/set: as 4 operações produziram `1 path block` cada, e `paths`
tem só `/{className}={id}`.

### A correção pedia o documento inteiro de volta (2026-09-20)

`PatcherCorrectedDocument` exigia *"the complete `paths` block"* e *"the
complete `components` block"*: para aplicar 7 consertos pontuais, o modelo
reescrevia ~20 000 caracteres, três vezes por execução.

É a origem de boa parte do que foi investigado nesta sessão. As defesas
espalhadas pelo código — mesclar chave a chave, tirar `applied`/`skipped` do
YAML, recusar remoções não pedidas — existiam todas para conter uma reescrita
que ninguém queria. O comentário dizia "o documento é editado, não gerado de
novo"; o schema pedia o contrário.

E quebrou de vez quando o documento cresceu: 3 tentativas de 60 s falharam,
`with_structured_output` devolveu `None` em vez de lançar, e `corrected.paths`
derrubou a execução inteira.

Corrigido em duas partes: o schema e o prompt passam a pedir **só os blocos
alterados** (o documento continua indo inteiro como contexto de leitura), e um
`None` passa a gastar a rodada em vez de matar a execução.

Medido: rodada de correção de ~5 min (timeout) para **2 s e 7 s**; execução de
US$ 0,17/476 s para **US$ 0,096/234 s**.

### Reflector cego e truncado (2026-09-20)

Duas retenções de informação, nos dois extremos da revisão:

- a segunda passagem truncava o documento em 24 000 caracteres, e o documento
  tinha 26 756 — os últimos 10% nunca eram revisados, em silêncio;
- a primeira passagem montava fatias pelo plano (`paths[path][method]`), então
  **nada fora de uma operação planejada chegava à revisão**: um `components`
  aninhado, um método solto no nível de `paths`, nenhum deles existia para o
  revisor.

Corrigido: a segunda passagem recebe o documento inteiro, e uma passagem nova
cobre tudo que as fatias não alcançaram. Em 20/set ela encontrou 4 problemas
que antes eram invisíveis, e os candidatos determinísticos saltaram de 1 para
51 — não porque as checagens mudaram, mas porque passaram a varrer o documento
todo.

### Parâmetros duplicados entre path e operações (2026-09-20)

Os 7 parâmetros apareciam no nível do path **e** repetidos em GET, PATCH e
DELETE. A duplicação deslizava os índices e estragava a comparação.

A causa era o Patcher escrever às cegas: recebia apenas uma lista de nomes de
schemas (`"Resource, Scope, …"`) e nada da estrutura, então cada chamada
reescrevia os parâmetros do path dentro da sua própria operação. Corrigido
dando-lhe o documento construído até ali — ~6,7k tokens sobre os ~10k que o
prompt já usava, contra menos de 1k de economia que a omissão trazia.

Verificado em 20/set: os 7 no path, zero repetições nas operações.

### A capa lida do texto errado (2026-09-20)

Ao cortar o anexo na leitura (`normative_only`), passei a dar à chamada que lê
a capa o texto já reduzido — e a capa fica **acima** do sumário, que é o
primeiro corte. O documento saiu sem `version`, sem `copyright` e sem
`externalDocs`.

Corrigido separando as duas leituras: a capa vem do documento como está, o
resto do texto normativo. Metadata voltou de 43% para 71%.

### O anexo entrava no "texto normativo" (2026-09-20)

`_normative_text` cortava na **última** ocorrência de "Annex" — mas o sumário
lista os anexos antes do corpo, e o documento tem Anexos A, B e C. O corte caía
no Anexo C, deixando A e B dentro do texto dito normativo. O Anexo A é o YAML
alvo: 610 mil caracteres a mais, incluindo a resposta que o pipeline existe
para derivar.

Afetava a dedução dos `servers` tanto quanto a leitura do título. Corrigido
cortando o sumário primeiro e os anexos no primeiro cabeçalho restante,
aplicado uma vez na leitura do documento.

### P1 — A Phase C do Planner descartava regras de schema (2026-09-19)

**A causa dominante.** A Phase C pergunta a um LLM quais operações usam cada
schema, e tratava "nenhuma operação usa" como motivo para descartar a regra. Com
4 operações e 16 schemas a cadeia operação→schema→schema ficou longa demais e 49
das 122 regras caíram, levando 11 dos 16 schemas do alvo com elas.

Correção em `planner.py:613-630`: uma regra que define um schema é a autoridade de
que o schema pertence ao documento; qual operação o referencia é outra pergunta, e
responder "nenhuma" não autoriza descartar a definição. Um schema não reclamado é
anexado à primeira operação, que apenas o carrega.

Medido: contrato **17% → 46%**, regras cobertas 97/122 → **121/122**, schemas
5/16 → **16/16**. Mais barato (US$ 0,166 → 0,143) e mais rápido (537s → 358s).

### P2 — `$ref` para schemas não definidos (2026-09-19) — *fechado como métrica*

De 16 para **0** no contador, por duas vias, e só uma era a prevista:

- schemas que o banco define voltaram por P1— este é o conserto real;
- tipos importados **saíram do contador sem serem resolvidos**: o Patcher lhes
  deu definição local. Nenhuma referência aponta para o vazio, então o contador
  fica verde, mas o documento tem 28 schemas onde o alvo tem 16.

Ou seja: **a métrica fechou, o problema mudou de lugar** — está em P7. Registrado
aqui como advertência: contar `$ref` quebrados não distingue "a referência foi
resolvida" de "o alvo foi inventado".

### Bugs do modo de correção do Patcher (2026-08-23)

Três defeitos determinísticos que faziam a revisão estragar um documento bom,
corrigidos e verificados no PerfMnS:

- a correção substituía blocos inteiros (`updated["components"] = ...`), apagando
  schemas quando o modelo devolvia só o que tocou;
- `applied` e `skipped` — o relatório do modelo sobre o próprio trabalho —
  vazavam para dentro do YAML publicado;
- o conjunto `covered` era montado por regex sobre o YAML e capturava a chave
  `schemas` em vez dos nomes, fazendo os schemas alcançáveis serem revisados uma
  segunda vez fora do contexto da operação.

### Reasoning desligado em vez de omitido (2026-09-15)

`REASONING_EFFORT=none` enviava `{"reasoning": {"enabled": False}}` ao
OpenRouter. O rulesbank mediu que o flag de desativação dá respostas piores do
que omitir o parâmetro — 8 execuções de cada, temperatura 0. Agora `none` omite.

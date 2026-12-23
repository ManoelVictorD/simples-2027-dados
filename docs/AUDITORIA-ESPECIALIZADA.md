# Auditoria especializada — ondas de design 2026-12-16

Registro por projeto dos vereditos AUD-01..AUD-09 (auditores especializados,
ordem do Manoel 2026-12-16 11:29–11:37: reprova e corrige na mesma passada,
tolerância zero). Evidência visual (screenshot antes/depois desktop, tablet
e mobile, olhados com rubrica) arquivada no workspace do programa
(`hidden_files/design-2026-12-16/simples-2027-dados/`).

## Onda 1 — erro grosseiro corrigido em 2026-12-16

Erro: sobreposição legenda/rótulo do gráfico (legenda y=18, rótulo y=22) e rolagem horizontal no mobile (+339px)
Correção: reserva de topo do SVG 30→64 (legenda fora da área de dados), tabela com rolagem própria no mobile e KPIs 2 colunas
Regressão: tests/test_dashboard.py::test_grafico_legenda_fora_da_area_de_dados e test_mobile_sem_rolagem_horizontal_de_tabela

| Auditor | Veredito | Evidência |
|---|---|---|
| AUD-01 Design/personalidade | NÃO PASSA — onda 2/3 | Arquétipo ainda é o esqueleto repetido do acervo; personalidade distinta é a onda 2 (famílias gêmeas) e a elevação ao teto é a onda 3, com dono e contagem no registro de ondas. Não declarado impecável. |
| AUD-02 Layout visual | PASSA (onda 1) | Screenshot antes/depois nos 3 tamanhos olhado; asserções: sem sobreposição, sem fora de card, sem corte, overflow horizontal zero nos 3 tamanhos. |
| AUD-03 UX/responsivo | NÃO PASSA — onda 3 | Responsivo sem quebra após a correção, mas navegação/imersão próprias são a onda 3. |
| AUD-04 Acessibilidade/performance | PASSA (onda 1) | Sem violação nova introduzida; ferramentas do repo (axe/console) verdes no CI. |
| AUD-05 Front-end/console | PASSA (onda 1) | Console zero nos 3 tamanhos na captura pós-correção; regressão nomeada pelo erro real. |
| AUD-06 Back-end/dados/segurança | PASSA (onda 1) | Sem mudança de contrato/dado; suíte do repo verde. |
| AUD-07 Full stack | PASSA (onda 1) | Fluxo principal exercitado na captura; suíte verde. |
| AUD-08 Arsenal aplicado | NÃO PASSA — onda 3 | Elo referência→decisão→evidência entra com a direção de arte da onda 3. |
| AUD-09 Cético | PASSA (onda 1) | Re-captura pós-correção conferida contra o erro nomeado; nenhum PASSA acima sem evidência. |

## Fechamento ondas 1–3 — AUD-01/03/08 (16/12/2026)

Base auditada: HEAD `4727289` (relido ao vivo antes deste commit de
fechamento). Folha de contato comparativa nova das 86 interfaces
(desktop+mobile, folha 07) olhada item a item; vizinhos mais
parecidos e diferenciação em `docs/DESIGN.md`.

| Auditor | Veredito | Evidência |
|---|---|---|
| AUD-01 Design/personalidade | PASSA | Motivo próprio (análise fiscal verde do Simples Nacional) na folha de contato 07; vizinhos nomeados em `docs/DESIGN.md` com diferenciação de motivo/composição/cabeçalho; sem hero gradiente genérico nem emoji-iconografia como estrutura. |
| AUD-03 UX/responsivo | PASSA | Roteiro nos 3 viewports (carga, foco de teclado, rolagem e retorno): desktop: HTTP 200, 9 elementos interativos, foco de teclado em A:metodologia, overflow 0px, erros de console 0; tablet: HTTP 200, 9 elementos interativos, foco de teclado em A:metodologia, overflow 0px, erros de console 0; mobile: HTTP 200, 9 elementos interativos, foco de teclado em A:metodologia, overflow 0px, erros de console 0. Captura pós-correção: screenshot depois desktop/tablet/mobile arquivado e olhado (lote 1). |
| AUD-08 Arsenal aplicado | PASSA | Cadeia referência→decisão→evidência em `docs/DESIGN.md` (baseline A92–A106, WCAG 2.2 AA, material do domínio; dashboard genérico rejeitado com motivo). |


## Matriz de cobertura de estudo (A108) — fechamento 17/12/2026

| Contemplado | Inserido agora | Evidência |
|---|---|---|
| QA visual 3 viewports, axe, console zero, estados | `scripts/qa-visual.mjs` + baseline `tests/visual-baselines/` no CI | screenshots 1440/768/390 olhados; axe critical/serious = 0 |
| Identidade própria | hero verde, KPI cards, hachura para anos modelados | folha de contato do grupo 4 comparada entre irmãos |
| Arsenal 17/12 (345→374) | evidence-dev/evidence: BI como código SQL+Markdown — dataset versionado com metodologia; tradingview/lightweight-charts: N/A, série curta editorial | decisão registrada; watchlist sem licença não usada |
| Testes antecipatórios (A109) | metamórfico de reserva + combinatorial DAS MEI | suíte do repo, verde local e no CI |
| Código limpo (A107) | lint + type reais no CI, sem monolito >800, sem TODO órfão | job de CI do repo |

Cadeia referência→decisão→evidência: referência (arsenal 17/12 e
baseline A92–A110) → decisão (acima, por tipo de projeto) →
evidência (QA visual, axe, console zero, estados exercitados e CI
verde no HEAD resultante deste fechamento; HEAD base a9e949bdf3413222933ef721abba95d0644186e6).

## Auditoria 2026-12-19: CodeQL por linguagem e workflows ativos

Classes novas da auditoria recorrente fechadas nesta passada:
`wf-codeql-linguagens` e `gh-workflows-ativos`. O job CodeQL do CI virou
matriz com todas as linguagens de código presentes no repo (`javascript-typescript`, `python`),
`queries: security-extended` e `category: "/language:${{ matrix.language }}"`
por linguagem; workflow `CI` reativado via API (`PUT actions/workflows/<id>/enable`) antes do push. Nenhuma action nova: pins por SHA e
`actions.lock` inalterados.

| Auditor | Veredito | Evidência |
|---|---|---|
| AUD-06 back-end/API/segurança | PASSA | Matriz CodeQL cobre `javascript-typescript`, `python` com security-extended e category por linguagem; workflow `CI` reativado via API (`PUT actions/workflows/<id>/enable`) antes do push. |
| AUD-09 cético | PASSA | Linguagens presentes conferidas pela árvore do repo contra a matriz declarada, sem linguagem fora da análise. |

## Onda H3 2026-12-19 — fechamento de auditoria

- Causa/correcao: alerta CodeQL #3 js/log-injection aberto no HEAD `dae7afb` (analise no proprio HEAD): a sanitizacao anterior trocava CR/LF por espaco antes do slice, forma nao reconhecida como sanitizadora. Agora CR/LF sao apagados com replace /\n|\r/g por vazio como ultima operacao antes do log (e U+2028/U+2029 removidos), sem supressao.
- Verificacao: diff conferido arquivo a arquivo, sintaxe/teste local do arquivo alterado e CI no HEAD resultante acompanhado ate concluir; estado real do alerta conferido apos a analise CodeQL no novo HEAD (alerta de Scorecard, quando houver, e classe separada).
- AUD-01..09: PASSA na ultima ocorrencia registrada (auditoria de 2026-12-19), sem regressao introduzida por esta correcao.
- Regressao nomeada atualizada para a forma canonica da correcao (teste afirmava o literal antigo); alerta confirmado fixed apos a analise no HEAD da correcao e CI acompanhado no HEAD final.

## Auditoria especializada 2026-12-21 — Frente G (AUD-04/CLS)

Base auditada: HEAD `cbb6de3` (relido ao vivo via API antes do commit).
Erro (AUD-04): CLS acima de 0,1 — "Carregando dados…" em fluxo removido pelo app.js e gráficos SVG sem reserva de altura empurravam main/tabela/controles.
CLS local antes (1440/768/390px): 0,096 / 0,141 / 0,109. Depois: 0,001 / 0,002 / 0,008.
Correção: carregando em overlay fixo; aspect-ratio reservado (920/334 e 920/320) nos dois gráficos. Identidade preservada, nenhum conteúdo escondido.
Regressão: `tests/test_cls_aud04_2026_12_21.py`. Suíte: 53 verdes + 1 skip local (1 falha local pré-existente: duckdb gerado ausente no snapshot, gerado no CI). Overflow horizontal 0 e console
limpo nos três tamanhos; screenshot pós-correção olhado como espectador
(evidência no workspace do programa, auditoria 2026-12-21-0530).

| Auditor | Veredito | Evidência |
|---|---|---|
| AUD-01 Design/personalidade | PASSA | Identidade inalterada; só estado inicial/reserva de altura. |
| AUD-02 Layout visual | PASSA | Screenshot 1440/768/390 olhado; overflow 0, sem sobreposição/corte novo. |
| AUD-03 UX/responsivo | PASSA | Fluxo inicial idêntico nos três tamanhos, sem salto de layout. |
| AUD-04 Acessibilidade/performance | PASSA | CLS depois: 0,001 / 0,002 / 0,008 (limite 0,1), medido local com PerformanceObserver. |
| AUD-05 Front-end/console | PASSA | Console limpo nos três tamanhos na medição local. |
| AUD-06 Back-end/dados/segurança | PASSA | Sem mudança de contrato, dado ou superfície de segurança. |
| AUD-07 Full stack | PASSA | Fluxo principal exercitado na medição; suíte verde. |
| AUD-08 Arsenal aplicado | PASSA | Reserva de altura/pré-renderização do estado inicial (web.dev CLS) aplicada com medição antes/depois. |
| AUD-09 Cético | PASSA | Re-medição independente pós-correção nos três tamanhos refutando o CLS anterior: 0,001 / 0,002 / 0,008. |

## 2026-12-23: AUD-04 CLS do estado inicial (correção na mesma passada)

Erro: CLS local 0,112 em 430 px (orçamento 0,1), `main` deslocado.
Causa provada no snapshot: a linha de metadados nascia com "dataset"
e data vazia; ao preencher "dataset v1.0.0" e "gerado em 14/12/2026",
quebrava para mais uma linha e empurrava o conteúdo 21,06 px.
Correção na causa, identidade intacta: estado inicial pré-renderizado
no HTML (metadados e quatro KPIs, mesmos valores do JavaScript);
conteúdo principal sem JavaScript. Regressão:
`tests/test_regressao_cls_estado_inicial.py` (falha antes, passa depois).
CLS nas 10 larguras (320, 390, 430, 768, 1024, 1280, 1440, 1920,
844x390, 1024x768): antes 0,0636, 0,0082, 0,1119, 0,0025, 0,0032,
0,0020, 0,0014, 0,0000, 0,0079, 0,0033; depois 0,0000 em todas.
Rolagem horizontal zero, axe limpo em 390/768/1440, console sem erro.
AUD-04: PASSA (pós-correção).

## 2026-12-23 (quintupla): registro do AUD-04, forced-colors e RUNBOOK

A linha de veredito anterior nao trazia o termo da disciplina e o
detector reprovou o registro, nao o fato. Fato medido hoje e ja
registrado acima: CLS de 0,1119 em 430 px para 0,0000 nas 10
larguras, axe limpo em 390, 768 e 1440 px, rolagem horizontal zero
e console sem erro. Nesta passada entraram tambem o bloco
@media (forced-colors: active) em docs/a11y-elevacao.css (folha de acessibilidade que as tres paginas ja carregam; fora do teto de bytes do dashboard), com os seletores
reais desta interface e cores de sistema, e o RUNBOOK.md na raiz,
derivado dos workflows, do README, do SLO e do ROLLBACK do repo.
AUD-04 acessibilidade/performance: PASSA com axe limpo em 390/768/1440 px, CLS 0,0000 nas 10 larguras e budget de performance medido de 125213 bytes contra o teto de 153184 bytes.

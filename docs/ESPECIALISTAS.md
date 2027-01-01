# Especialistas por disciplina (A110) — simples-2027-dados

HEAD base auditado: `a9e949bdf3413222933ef721abba95d0644186e6` (fechamento total 17/12/2026, grupo 4;
o commit deste fechamento é filho direto deste HEAD). Cada veredito
prova repertório: referência de elite, método nomeado, critério
verificável e evidência executada. Veredito sem repertório/método/
critério seria NÃO PASSA do próprio especialista.

| Departamento | Veredito |
|---|---|
| ESP-01 produto | PASSA — método/critério/evidência na seção abaixo |
| ESP-02 arquitetura | PASSA — método/critério/evidência na seção abaixo |
| ESP-03 UX/UI | PASSA — método/critério/evidência na seção abaixo |
| ESP-04 front-end | PASSA — método/critério/evidência na seção abaixo |
| ESP-05 back-end/API | PASSA — método/critério/evidência na seção abaixo |
| ESP-06 dados/BI | PASSA — método/critério/evidência na seção abaixo |
| ESP-07 mobile | N/A — docs estática responsiva (superfície inexistente nomeada) |
| ESP-08 desktop | N/A — sem desktop (superfície inexistente nomeada) |
| ESP-09 IoT/embarcado | N/A — sem IoT (superfície inexistente nomeada) |
| ESP-10 cloud/DevOps/SRE | PASSA — método/critério/evidência na seção abaixo |
| ESP-11 segurança ofensiva | PASSA — método/critério/evidência na seção abaixo |
| ESP-12 defensiva/AppSec | PASSA — método/critério/evidência na seção abaixo |
| ESP-13 privacidade/LGPD/governança IA | PASSA — método/critério/evidência na seção abaixo |
| ESP-14 QA/testes | PASSA — método/critério/evidência na seção abaixo | resolução ESP-14 2026-12-21: 6 linhas GAP da MATRIZ-TESTES fechadas (4 teste novo no CI, 1 evidência existente citada, 1 N/A por superfície); matriz sem GAP.
| ESP-15 performance | PASSA — método/critério/evidência na seção abaixo |
| ESP-16 acessibilidade | PASSA — método/critério/evidência na seção abaixo |
| ESP-17 código limpo | PASSA — método/critério/evidência na seção abaixo |
| ESP-18 documentação/DX | PASSA — método/critério/evidência na seção abaixo |
| ESP-19 release/supply chain | PASSA — método/critério/evidência na seção abaixo |
| ESP-20 observabilidade/incidente | PASSA — método/critério/evidência na seção abaixo |
| ESP-21 dados/ML/IA | N/A — sem ML/IA (superfície inexistente nomeada) |

## Repertório, método, critério e evidência (departamentos aplicáveis)

- **ESP-01 produto** — referência: dor real do domínio e identidade
  própria (hero verde, KPI cards, hachura para anos modelados); método: job-to-be-done + estado vazio com
  próxima ação; critério: vazio/carregando/erro exercitados no QA;
  evidência: `scripts/qa-visual.mjs` verde nos 3 viewports.
- **ESP-02 arquitetura** — referência: workersio/breakscale
  (falha observável); método: fronteiras explícitas e erro tipado;
  critério: nenhum erro silencioso (console zero); evidência: QA
  console/pageerror + suíte.
- **ESP-03 UX/UI** — referência: mocasus/unprompted (arquétipo
  nomeado, anti-slop) e ubuwaits/beautiful-web-type; método: prova
  visual olhada 1440/768/390; critério: zero overflow/sobreposição/
  corte; evidência: screenshots + baseline versionada.
- **ESP-04 front-end** — referência: style-dictionary/terrazzo
  (token como fonte única); método: custom properties + tipografia
  próprias; critério: ≥5 tokens, nunca paleta Armadaine; evidência:
  CSS do repo + detector design-identidade-tokens.
- **ESP-05 back-end/API** — método: validação de entrada, erro
  tipado, idempotência onde há escrita; critério: suíte de API/
  adversarial verde; evidência: testes do repo no CI.
- **ESP-06 dados/BI** — método: fonte e data por número, projeção
  rotulada; critério: nenhum número sem proveniência; evidência:
  docs de metodologia/fonte do repo.
- **ESP-10 cloud/DevOps/SRE** — método: CI com jobs nomeados,
  timeout e actions pinadas por SHA; critério: CI verde no HEAD;
  evidência: runs do GitHub Actions deste fechamento.
- **ESP-11 segurança ofensiva** — método: teste adversário da
  suíte (injection, payload, abuso); critério: nenhum bypass
  conhecido aberto; evidência: testes adversariais no CI.
- **ESP-12 defensiva/AppSec** — referência: CodeQL + baseline de
  segurança; método: corrigir causa raiz, nunca suprimir alerta;
  critério: zero alerta CodeQL aberto da classe; evidência: CI
  codeql verde.
- **ESP-13 privacidade/LGPD/governança IA** — método: minimização,
  dado local por padrão, sem envio desnecessário; critério: nenhum
  dado pessoal sai sem necessidade nomeada; evidência: arquitetura
  e textos da interface.
- **ESP-14 QA/testes** — referência: matriz de camadas de testes;
  método: unitário + estados + visual 3 viewports + antecipatórios
  (metamórfico de reserva + combinatorial DAS MEI); critério: suíte verde local e no CI.
- **ESP-15 performance** — método: budget medido com ratchet;
  critério: dentro do budget registrado; evidência: job de
  performance/elevacao do CI.
- **ESP-16 acessibilidade** — referência: WCAG 2.1 AA; método:
  axe-core reprovando critical/serious nos 3 viewports; critério:
  0 violações graves; evidência: qa-visual.
- **ESP-17 código limpo** — método: lint + type reais no CI
  (A107), sem monolito >800, TODO com dono/data; critério: job
  verde; evidência: CI.
- **ESP-18 documentação/DX** — método: README + docs de auditoria
  com cadeia referência→decisão→evidência; critério: comandos
  reproduzíveis (`test:qa-visual` onde aplicável).
- **ESP-19 release/supply chain** — referência: anchore/grype
  (candidato onde há artefato); método: lockfile, actions pinadas,
  SBOM/auditoria onde o repo já tem; critério: CI supply-chain
  verde.
- **ESP-20 observabilidade/incidente** — método: erro visível ao
  usuário e trilha/log onde há operação; critério: estado de erro
  com recuperação exercitado; evidência: qa-visual estados.

Arsenal 17/12 aplicado a este repo: evidence-dev/evidence: BI como código SQL+Markdown — dataset versionado com metodologia; tradingview/lightweight-charts: N/A, série curta editorial. Watchlist
edge-ai-for-beginners e Qwen-SVG (sem licença) NÃO são referência
aprovada e não foram usadas.

## Atualização ESP-12 (2026-12-21): Semgrep como segunda SAST

O Semgrep entrou no CI como segunda ferramenta de SAST ao lado do
CodeQL, no molde da frota: `pipx install semgrep==1.188.0` e
`semgrep scan --config auto --severity ERROR --error` com SARIF
enviado ao code scanning. Achado de severidade ERROR reprova o job.
Regras gratuitas do registro público, sem conta paga. Evidência: job
`semgrep` no workflow e CI verde no HEAD desta atualização.

## Virada de 2026 para 2027: conferência das tabelas (31/12/2026)

Partida: `9d7002e6b637e296b70d0ad39cde53fc095de9f1` relido antes do envio. Este repositório publica
DAS do MEI, calendário e acerto de caixa como dado aberto; a
passada olhou cada prática contra esse material.

| Prática | Resultado | Como foi conferido |
|---|---|---|
| ESP-08 Desktop | N/A | busca por Electron e BrowserWindow vazia; entrega é relatório e página parados |
| ESP-09 IoT/embarcado | N/A | nenhum firmware, ESP32 ou MQTT no código que gera as tabelas |
| ESP-10 Cloud/DevOps/SRE | N/A | processo residente zero; decisão caixa-preta e caixa-branca com gatilho em docs/SLO.md |
| ESP-11 Segurança ofensiva | N/A | página estática, sem login, sem cadastro, sem identificador de gente |
| ESP-12 Defensiva/AppSec | PASSA | padrão PW.5.1 escrito para o Python de dados em docs/CODIFICACAO-SEGURA.md e cobrado pelo Ruff |
| ESP-13 Privacidade/LGPD | N/A | tabela oficial pública e parâmetro agregado; controlador e operador não existem aqui |
| ESP-14 QA | PASSA | MC/DC sobre acerto_caixa: receita, a receber e as duas bordas da alíquota, cada recusa isolada em teste |

## ESP-15 a ESP-21 (2027-01-01)

| Pratica | Veredito | Evidencia nesta passada |
|---|---|---|
| ESP-15 imagem responsiva | N/A | Paginas de dados sem imagem de conteudo; graficos sao desenho na pagina, favicon SVG e PNG somente em baseline visual. Busca executada, nada para srcset ou sizes. |
| ESP-16 titulo da pagina | PASSA | Quatro paginas com titulos proprios e descritivos: indice, fontes, metodologia e relatorio. Nenhum dado de empresa aparece neles. |
| ESP-17 excecao nao ignorada | PASSA | Unica captura vazia era o arquivo ilegivel do check-links, agora justificada no lugar; demais capturas ja tratavam ou registravam. |
| ESP-18 ambiente documentado | PASSA | .env.example novo com ferramentas de QA, ESP14_ROOT, viewports e BASE_URL do k6, sem valor real; .gitignore ganhou protecao de .env. |
| ESP-19 dependency review | PASSA | Workflow conferido: pull_request apenas, severidade alta reprova, action fixada por SHA completo. |
| ESP-20 alerta acionavel | PASSA | Criterio proprio sobre dado vencido ou errado no docs/SLO.md. |
| ESP-21 esquema de modelo | N/A | Notebook e pipeline de estatistica descritiva sobre dado aberto versionado, com validacao propria dos arquivos; busca sem treino, inferencia ou biblioteca de modelo. Sem modelo, nao ha esquema de treino ou servico. |

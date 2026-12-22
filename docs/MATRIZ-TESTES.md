# Matriz de camadas de testes — simples-2027-dados (baseline A65, regra 36)

Auditoria quíntupla 14/12/2026. Todas as camadas da matriz canônica
(`matriz-camadas-testes.md`) consideradas: evidência automatizada, ou N/A
justificado por superfície inexistente (nunca por improbabilidade), ou GAP
nomeado com dono e prazo. Camada com GAP não é conformidade declarada.

| Camada | Estado | Evidência / motivo do N/A / GAP |
|---|---|---|
| Unidade | evidência | suíte em tests/conftest.py (+5 arquivos) rodando no CI |
| Componente | evidência | testes de componente/módulo na suíte do CI |
| Integração | evidência | testes de integração/fluxo na suíte do CI |
| Contrato/API | N/A | sem API pública nem servidor MCP |
| Sistema | evidência | fluxo completo exercitado pela suíte + demo publicada |
| E2E/UI | evidência | navegador real + console silencioso no CI (.github/workflows/ci.yml) |
| Acessibilidade | evidência | axe-core 4.14.1 + jsdom 27.4.0 no job `axe-elevacao` do CI (`node scripts/axe-check.mjs`, 0 critical/serious) + a11y estática em tests/test_elevacao.py |
| Visual/regressão | evidência | regressão pixel a pixel no CI: job `axe-elevacao` (axe + escape XSS (elevação)) em `.github/workflows/ci.yml` roda `node scripts/qa-visual.mjs`, que compara o screenshot com as baselines PNG versionadas `tests/visual-baselines/desktop.png`, `tests/visual-baselines/tablet.png` e `tests/visual-baselines/mobile.png`, contando pixels com diferença de canal maior que 16 e reprovando acima do teto de 4,5%; conferido no remoto em 2026-12-22, check do job com conclusão success no HEAD anterior a esta correção |
| Performance | evidência | orçamento/benchmark medido |
| Carga | N/A | sem servidor sob carga de terceiros (estático/local) |
| Estresse | N/A | sem servidor sob carga de terceiros (estático/local) |
| Soak | N/A | sem servidor sob carga de terceiros (estático/local) |
| Spike | N/A | sem servidor sob carga de terceiros (estático/local) |
| Segurança SAST | evidência | CodeQL/Semgrep bloqueante no CI (A3/A19) |
| Segurança DAST | evidência | OWASP ZAP baseline no CI (A43) |
| Segurança IAST | N/A | sem runtime instrumentável em produção (sem servidor hospedado próprio) |
| SCA | evidência | SCA + Dependabot + SBOM no CI (A2/A25) |
| Secret scan | evidência | Gitleaks + TruffleHog bloqueantes (A1/A42/A51) |
| Fuzz | evidência | fuzz de parsers/entradas no CI (A46) |
| Pentest | N/A | sem login/dados/pagamento — ASVS L1; cético A54 por auditoria cobre a superfície |
| Mutação | evidência | mutmut 3.10.0 em src/simples_2027_dados/finance.py (workflow mutacao.yml semanal + manual, `mutmut run`) |
| Property-based | evidência | teste novo ESP-14 2026-12-21 em tests/test_esp14_qa.py rodando no CI: propriedades com semente fixa: invariantes de dados, links internos, ids únicos e roundtrip de formatação pt-BR |
| Snapshot | evidência | snapshot estrutural da página versionado e conferido na suíte (tests/snapshot_estrutura.json) |
| Compatibilidade | evidência | matriz de versões no CI |
| Dispositivo | evidência | teste novo ESP-14 2026-12-21 em tests/test_esp14_qa.py rodando no CI: viewport, breakpoints/fluid no CSS e alvo de toque da página principal |
| Responsivo | evidência | teste novo ESP-14 2026-12-21 em tests/test_esp14_qa.py rodando no CI: viewport, breakpoints/fluid no CSS e alvo de toque da página principal |
| Offline/PWA | N/A | produto não é PWA instalável (sem manifest/service worker) e não promete uso offline; falha de rede tratada na camada de caos/resiliência quando há fetch |
| Migração/dados | N/A | sem banco de dados persistente |
| Backup/restore | N/A | sem dados persistentes do usuário para restaurar |
| Caos/resiliência | evidência | timeout/retry/fail-closed testados (A10/A22) |
| Observabilidade | evidência | uptime/health/log sem PII (A11/A28) |
| Aceitação/UAT | evidência | critérios e demo no README; revisão do Manoel pós-publicação |
| Regressão | evidência | suíte completa a cada push/PR no CI |
| Smoke/sanidade | evidência | uptime/smoke pós-deploy (A28) |
| Exploratório | evidência | sessão exploratória da auditoria quíntupla 14/12/2026 (frentes 1–5, cético A54) |
| i18n | evidência | teste novo ESP-14 2026-12-21 em tests/test_esp14_qa.py rodando no CI: locale pt-BR (moeda/data/fuso America/Sao_Paulo), lang e charset da página |
| Usabilidade | evidência | interface demo testável (regra 20) |
| Conformidade LGPD | evidência | THREAT-MODEL + minimização (B7/catálogo linha 29) |
| Firmware/HIL | N/A | sem firmware/hardware |

GAPs abertos nesta data: nenhum (resolução ESP-14 2026-12-21; ver seção abaixo).


## Elevação onda 1 — 16/12/2026

- Coverage: coverage.py 7.18.0 no CI (`python -m coverage run -m pytest -q && python -m coverage report`),
  medido 55% em src/simples_2027_dados, threshold ratchet 55% (= medido, A82) em
  pyproject `[tool.coverage.report] fail_under` (meta ≥90 em subida).
- Frescor: `gerado_em` em data/processed/metricas.json com validade de 180 dias
  conferida em tests/test_elevacao.py — CI falha quando vence.
- innerHTML: ocorrências confirmadas com `esc()` em todo dado interpolado;
  prova executável de payload no job axe; guarda estática na suíte.
- Restante honesto naquela data: pentest, dispositivo,
  responsivo, i18n e demais GAPs da tabela seguem abertos com dono/prazo.

## Resolução ESP-14 QA — 2026-12-21 (ordem do Manoel: tudo integral)

Linhas GAP fechadas nesta passada: 6 (4 com teste novo executando no CI, 1 com evidência real já existente citada na linha, 1 N/A justificado por superfície inexistente). Nenhuma linha virou evidência sem teste executando ou artefato/job citado.

## Conferência ESP-14 visual, 2026-12-22

Conferência no remoto nesta data: o job `axe-elevacao` existe em `.github/workflows/ci.yml`, executa `node scripts/qa-visual.mjs` e compara screenshot com baseline PNG versionada (`tests/visual-baselines/desktop.png`, `tests/visual-baselines/tablet.png` e `tests/visual-baselines/mobile.png`), com teto de diff de 4,5% e reprovação acima do teto. O check "axe + escape XSS (elevação)" concluiu success no HEAD conferido antes desta correção da matriz. Menções antigas a lacuna visual em seções datadas anteriores são registro histórico superado por esta conferência; a linha Visual/regressão acima é o estado vigente.

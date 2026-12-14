# Política de Segurança

## Reportar vulnerabilidade

Use o canal privado do GitHub:
https://github.com/ManoelVictorD/simples-2027-dados/security/advisories/new
(Private Vulnerability Reporting habilitado). Não abra issue pública com
detalhes de exploração antes da correção.

## Escopo

- Demo estática no GitHub Pages (HTML/CSS/JS, sem backend, sem coleta).
- Pipeline de dados em Python (validação de CSV, cálculo, build).
- Workflows do GitHub Actions.

## Práticas

- Nenhum segredo no repositório; Gitleaks (histórico completo, config que
  estende o padrão — baseline A51) e TruffleHog com verificação de
  validade no CI; secret scanning + push protection habilitados.
- Dependências auditadas (pip-audit bloqueante), Dependabot alerts +
  security updates, dependency review em PRs, SBOM CycloneDX, Socket
  Firewall e OSSF Scorecard.
- SAST com CodeQL (security-extended); workflows auditados com zizmor;
  actions de terceiros fixadas por SHA com `actions.lock` (transitivas
  incluídas); permissões mínimas e `persist-credentials: false`.
- DAST semanal e a cada push com ZAP baseline (falha em HIGH).
- CSP via meta sem `frame-ancestors` (console silencioso, A39) e
  frame-buster em JS, já que o Pages não permite headers.
- `security.txt` publicado em `/.well-known/security.txt` (A50).
- Parser de CSV endurecido contra entrada hostil, com fuzzing em CI (A46).

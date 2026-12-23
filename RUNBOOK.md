# RUNBOOK de operação: Simples 2027 em dados

Site estático sem backend: o artefato publicado é o diretório `docs/`
no GitHub Pages (demo em https://manoelvictord.github.io/simples-2027-dados/).
Os dados vivem em `data/` e `docs/data.js`, gerados pelos scripts do
repositório. Este roteiro resume o que já está nos workflows, no
README, em `docs/SLO.md`, `docs/ROLLBACK.md` e `INCIDENT-RESPONSE.md`.

## Subida (deploy)

1. Push na branch `main` dispara o workflow **Deploy Pages**
   (`.github/workflows/pages.yml`); também pode ser disparado à mão
   por `workflow_dispatch`.
2. Antes de publicar, o workflow reconstrói o dataset
   (`python scripts/build_dataset.py`), roda a suíte
   (`python -m pytest -q`) e reconstrói os dados do dashboard e do
   relatório. Se teste ou reconstrução falhar, nada é publicado.
3. O artefato `docs/` sobe sem build adicional. Conferir depois da
   subida: página abre, console limpo, KPIs e tabelas preenchidos.

## Reprodução local

```bash
pip install -r requirements-dev.txt
python scripts/build_dataset.py
python scripts/analyze.py
python scripts/render_dashboard.py
python scripts/render_report.py
python -m pytest -q
node scripts/performance-budget.mjs
node scripts/design-lint.mjs
```

## Saúde e detecção

- Workflow **Monitoramento (uptime)** roda de hora em hora: exige
  HTTP 200 no Pages, referência a `app.js` e `styles.css` no HTML e
  CSP via meta sem `frame-ancestors`. Falha abre uma única issue de
  alerta ("Monitoramento: simples-2027-dados fora do ar"), sem
  duplicar enquanto ela estiver aberta.
- SLO (`docs/SLO.md`): orçamento de erro mensal de 1% das
  verificações de uptime; alerta só fecha com recuperação verificada,
  nunca por silêncio.
- CI a cada push na `main` (`.github/workflows/ci.yml`): performance
  budget, lint e tipos, reprodutibilidade do `metricas.json`
  commitado contra o recalculado, testes, Gitleaks e pip-audit,
  entre outros jobs. Workflows semanais: Scorecard, ZAP baseline,
  secret scan completo e mutação.

## Incidente

Seguir `INCIDENT-RESPONSE.md`, nesta ordem:

1. Conter: revogar token, sessão ou chave vazada antes de investigar;
   segredo exposto é tratado como comprometido.
2. Preservar evidência: logs do CI, alertas de Dependabot, secret e
   code scanning, horário e HEAD afetado, sem apagar nada.
3. Corrigir com commit próprio e teste de regressão; CI verde no novo
   HEAD antes de declarar resolvido.
4. Comunicar: havendo dado de terceiro, avaliar dever de comunicação
   LGPD/ANPD e registrar a decisão com data.
5. Aprender: a lição entra na baseline, no checklist e no CI na mesma
   passada. Tabletop trimestral registrado; próximo até 2027-03-14.

Nunca acessar a URL do canário A49 citada no README e no
THREAT-MODEL para testar: ela existe para avisar sondagem silenciosa.

## Rollback

Conforme `docs/ROLLBACK.md`:

1. Identificar a última release ou tag boa em GitHub Releases.
2. Restaurar o artefato dela (no Pages, redeploy do commit da tag),
   sem tocar dado do usuário.
3. Verificar: demonstração abrindo, console limpo e suíte verde no
   commit restaurado.
4. Registrar causa e correção no CHANGELOG antes de nova release.
   Exercitar este roteiro a cada release maior.

## Contatos e canais

- Vulnerabilidade: relato privado pela aba Security do repositório;
  canal e prazo de resposta no `SECURITY.md`.
- Dúvida de uso: issue com o template de bug ou melhoria
  (`SUPPORT.md`).

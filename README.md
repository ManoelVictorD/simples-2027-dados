# Simples 2027 em dados

**DAS do MEI 2026–2033 por atividade, calendário de prazos de
dezembro/2026 a março/2027 e simulação do acerto do regime de caixa —
reproduzível com um comando, com fonte e data por número e nenhum valor
estimado disfarçado de fato.**

Demo: https://manoelvictord.github.io/simples-2027-dados/

## Captura de tela

![Captura de tela da interface do projeto](tests/visual-baselines/desktop.png)

## A dor

Em 01/01/2027 o Simples Nacional muda por dentro: o DAS do MEI ganha
parcela fixa de CBS e IBS, o regime de caixa acaba, a NFS-e entra no
leiaute novo e dezembro concentra os prazos que decidem o ano
(20/12, 24/12, 31/12). Cada número está numa resolução diferente —
CGSN 190, 194 e 196/2026, LC 238/2026, NT-009 — e quem precisa decidir
(contador, analista, dono de ME/EPP) monta a conta a partir de matérias
soltas, sem saber o que já é oficial e o que ainda é projeção.

Este projeto junta os três conjuntos que importam na virada numa base
só, separando o **confirmado** do **modelado** e do **a verificar**.

## O que tem aqui (foto de 14/12/2026)

- **DAS do MEI 2026–2033** por atividade (comércio/indústria, serviços,
  comércio e serviços, caminhoneiro): 32 linhas, com a parcela do INSS
  como fórmula (5% ou 12% do salário mínimo) e as parcelas fixas de
  ICMS, ISS, CBS e IBS. Confirmado até 2028; 2029–2033 é cenário
  modelado de transição, sinalizado linha a linha.
- **Calendário dez/2026–mar/2027**: 16 prazos, vigências e vencimentos,
  do cancelamento das opções em 20/12/2026 às informações anuais de
  2026 em 31/03/2027, cada um com fonte.
- **Simulação do acerto do regime de caixa** (art. 144-C da Resolução
  CGSN 140/2018, incluído pela CGSN 196/2026): 36 cenários de reserva
  por valor a receber em 31/12 e alíquota efetiva.
- **5 itens fora da vitrine** em `data/raw/a_verificar.csv`: salário
  mínimo de 2027 sem valor oficial, parcelas do MEI de 2029–2033,
  partilha dos Anexos I a V, DASN-SIMEI fora da janela e alíquota de
  referência da CBS (que não altera o DAS).

### Achados

| Fato | Número |
|---|---|
| DAS-MEI comércio e serviços em 2026 | R$ 87,05/mês |
| Parcela fixa nova de CBS/IBS em 2027–2028 | +R$ 1,00/mês (CBS R$ 0,994 + IBS R$ 0,006) |
| DAS-MEI 2027 com salário mínimo de 2026 (base) | R$ 88,05/mês |
| Exemplo publicado do acerto (50 mil + 120 mil a 10,56%) | DAS de R$ 5.280 → R$ 17.952 (3,4x) |
| Reserva desse exemplo até 20/01/2027 | R$ 12.672 |
| Maior reserva da grade (200 mil a receber a 16%) | R$ 32.000 |
| Teto do MEI | R$ 81 mil (2026) → R$ 110 mil (2027) → R$ 140 mil (2028) |

- **O DAS do MEI sobe por dois motivos somados**: o reajuste do salário
  mínimo, que move a parcela maior (o INSS), e o R$ 1,00 fixo de
  CBS/IBS. Com o salário mínimo de 2026 como base, o acréscimo fixo é
  exatamente R$ 1,00 — o resto depende do valor oficial de 2027, que
  ainda não havia saído na coleta.
- **O acerto de caixa é problema de liquidez, não de imposto novo.**
  Quem vendeu a prazo paga em 20/01/2027 o que pagaria ao longo de
  2027 conforme recebesse; o recebimento posterior não entra de novo
  na receita. A decisão de dezembro é reservar a diferença.
- **A reserva cresce linear com o a receber e com a alíquota**: a cada
  R$ 10 mil a receber em 31/12, são R$ 400 a R$ 1.600 a mais no DAS de
  dezembro, conforme a alíquota efetiva da grade.
- **Dezembro decide, janeiro cobra**: 20/12 encerra o cancelamento das
  opções para 2027, 24/12 entra o Release 4 da NT-009 (campos do
  Simples na NFS-e) e 31/12 fecha a base do acerto.

## Como reproduzir

```bash
pip install -r requirements-dev.txt
python scripts/build_dataset.py   # valida, simula, gera metricas.json + DuckDB
python scripts/analyze.py         # cross-check DuckDB x Polars
python scripts/render_dashboard.py
python scripts/render_report.py
python -m pytest -q               # 38 testes
```

Notebook executável: `notebooks/simples-2027.ipynb`
(gerado por `scripts/make_notebook.py`).
Relatório estático sem JavaScript: `report/index.html`.

## Método

1. **Coleta com fonte e data por linha** (`data/raw/fontes.csv`):
   resoluções do CGSN, LC 238/2026, NT-009 e análises que reproduzem o
   ato com número e data. Cada linha confirmada carrega `fonte_id`.
2. **Validação estrita** (`src/simples_2027_dados/validate.py`):
   schema, cobertura ano×atividade completa, calendário dentro da
   janela e em ordem, fonte existente e a trava central — linha de
   2029 em diante **não pode** ser marcada como confirmada sem valor
   oficial; fuzzing do parser de CSV (entrada hostil, injeção de
   fórmula, colunas excedentes).
3. **Cálculo** (`src/simples_2027_dados/finance.py`): DAS como fórmula
   do salário mínimo + fixos; acerto com e sem a base de 31/12, com
   múltiplo e reserva mensal.
4. **Cross-engine**: agregações refeitas em DuckDB e Polars;
   divergência quebra o build. O CI reconstrói do zero e compara com o
   `metricas.json` commitado.

## Limites (leia antes de usar)

- **Foto de 14/12/2026.** O salário mínimo de 2027 não estava
  oficializado (projeções entre R$ 1.740 e R$ 1.743): nenhum total de
  2027 em diante é fato — a demo tem campo ajustável e o dataset guarda
  a fórmula.
- **Parcelas do MEI de 2029–2033 são cenário modelado**: ICMS/ISS na
  fração constitucional do ano (9/10, 8/10, 7/10, 6/10, zero), com a
  diferença migrando ao IBS e o total fixo constante. É hipótese
  declarada para enxergar a transição, não previsão do valor oficial.
- **Simulação do acerto usa alíquota efetiva informada**: a apuração
  real depende da RBT12, do anexo, do fator r e da mudança de faixa que
  o próprio acerto pode provocar.
- **Caminhoneiro no teto** (ICMS+ISS somados); o valor real depende da
  atividade de transporte.
- **Partilha dos Anexos I a V não transcrita** nesta versão; o
  calendário cobre dez/2026–mar/2027 (a DASN-SIMEI de 31/05/2027 está
  registrada em `a_verificar.csv`).
- Não é orientação fiscal. Confirme prazos e valores no Portal do
  Simples Nacional e com a sua contabilidade antes de decidir.

## Fontes (acesso em 14/12/2026)

| Norma | O que sustenta aqui |
|---|---|
| Resolução CGSN nº 196/2026 (DOU 24/11/2026) | Art. 144-C, fim do regime de caixa, novas tabelas |
| Resolução CGSN nº 190/2026 (04/08/2026) | Valores fixos de CBS/IBS do MEI, tabelas 2027–2033 |
| Resolução CGSN nº 194/2026 (DOU 28/09/2026) | Prazos de opção e cancelamento, janela de março/2027 |
| LC nº 238/2026 (21/10/2026) | Teto do MEI: R$ 110 mil em 2027, R$ 140 mil em 2028 |
| NT-009 da NFS-e nacional | Produção em 07/12/2026, Release 4 em 24/12/2026 |
| Decreto nº 12.797/2025 | Salário mínimo de 2026 (R$ 1.621,00) |

URLs completas e datas em `data/raw/fontes.csv`.

## Estrutura

```
data/raw/          CSVs coletados (parcelas, calendário, cenários, fontes, a_verificar)
data/processed/    metricas.json, simulacao.csv, simples2027.duckdb (gerado)
src/               validação, cálculo, build, relatório
scripts/           build, análise, renders, notebook (1 comando cada)
docs/              demo GitHub Pages (papel pautado + verde contábil + laranja)
report/            relatório estático sem JS
tests/             38 testes (parsing, finanças, agregações, fuzz, demo)
```

## Segurança

Ver `SECURITY.md` e `THREAT-MODEL.md`. CI com testes, Gitleaks
(configuração que estende o padrão), pip-audit, CodeQL, dependency
review, SBOM, zizmor, TruffleHog com verificação, ZAP baseline,
Scorecard e monitoramento de uptime — actions fixadas por SHA com
`actions.lock`.

## Licença

MIT — ver `LICENSE`. Dados de normas públicas, de domínio público.


Matriz de camadas de testes (baseline A65): [docs/MATRIZ-TESTES.md](docs/MATRIZ-TESTES.md).


Canário de detecção (baseline A49): https://canarytokens.com/stuff/tags/feedback/6p33upmut253ov6g673dyougk/payments.js — URL única deste repositório; se acessada, dispara alerta ao mantenedor. Nunca acessar para testar.

## Como usar

```bash
python3 -m pip install -r requirements.txt  # quando houver
```

Testes: rode a suíte do repositório antes de qualquer mudança (comando no `package.json`/CI). Contribuição: veja `CONTRIBUTING.md`.

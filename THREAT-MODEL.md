# Threat Model — simples-2027-dados

## Ativos

- Integridade dos dados publicados (DAS, prazos e simulação): um número
  errado pode fazer alguém perder prazo, reservar errado ou decidir
  regime com base falsa.
- Credibilidade do autor (portfólio público).
- Conta GitHub e pipeline de CI (supply chain).

## Superfícies

1. **Demo estática** (Pages): HTML/CSS/JS gerados; dados embutidos em
   `docs/data.js`. Sem backend, sem formulário, sem coleta. Entradas do
   simulador são numéricas e locais.
2. **CSVs de entrada**: tratados como não confiáveis no build (validação
   estrita + fuzzing), mesmo sendo commitados pelo autor.
3. **Dependências Python** (duckdb, polars, pyarrow) e **actions**.
4. **Links de fonte**: URLs registradas em `fontes.csv`.

## Ameaças e mitigações (OWASP Top 10:2025 / API Top 10)

| Categoria | Avaliação | Mitigação |
|---|---|---|
| A01 Broken Access Control | N/A — sem backend/contas | Demo somente leitura |
| A02 Cryptographic Failures | Baixo | HTTPS do Pages; nenhum dado sensível |
| A03 Injection | CSV hostil / fórmula de planilha / XSS via dado | Validação estrita, rejeição de fórmula, escape de HTML na demo e no relatório, fuzzing (A46) |
| A04 Insecure Design | Valor estimado virar "fato" | Regra estrutural: sem confirmação oficial, fora da vitrine (`a_verificar.csv`) ou sinalizado como modelado; trava de validação impede 2029+ como confirmado |
| A05 Security Misconfiguration | Headers do Pages | CSP via meta (sem frame-ancestors, A39), frame-buster, security.txt (A50) |
| A06 Vulnerable Components | Dependências/actions | pip-audit, Dependabot, Socket, SBOM, SHA pins + actions.lock, Scorecard |
| A07 Auth Failures | N/A | Sem autenticação |
| A08 Software/Data Integrity | Build adulterado | CI reconstrói e compara `metricas.json`; hashes SHA-256 dos CSVs brutos nas métricas |
| A49 canary | Tentativa em 14/12/2026 bloqueada no ambiente (sessão encerrada sem resposta, 2 tentativas) — ressalva no log do lote; | URL plantada no README e aqui assim que criada; nunca acessada por nós |
| A10 SSRF | N/A | Nenhuma requisição a partir de entrada do usuário |

## Riscos residuais aceitos e registrados

- **Fontes secundárias para normas recentes** (análises que reproduzem
  resoluções do CGSN com número e data): registrado em `fontes.csv` com
  tipo e data; o que não tem confirmação fica em `a_verificar.csv`.
  Não é exceção de segurança — é limite de dado, declarado na demo, no
  relatório e no README.
- **Headers de segurança no Pages**: a plataforma não permite headers
  customizados; compensação é CSP via meta + frame-buster. Findings de
  header do ZAP aparecem como MEDIUM/LOW e não falham o gate (HIGH falha).

## Auditoria adversarial (A54)

Método security-audit aplicado na construção: reconhecimento da
superfície, caça por categoria (auth N/A, dados, API N/A, injeção de
CSV/fórmula, XSS na demo) e validação cética de cada achado antes do
registro. O fuzzing cobre bytes aleatórios, NUL, UTF-8 inválido,
colunas excedentes, fórmulas e campo gigante.

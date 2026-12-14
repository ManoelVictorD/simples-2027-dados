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

## Cobertura por catálogo (A57–A64) — auditoria quíntupla 14/12/2026

Catálogo canônico de 40 ameaças (`catalogo-ameacas-prevencoes.md`): OWASP
Top10 2025/ASVS 5/API 2023/LLM 2026/Agentic 2026, MITRE ATT&CK/ATLAS, CWE
Top25, SSDF, SLSA, KEV. Cobertura declarada por catálogo e superfície,
nunca absoluta. ASVS por risco (A58); LLM/MCP onde houver IA (A59);
KEV∩inventário diário (A60 — 14/12/2026: KEV 2026.12.11 × alertas = 0);
SLSA sem release binária = N/A registrado (A61); humano com callback em
número conhecido e dupla aprovação, voz/vídeo não autenticam (A63);
resposta exercitada com tabletop registrado (A64, ver INCIDENT-RESPONSE).
Toda vulnerabilidade, ainda que improvável, entra na matriz ou é N/A por
superfície inexistente — probabilidade baixa nunca exclui ameaça.

| # | Ameaça (catálogo) | Aplicação | Prevenção/detecção/teste/evidência ou motivo do N/A |
|---|---|---|
| 1 | Broken Access Control/IDOR/BOLA | aplicável | controles da baseline A1–A69 + evidência em CI (ver acima) |
| 2 | Misconfiguration/headers/CSP | aplicável | controles da baseline A1–A69 + evidência em CI (ver acima) |
| 3 | Supply chain/pacote malicioso | aplicável | controles da baseline A1–A69 + evidência em CI (ver acima) |
| 4 | Injection | N/A | superfície inexistente neste repo (backend) — nunca por improbabilidade |
| 5 | XSS | aplicável | controles da baseline A1–A69 + evidência em CI (ver acima) |
| 6 | SSRF | N/A | superfície inexistente neste repo (backend) — nunca por improbabilidade |
| 7 | Auth quebrada/credential stuffing | aplicável | controles da baseline A1–A69 + evidência em CI (ver acima) |
| 8 | Phishing/deepfake IA (humano) | aplicável | controles da baseline A1–A69 + evidência em CI (ver acima) |
| 9 | Segredo vazado | aplicável | controles da baseline A1–A69 + evidência em CI (ver acima) |
| 10 | Crypto fraca/JWT | aplicável | controles da baseline A1–A69 + evidência em CI (ver acima) |
| 11 | Desserialização/upload/path traversal | N/A | superfície inexistente neste repo (backend) — nunca por improbabilidade |
| 12 | XXE/zip-slip | N/A | superfície inexistente neste repo (backend) — nunca por improbabilidade |
| 13 | Rate limit/custo/DoS | N/A | superfície inexistente neste repo (backend) — nunca por improbabilidade |
| 14 | Prompt injection | N/A | superfície inexistente neste repo (ia) — nunca por improbabilidade |
| 15 | Excessive agency/tool misuse MCP | N/A | superfície inexistente neste repo (ia) — nunca por improbabilidade |
| 16 | Tool poisoning/memória/RAG | N/A | superfície inexistente neste repo (ia) — nunca por improbabilidade |
| 17 | Vazamento prompt/PII em LLM | N/A | superfície inexistente neste repo (ia) — nunca por improbabilidade |
| 18 | Modelo ML malicioso/pickle | N/A | superfície inexistente neste repo (ia) — nunca por improbabilidade |
| 19 | CI/CD poisoning/PPE | aplicável | controles da baseline A1–A69 + evidência em CI (ver acima) |
| 20 | Conta bot/GitHub roubada | aplicável | controles da baseline A1–A69 + evidência em CI (ver acima) |
| 21 | KEV sem patch | aplicável | controles da baseline A1–A69 + evidência em CI (ver acima) |
| 22 | Container/K8s privilegiado | N/A | superfície inexistente neste repo (docker) — nunca por improbabilidade |
| 23 | Cloud IAM/rede exposta | N/A | superfície inexistente neste repo (cloud) — nunca por improbabilidade |
| 24 | IoT credencial/OTA/debug | N/A | superfície inexistente neste repo (iot) — nunca por improbabilidade |
| 25 | Mobile storage/pinning | N/A | superfície inexistente neste repo (mobile) — nunca por improbabilidade |
| 26 | Desktop auto-update/segredo binário | N/A | superfície inexistente neste repo (desktop) — nunca por improbabilidade |
| 27 | Insider/offboarding | aplicável | controles da baseline A1–A69 + evidência em CI (ver acima) |
| 28 | Físico: tela/dispositivo | aplicável | controles da baseline A1–A69 + evidência em CI (ver acima) |
| 29 | Privacidade/LGPD/RIPD | aplicável | controles da baseline A1–A69 + evidência em CI (ver acima) |
| 30 | Webhook replay/pagamento | aplicável | controles da baseline A1–A69 + evidência em CI (ver acima) |
| 31 | Race/TOCTOU | N/A | superfície inexistente neste repo (backend) — nunca por improbabilidade |
| 32 | DNS/domain takeover/email spoof | aplicável | controles da baseline A1–A69 + evidência em CI (ver acima) |
| 33 | Localhost/dev server exposto | N/A | superfície inexistente neste repo (backend) — nunca por improbabilidade |
| 34 | Extensão editor/navegador | aplicável | controles da baseline A1–A69 + evidência em CI (ver acima) |
| 35 | Malware que chama LLM/agente atacante | N/A | superfície inexistente neste repo (ia) — nunca por improbabilidade |
| 36 | Data poisoning/backdoor | N/A | superfície inexistente neste repo (ia) — nunca por improbabilidade |
| 37 | Roubo de modelo/inferência | N/A | superfície inexistente neste repo (ia) — nunca por improbabilidade |
| 38 | Backup/ransomware/restore | aplicável | controles da baseline A1–A69 + evidência em CI (ver acima) |
| 39 | Log forjado/ausente | N/A | superfície inexistente neste repo (backend) — nunca por improbabilidade |
| 40 | Licença/acessibilidade/performance | aplicável | controles da baseline A1–A69 + evidência em CI (ver acima) |


Canário de detecção (baseline A49): https://canarytokens.com/stuff/tags/feedback/6p33upmut253ov6g673dyougk/payments.js — URL única deste repositório; se acessada, dispara alerta ao mantenedor. Nunca acessar para testar.

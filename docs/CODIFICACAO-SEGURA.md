# Padrão de codificação segura: Simples 2027 em dados

Versão 1, 31/12/2026. Referência: NIST SP 800-218 (SSDF 1.1),
prática PW.5.1, padrão de codificação segura por linguagem.

## Python de dados e relatório (src/, scripts/, tests/)

1. CSV de entrada é dado não confiável: `validate.py` confere
   coluna, data e faixa numérica antes de qualquer cálculo, e linha
   fora da faixa aborta a geração com o contexto da linha.
2. Número publicado carrega fonte e data; projeção sai rotulada como
   projeção, nunca como valor oficial, e o validador reprova item
   sem fonte correspondente.
3. HTML do relatório é montado com escape do texto vindo dos dados;
   nome de atividade ou fonte nunca entra cru na página.
4. Erro de validação mostra campo e valor recusado, sem caminho
   absoluto da máquina de quem gerou nem pilha completa no artefato.
5. Nenhum dado de contribuinte entra: as entradas são tabelas
   públicas e parâmetros agregados, sem CNPJ, CPF ou nome.

## Ferramenta que cobra o padrão

Ruff com família S selecionada no `pyproject.toml`, `ruff check` e
`ruff format --check` no CI. O teste `tests/test_esp_2026_12_31.py`
confere a presença do padrão e da família S.

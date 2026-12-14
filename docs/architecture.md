# Arquitetura

```
data/raw/*.csv ──► validate.py (schema, fontes, fuzz-friendly)
                ──► finance.py (DAS-MEI, acerto art. 144-C)
                ──► build.py (DuckDB + Polars cross-check)
                ──► data/processed/metricas.json + simulacao.csv + simples2027.duckdb
                ──► docs/data.js (render_dashboard.py) ──► GitHub Pages
                ──► report/index.html (render_report.py, sem JS)
```

- Sem backend, sem coleta de dados do visitante, sem requisição externa
  na demo (CSP `default-src 'none'`).
- A demo é HTML/CSS/JS puro; os dados são gerados, nunca digitados.
- O CI reconstrói o dataset e exige igualdade com o `metricas.json`
  commitado (reprodutibilidade verificada a cada push).

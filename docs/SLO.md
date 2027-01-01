# SLO e recuperação — Simples 2027 em dados

- **Objetivo:** demonstração/serviço disponível e íntegro; orçamento
  de erro mensal de 1% das verificações de uptime (quando há uptime).
- **Detecção:** workflow de uptime/console do CI; falha abre alerta e
  só fecha com recuperação verificada, nunca por silêncio.
- **Recuperação:** rollback pela release anterior (docs/ROLLBACK.md);
  dado local do usuário não é tocado pela recuperação.
- **Revisão:** SLO e orçamento revistos a cada rotação de especialistas.

## Caixa-preta e caixa-branca: decisão de 31/12/2026 (ESP-10)

Não há serviço residente: 0 processos próprios, o produto é
conjunto de dados e relatório estático gerado por comando. Sem
comportamento de servidor para sondar de fora nem métrica interna
de processo, o monitoramento caixa-preta combinado ao caixa-branca
não tem superfície. Gatilho nomeado: se os dados passarem a ser
servidos por API própria a quem consulta, entram sonda externa de
sintoma, métrica interna de causa e regra de chamado antes da
estreia dessa API.

## Quando chamar uma pessoa (ESP-20, 2027-01-01)

Chamar somente se o dado publicado estiver errado ou vencido a ponto de induzir decisao de DAS, com correcao executavel agora (regerar o conjunto, retirar a pagina ou publicar a fonte certa) e efeito visivel para quem consulta. Falha de coleta sem publicacao, diferenca de captura e aviso de frescor dentro do prazo ficam registrados para a proxima passada.

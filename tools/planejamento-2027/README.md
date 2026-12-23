# Planejamento 2027 — scripts da atualização diária

Usados pela tarefa agendada que atualiza `planejamento-2027.html` (abas Planejamento 2027 Sanbox, Painel 1º trimestre e Plano 2027 por fornecedor e canal).

- `sanbox_q1.py <in> <out>`: monta o realizado do trimestre (vendas, compras, custos fixos como na DRE Sanbox, margem do GE, limites, caixa do Fluxo de Caixa e pagamento a fornecedores já lançado).
- `make_q1_json.py <out> <ações tri> data/q1-real.json <ações parceiros> data/plano-2027-parceiros.json`: grava os dados que a página lê.
- `make_planilha_json.py <planilha.xlsx> data/plano-2027-planilha.json`: copia a planilha do plano para a aba Planejamento 2027 Sanbox.

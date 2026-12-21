---
name: reposicao
description: Relatório de reposição do Comércio a partir do CSV do PDV — curva ABC, produtos abaixo do mínimo, quanto pedir (respeitando a validade) e o rascunho do pedido por fornecedor. Use quando o dono pedir "o que está acabando", "reposição da semana" ou "o que pedir ao fornecedor".
---

# Reposição da semana

Entrada: `dados/vendas.csv` (data, sku, quantidade, valor_total) e `dados/estoque.csv` (sku, produto, fornecedor, estoque_atual, estoque_minimo, custo_unitario, lote_compra, validade_dias), exportados do PDV.

## Passos

1. Confira que os dois arquivos existem e que o `vendas.csv` tem os últimos 28 dias. Se faltar, pare e diga o que falta exportar.
2. Rode a linha (ela faz as contas; você não refaz à mão):
   `python3 reposicao.py --data <hoje>`
3. Rode o revisor, que reconta tudo por outro caminho:
   `python3 revisor.py saida/<hoje>-reposicao.csv`
   - `OK` → siga.
   - `DIVERGE` → não entregue. Mostre a lista, corrija a causa, anote em `FALHAS.md` e rode de novo.
4. Entregue ao dono, em até 8 linhas: quantos produtos estão abaixo do mínimo, os de classe A, o custo total estimado e o caminho do rascunho `saida/<hoje>-reposicao.md`.
5. Termine com: "É um rascunho. Confira preço e prazo com o fornecedor e envie você mesmo."

## Nunca
- Enviar o pedido, mudar preço, escrever para cliente.
- Ajustar número do relatório à mão: se parece errado, o erro está nos dados ou no código.

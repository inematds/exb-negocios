"""Revisor do Comércio: reconta a reposição direto dos CSV, sem importar reposicao.py.

Quem escreveu não revisa: este arquivo refaz as contas por outro caminho e compara com a planilha da saída.
Uso: python3 revisor.py saida/AAAA-MM-DD-reposicao.csv [--vendas ...] [--estoque ...]
Sai com código 0 se tudo bate, 1 se achou divergência.
"""
import argparse
import csv
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("planilha")
    ap.add_argument("--vendas", default=str(AQUI / "dados" / "vendas.csv"))
    ap.add_argument("--estoque", default=str(AQUI / "dados" / "estoque.csv"))
    a = ap.parse_args(argv)

    estoque = {}
    for r in csv.DictReader(open(a.estoque, encoding="utf-8")):
        estoque[r["sku"]] = r
    abaixo = {s for s, r in estoque.items() if int(r["estoque_atual"]) < int(r["estoque_minimo"])}

    vendas = list(csv.DictReader(open(a.vendas, encoding="utf-8")))
    vendidos = {r["sku"] for r in vendas}
    # venda média dos últimos 28 dias, recontada aqui (o revisor não usa o código de quem escreveu)
    import datetime as dt
    fim = max(dt.date.fromisoformat(r["data"]) for r in vendas)
    ini = fim - dt.timedelta(days=27)
    q28 = {}
    for r in vendas:
        if dt.date.fromisoformat(r["data"]) >= ini:
            q28[r["sku"]] = q28.get(r["sku"], 0) + int(r["quantidade"])

    problemas = []
    saida = list(csv.DictReader(open(a.planilha, encoding="utf-8")))
    na_saida = {r["sku"] for r in saida}

    for r in saida:
        s = r["sku"]
        if s not in estoque:
            problemas.append(f"{s}: SKU não existe no estoque")
            continue
        e = estoque[s]
        if r["produto"] != e["produto"]:
            problemas.append(f"{s}: produto '{r['produto']}' ≠ estoque '{e['produto']}'")
        if r["fornecedor"] != e["fornecedor"]:
            problemas.append(f"{s}: fornecedor diferente do cadastro")
        if int(r["estoque_atual"]) != int(e["estoque_atual"]):
            problemas.append(f"{s}: estoque {r['estoque_atual']} ≠ {e['estoque_atual']}")
        pedir = int(r["pedir"])
        lote = int(e["lote_compra"])
        if pedir <= 0 or pedir % lote:
            problemas.append(f"{s}: pedir {pedir} não é múltiplo do lote {lote}")
        if int(e["estoque_atual"]) + pedir < int(e["estoque_minimo"]):
            problemas.append(f"{s}: mesmo com o pedido fica abaixo do mínimo")
        validade = int(e.get("validade_dias") or 365)
        if validade < 30:
            vende_na_validade = q28.get(s, 0) / 28 * validade
            if int(e["estoque_atual"]) + pedir > max(int(e["estoque_minimo"]), vende_na_validade) + lote:
                problemas.append(f"{s}: perecível ({validade} dias); o pedido passa do que se vende antes de vencer")
        custo = round(pedir * float(e["custo_unitario"]), 2)
        if abs(custo - float(r["custo_pedido"])) > 0.01:
            problemas.append(f"{s}: custo {r['custo_pedido']} ≠ {custo:.2f}")
        if s not in vendidos:
            problemas.append(f"{s}: sem venda no período (conferir antes de comprar)")

    for s in sorted(abaixo - na_saida):
        problemas.append(f"{s}: está abaixo do mínimo e ficou fora da reposição")
    for s in sorted(na_saida - abaixo):
        problemas.append(f"{s}: está na reposição sem estar abaixo do mínimo")

    if problemas:
        print(f"DIVERGE: {len(problemas)} problema(s)")
        for p in problemas:
            print(f"- {p}")
        return 1
    print(f"OK: {len(saida)} linhas conferidas contra {Path(a.estoque).name} e {Path(a.vendas).name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

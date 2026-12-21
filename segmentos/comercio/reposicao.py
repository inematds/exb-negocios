"""Linha de produção do Comércio: CSV do PDV → curva ABC → abaixo do mínimo → reposição → rascunho por fornecedor.

Só lê arquivos e só escreve em saida/. Não envia nada, não muda preço, não compra.
Uso: python3 reposicao.py [--vendas dados/vendas.csv] [--estoque dados/estoque.csv]
                          [--cobertura 14] [--saida saida] [--data AAAA-MM-DD]
"""
import argparse
import csv
import datetime as dt
import math
from collections import defaultdict
from pathlib import Path

AQUI = Path(__file__).resolve().parent


def ler_estoque(caminho):
    with open(caminho, encoding="utf-8") as f:
        itens = {}
        for r in csv.DictReader(f):
            itens[r["sku"]] = {
                "sku": r["sku"],
                "produto": r["produto"],
                "fornecedor": r["fornecedor"],
                "estoque_atual": int(r["estoque_atual"]),
                "estoque_minimo": int(r["estoque_minimo"]),
                "custo_unitario": float(r["custo_unitario"]),
                "lote_compra": int(r["lote_compra"]),
                "validade_dias": int(r.get("validade_dias") or 365),
            }
    return itens


def ler_vendas(caminho):
    with open(caminho, encoding="utf-8") as f:
        return [
            {"data": dt.date.fromisoformat(r["data"]), "sku": r["sku"],
             "quantidade": int(r["quantidade"]), "valor_total": float(r["valor_total"])}
            for r in csv.DictReader(f)
        ]


def curva_abc(vendas):
    """Faturamento por sku no período; A até 80% acumulado, B até 95%, C o resto."""
    fat = defaultdict(float)
    for v in vendas:
        fat[v["sku"]] += v["valor_total"]
    total = sum(fat.values()) or 1.0
    classe, acum = {}, 0.0
    for sku, valor in sorted(fat.items(), key=lambda x: (-x[1], x[0])):
        antes = acum / total
        acum += valor
        classe[sku] = "A" if antes < 0.80 else ("B" if antes < 0.95 else "C")
    return classe, dict(fat), total


def media_diaria(vendas, dias=28):
    """Venda média por dia nos últimos `dias` dias do arquivo."""
    if not vendas:
        return {}
    fim = max(v["data"] for v in vendas)
    ini = fim - dt.timedelta(days=dias - 1)
    soma = defaultdict(int)
    for v in vendas:
        if ini <= v["data"] <= fim:
            soma[v["sku"]] += v["quantidade"]
    return {sku: q / dias for sku, q in soma.items()}


def sugerir(item, media, cobertura):
    """Quanto pedir: chegar ao maior entre o mínimo e `cobertura` dias de venda, em lotes inteiros.

    Perecível: a cobertura nunca passa da validade do produto (pão não se compra para 14 dias)."""
    dias = min(cobertura, item["validade_dias"])
    alvo = max(item["estoque_minimo"], math.ceil(media * dias))
    falta = alvo - item["estoque_atual"]
    if falta <= 0:
        return 0
    lote = item["lote_compra"]
    return math.ceil(falta / lote) * lote


def calcular(estoque, vendas, cobertura=14):
    classe, fat, total = curva_abc(vendas)
    media = media_diaria(vendas)
    linhas = []
    for sku in sorted(estoque):
        it = estoque[sku]
        m = media.get(sku, 0.0)
        abaixo = it["estoque_atual"] < it["estoque_minimo"]
        q = sugerir(it, m, cobertura) if abaixo else 0
        linhas.append({
            **it,
            "classe": classe.get(sku, "C"),
            "media_dia": round(m, 2),
            "cobertura_dias": round(it["estoque_atual"] / m, 1) if m else None,
            "abaixo_minimo": abaixo,
            "pedir": q,
            "custo_pedido": round(q * it["custo_unitario"], 2),
        })
    return linhas, total


def brl(v):
    """R$ no formato brasileiro: 4.231,00."""
    return "R$ " + f"{v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def num(v):
    return f"{v:.1f}".replace(".", ",")


def escrever(linhas, total, pasta, data):
    pasta = Path(pasta)
    pasta.mkdir(parents=True, exist_ok=True)
    base = pasta / f"{data}-reposicao"
    pedir = [l for l in linhas if l["pedir"] > 0]
    with open(f"{base}.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["sku", "produto", "fornecedor", "classe", "estoque_atual", "estoque_minimo",
                    "media_dia", "pedir", "custo_pedido"])
        for l in pedir:
            w.writerow([l["sku"], l["produto"], l["fornecedor"], l["classe"], l["estoque_atual"],
                        l["estoque_minimo"], l["media_dia"], l["pedir"], f"{l['custo_pedido']:.2f}"])
    por_forn = defaultdict(list)
    for l in pedir:
        por_forn[l["fornecedor"]].append(l)
    total_pedido = sum(l["custo_pedido"] for l in pedir)
    md = [
        f"# Reposição — {data}",
        "",
        "> **RASCUNHO.** Quem decide e envia o pedido é você. Este arquivo não foi enviado a ninguém.",
        "",
        f"- Faturamento no período do arquivo: {brl(total)}",
        f"- Produtos abaixo do mínimo: {len(pedir)}",
        f"- Custo estimado da reposição: {brl(total_pedido)}",
        "",
        "## Abaixo do mínimo (classe A primeiro)",
        "",
        "| SKU | Produto | Classe | Estoque | Mínimo | Venda/dia | Pedir |",
        "|---|---|---|---|---|---|---|",
    ]
    for l in sorted(pedir, key=lambda x: (x["classe"], x["sku"])):
        md.append(f"| {l['sku']} | {l['produto']} | {l['classe']} | {l['estoque_atual']} | "
                  f"{l['estoque_minimo']} | {num(l['media_dia'])} | {l['pedir']} |")
    md += ["", "## Rascunho do pedido, por fornecedor", ""]
    for forn in sorted(por_forn):
        itens = por_forn[forn]
        md += [f"### {forn}", "", f"Olá, equipe da {forn}. Gostaria de fazer o pedido abaixo:", ""]
        for l in itens:
            md.append(f"- {l['pedir']} × {l['produto']} (SKU {l['sku']})")
        sub = sum(l["custo_pedido"] for l in itens)
        md += ["", f"Valor estimado pelo último custo: {brl(sub)}",
               "Podem confirmar preço e prazo de entrega? Obrigado.", ""]
    Path(f"{base}.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    return Path(f"{base}.md"), Path(f"{base}.csv")


def main(argv=None):
    ap = argparse.ArgumentParser(description="Reposição do Comércio (rascunho, nunca envia).")
    ap.add_argument("--vendas", default=str(AQUI / "dados" / "vendas.csv"))
    ap.add_argument("--estoque", default=str(AQUI / "dados" / "estoque.csv"))
    ap.add_argument("--cobertura", type=int, default=14, help="dias de venda que o pedido deve cobrir")
    ap.add_argument("--saida", default=str(AQUI / "saida"))
    ap.add_argument("--data", default=dt.date.today().isoformat())
    a = ap.parse_args(argv)
    linhas, total = calcular(ler_estoque(a.estoque), ler_vendas(a.vendas), a.cobertura)
    md, cs = escrever(linhas, total, a.saida, a.data)
    n = sum(1 for l in linhas if l["pedir"] > 0)
    print(f"abaixo do mínimo: {n} produtos")
    print(f"rascunho: {md}")
    print(f"planilha: {cs}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

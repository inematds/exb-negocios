"""Gera os dados FICTÍCIOS do Mercadinho Exemplo (3 meses de vendas + estoque).

Determinístico (semente fixa): rodar de novo dá os mesmos arquivos.
Uso: python3 dados/gerar.py [--fim 2026-12-18]
"""
import argparse
import csv
import datetime as dt
import random
from pathlib import Path

AQUI = Path(__file__).resolve().parent

# sku, produto, fornecedor, custo, preço, venda média/dia, estoque mínimo, lote de compra
# (a validade em dias fica em VALIDADE; o que não está lá dura mais que um mês)
PRODUTOS = [
    ("1001", "Arroz 5 kg", "Distribuidora Grãos Sul", 21.50, 28.90, 9, 40, 10),
    ("1002", "Feijão carioca 1 kg", "Distribuidora Grãos Sul", 6.20, 8.99, 14, 60, 20),
    ("1003", "Açúcar 1 kg", "Distribuidora Grãos Sul", 3.80, 5.49, 10, 40, 20),
    ("1004", "Café 500 g", "Distribuidora Grãos Sul", 14.90, 21.90, 8, 30, 12),
    ("1005", "Farinha de trigo 1 kg", "Distribuidora Grãos Sul", 4.10, 5.99, 5, 20, 10),
    ("1006", "Óleo de soja 900 ml", "Distribuidora Grãos Sul", 6.90, 9.49, 11, 48, 20),
    ("1007", "Macarrão 500 g", "Distribuidora Grãos Sul", 3.20, 4.99, 12, 48, 24),
    ("2001", "Leite integral 1 L", "Laticínios Vale Verde", 4.30, 5.99, 30, 120, 12),
    ("2002", "Iogurte 170 g", "Laticínios Vale Verde", 1.90, 3.29, 15, 40, 24),
    ("2003", "Manteiga 200 g", "Laticínios Vale Verde", 9.80, 13.90, 4, 16, 12),
    ("2004", "Queijo muçarela kg", "Laticínios Vale Verde", 32.00, 44.90, 3, 10, 5),
    ("2005", "Requeijão 200 g", "Laticínios Vale Verde", 5.60, 8.49, 5, 18, 12),
    ("3001", "Refrigerante 2 L", "Bebidas Rio Claro", 6.10, 9.99, 18, 60, 6),
    ("3002", "Água mineral 1,5 L", "Bebidas Rio Claro", 1.40, 2.99, 20, 72, 12),
    ("3003", "Suco de caixa 1 L", "Bebidas Rio Claro", 4.20, 6.79, 7, 24, 12),
    ("3004", "Cerveja lata 350 ml", "Bebidas Rio Claro", 2.60, 3.99, 35, 120, 24),
    ("3005", "Energético 250 ml", "Bebidas Rio Claro", 5.10, 8.99, 2, 12, 6),
    ("4001", "Sabão em pó 1 kg", "Limpeza Brilho", 9.40, 14.90, 4, 16, 10),
    ("4002", "Detergente 500 ml", "Limpeza Brilho", 1.60, 2.79, 12, 48, 24),
    ("4003", "Água sanitária 1 L", "Limpeza Brilho", 2.30, 3.99, 6, 24, 12),
    ("4004", "Papel higiênico 12 rolos", "Limpeza Brilho", 13.50, 19.90, 6, 20, 8),
    ("4005", "Esponja (3 un.)", "Limpeza Brilho", 2.10, 3.99, 5, 20, 20),
    ("4006", "Amaciante 2 L", "Limpeza Brilho", 8.90, 13.49, 2, 10, 6),
    ("5001", "Pão de forma", "Padaria Trigo Bom", 5.20, 7.99, 10, 20, 10),
    ("5002", "Biscoito recheado", "Padaria Trigo Bom", 1.80, 2.99, 16, 48, 24),
    ("5003", "Bolo pronto", "Padaria Trigo Bom", 7.50, 11.90, 2, 6, 4),
]

VALIDADE = {"2001": 90, "2002": 25, "2003": 60, "2004": 30, "2005": 40, "5001": 6, "5002": 120, "5003": 4}

# estoque de hoje, escolhido para ter casos claros: abaixo do mínimo, no limite e folgado
ESTOQUE_HOJE = {
    "1001": 22, "1002": 95, "1003": 18, "1004": 31, "1005": 26, "1006": 40, "1007": 70,
    "2001": 64, "2002": 52, "2003": 9, "2004": 12, "2005": 20,
    "3001": 75, "3002": 50, "3003": 30, "3004": 210, "3005": 4,
    "4001": 17, "4002": 30, "4003": 25, "4004": 11, "4005": 40, "4006": 12,
    "5001": 8, "5002": 60, "5003": 7,
}


def gerar(fim: dt.date, dias: int = 91) -> None:
    rnd = random.Random(2027)
    inicio = fim - dt.timedelta(days=dias - 1)
    with open(AQUI / "vendas.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["data", "sku", "quantidade", "valor_total"])
        d = inicio
        while d <= fim:
            fim_de_semana = d.weekday() >= 5
            for sku, _, _, _, preco, media, _, _ in PRODUTOS:
                fator = 1.3 if fim_de_semana else 1.0
                q = max(0, round(rnd.gauss(media * fator, media * 0.35)))
                if q:
                    w.writerow([d.isoformat(), sku, q, f"{q * preco:.2f}"])
            d += dt.timedelta(days=1)
    with open(AQUI / "estoque.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["sku", "produto", "fornecedor", "estoque_atual", "estoque_minimo", "custo_unitario", "lote_compra", "validade_dias"])
        for sku, nome, forn, custo, _, _, minimo, lote in PRODUTOS:
            w.writerow([sku, nome, forn, ESTOQUE_HOJE[sku], minimo, f"{custo:.2f}", lote, VALIDADE.get(sku, 365)])


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--fim", default="2026-12-18", help="último dia das vendas (AAAA-MM-DD)")
    a = ap.parse_args()
    gerar(dt.date.fromisoformat(a.fim))
    print(f"gerado: {AQUI / 'vendas.csv'} e {AQUI / 'estoque.csv'}")

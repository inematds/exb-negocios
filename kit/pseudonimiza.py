"""Pseudonimização LOCAL, sem IA: troca colunas de dado pessoal por código antes de a IA ler.

- As colunas que você indicar viram códigos (P0001, P0002…); a tabela código → valor fica em
  um arquivo que é só seu e NUNCA vai para a IA.
- No resto do arquivo (texto livre), procura padrões de CPF, CNPJ, telefone e e-mail. Achou algum:
  PARA e não grava a saída. O que ele não reconhece (um nome no meio da frase) passa. Por isso, prefira
  planilha a texto livre.
- Pela LGPD (art. 13, §4º), dado pseudonimizado continua sendo dado pessoal: isto reduz o que sai,
  não dispensa base legal nem consentimento.
"""
import csv
import re

PADROES = {
    "CPF": re.compile(r"\b\d{3}\.?\d{3}\.?\d{3}-?\d{2}\b"),
    "CNPJ": re.compile(r"\b\d{2}\.?\d{3}\.?\d{3}/?\d{4}-?\d{2}\b"),
    "telefone": re.compile(r"(?:\(?\b\d{2}\)?\s?)?\b9?\d{4}[-\s]?\d{4}\b"),
    "e-mail": re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.]+\b"),
}


def achados(texto):
    """Lista (tipo, trecho) de dados pessoais reconhecidos num texto."""
    out = []
    for tipo, rx in PADROES.items():
        for m in rx.finditer(texto):
            out.append((tipo, m.group(0)))
    return out


def pseudonimizar(linhas, colunas, prefixo="P"):
    """linhas: lista de dicts. Devolve (linhas_trocadas, chave {codigo: valor}, alertas [(linha, coluna, tipo)])."""
    codigo_de, chave, saida, alertas = {}, {}, [], []
    for i, r in enumerate(linhas, start=2):  # linha 1 é o cabeçalho
        novo = dict(r)
        for c in colunas:
            v = (r.get(c) or "").strip()
            if not v:
                continue
            if v not in codigo_de:
                cod = f"{prefixo}{len(codigo_de) + 1:04d}"
                codigo_de[v] = cod
                chave[cod] = v
            novo[c] = codigo_de[v]
        for c, v in novo.items():
            if c in colunas:
                continue
            for tipo, _ in achados(str(v or "")):
                alertas.append((i, c, tipo))
        saida.append(novo)
    return saida, chave, alertas


def arquivo(entrada, saida, chave_arq, colunas):
    with open(entrada, encoding="utf-8") as f:
        rd = csv.DictReader(f)
        campos = rd.fieldnames or []
        linhas = list(rd)
    faltam = [c for c in colunas if c not in campos]
    if faltam:
        raise SystemExit(f"coluna(s) que não existem no arquivo: {', '.join(faltam)}")
    trocadas, chave, alertas = pseudonimizar(linhas, colunas)
    if alertas:
        msg = "\n".join(f"- linha {l}, coluna '{c}': parece {t}" for l, c, t in alertas[:20])
        raise SystemExit(f"PAROU: achei dado pessoal fora das colunas trocadas. Nada foi gravado.\n{msg}")
    with open(saida, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=campos, lineterminator="\n")
        w.writeheader()
        w.writerows(trocadas)
    with open(chave_arq, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["codigo", "valor"])
        w.writerows(chave.items())
    return len(trocadas), len(chave)

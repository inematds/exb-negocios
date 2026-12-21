"""As 7 fichas e a tabela das 8 regras, lidas da VISAO.md (fonte única: mudou lá, muda aqui)."""
import re
import unicodedata
from pathlib import Path

VISAO = Path(__file__).resolve().parent.parent / "VISAO.md"

CAMPOS = [
    "Papéis", "Entrada de dados", "Dado sensível", "Canal interno", "Canal do cliente final",
    "Regras e saber", "Linha de produção", "Revisor", "Portão", "Saída",
    "Reservado", "Degraus",
]


def _slug(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def _linhas_tabela(bloco):
    out = []
    for l in bloco.splitlines():
        if l.startswith("|") and not l.startswith("|---"):
            cel = [c.strip() for c in l.strip().strip("|").split("|")]
            out.append(cel)
    return out[1:]  # sem o cabeçalho


def fichas(texto=None):
    t = texto if texto is not None else VISAO.read_text(encoding="utf-8")
    sec = t.split("## 5. Os sete negócios", 1)[1].split("\n## 6.", 1)[0]
    res = []
    for m in re.finditer(r"^### 5\.(\d) (.+?)$(.*?)(?=^### 5\.|\Z)", sec, re.S | re.M):
        titulo = m.group(2)
        nome, _, resto = titulo.partition(" — ")
        caso, *selos = [p.strip() for p in resto.split("·")]
        campos = {}
        for cel in _linhas_tabela(m.group(3)):
            if len(cel) >= 2:
                chave = next((c for c in CAMPOS if cel[0].startswith(c)), cel[0])
                campos[chave] = cel[1]
        res.append({
            "ordem": int(m.group(1)), "nome": nome.strip(), "slug": _slug(nome), "caso": caso,
            "selo": selos[0] if selos else "", "validado": selos[1] if len(selos) > 1 else "",
            "campos": campos,
        })
    return res


def regras(texto=None):
    t = texto if texto is not None else VISAO.read_text(encoding="utf-8")
    sec = t.split("## 2. O que muda nas 8 regras", 1)[1].split("\n## 3.", 1)[0]
    return [{"regra": c[0], "nos_negocios": c[1]} for c in _linhas_tabela(sec)]


def _limpa(s):
    return s.replace("**", "").replace("`", "")


def texto_ficha(f):
    linhas = [f"{f['ordem']}. {f['nome']} — {f['caso']}", f"   {f['selo']} · {f['validado']}", ""]
    for c in CAMPOS:
        if c in f["campos"]:
            linhas.append(f"   {c}: {_limpa(f['campos'][c])}")
    return "\n".join(linhas)


def texto_resumo(fs):
    return "\n".join(f"{f['ordem']}. {f['nome']:<14} {f['caso']}  [{f['selo'].split(' (')[0]}]" for f in fs)

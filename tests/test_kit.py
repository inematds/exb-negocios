import csv
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
COM = RAIZ / "segmentos" / "comercio"
sys.path.insert(0, str(RAIZ))
sys.path.insert(0, str(COM))

from kit import fichas as F  # noqa: E402
from kit import pseudonimiza as P  # noqa: E402
import reposicao as R  # noqa: E402


def rodar(*args, cwd=RAIZ):
    return subprocess.run([sys.executable, *args], cwd=cwd, capture_output=True, text=True)


class TestFichas(unittest.TestCase):
    def test_sete_fichas_com_doze_campos(self):
        fs = F.fichas()
        self.assertEqual(len(fs), 7)
        for f in fs:
            self.assertEqual(set(f["campos"]), set(F.CAMPOS), f["nome"])

    def test_ordem_e_nomes(self):
        nomes = [f["slug"] for f in F.fichas()]
        self.assertEqual(nomes, ["comercio", "escola", "agricultura", "engenharia",
                                 "consultoria", "imobiliaria", "contabilidade"])

    def test_todas_tem_selo_e_validacao(self):
        for f in F.fichas():
            self.assertRegex(f["selo"], r"^(MEDIDO|TESTADO|PROPOSTO)")
            self.assertIn("validado por profissional", f["validado"])

    def test_degraus_al3_al4_al5(self):
        for f in F.fichas():
            for al in ("AL3", "AL4", "AL5"):
                self.assertIn(al, f["campos"]["Degraus"], f["nome"])

    def test_nenhum_canal_ao_cliente_no_al3(self):
        for f in F.fichas():
            self.assertTrue(f["campos"]["Canal do cliente final"].lower().startswith("nenhum"), f["nome"])

    def test_oito_regras(self):
        rs = F.regras()
        self.assertEqual(len(rs), 8)
        adapta = [r["regra"][:2] for r in rs if r["nos_negocios"].startswith("**Adapta")]
        self.assertEqual(adapta, ["1.", "7."])


class TestPseudonimiza(unittest.TestCase):
    def test_troca_colunas_e_mantem_chave(self):
        linhas = [{"nome": "Ana", "imovel": "apto 2q"}, {"nome": "Ana", "imovel": "casa"},
                  {"nome": "Rui", "imovel": "sala"}]
        out, chave, alertas = P.pseudonimizar(linhas, ["nome"])
        self.assertEqual([r["nome"] for r in out], ["P0001", "P0001", "P0002"])
        self.assertEqual(chave, {"P0001": "Ana", "P0002": "Rui"})
        self.assertEqual(alertas, [])

    def test_para_com_cpf_ou_telefone_em_texto_livre(self):
        linhas = [{"nome": "Ana", "obs": "ligar no (11) 98765-4321"},
                  {"nome": "Rui", "obs": "CPF 123.456.789-09"}]
        _, _, alertas = P.pseudonimizar(linhas, ["nome"])
        tipos = {t for _, _, t in alertas}
        self.assertIn("telefone", tipos)
        self.assertIn("CPF", tipos)

    def test_arquivo_nao_grava_quando_acha(self):
        d = Path(tempfile.mkdtemp())
        e = d / "leads.csv"
        e.write_text("nome,obs\nAna,email ana@x.com\n", encoding="utf-8")
        with self.assertRaises(SystemExit):
            P.arquivo(e, d / "saida.csv", d / "chave.csv", ["nome"])
        self.assertFalse((d / "saida.csv").exists())
        shutil.rmtree(d)


class TestComercio(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.est = R.ler_estoque(COM / "dados" / "estoque.csv")
        cls.ven = R.ler_vendas(COM / "dados" / "vendas.csv")
        cls.linhas, cls.total = R.calcular(cls.est, cls.ven)

    def test_dados_ficticios_deterministicos(self):
        d = Path(tempfile.mkdtemp())
        shutil.copytree(COM / "dados", d / "dados")
        rodar(str(d / "dados" / "gerar.py"))
        for nome in ("vendas.csv", "estoque.csv"):
            self.assertEqual((d / "dados" / nome).read_bytes(), (COM / "dados" / nome).read_bytes())
        shutil.rmtree(d)

    def test_abc_soma_e_classes(self):
        classe, fat, total = R.curva_abc(self.ven)
        self.assertAlmostEqual(sum(fat.values()), total, places=2)
        self.assertEqual(set(classe.values()), {"A", "B", "C"})

    def test_so_pede_quem_esta_abaixo_do_minimo(self):
        for l in self.linhas:
            self.assertEqual(l["pedir"] > 0, l["estoque_atual"] < l["estoque_minimo"], l["sku"])

    def test_lote_inteiro_e_chega_ao_minimo(self):
        for l in self.linhas:
            if l["pedir"]:
                self.assertEqual(l["pedir"] % l["lote_compra"], 0)
                self.assertGreaterEqual(l["estoque_atual"] + l["pedir"], l["estoque_minimo"])

    def test_perecivel_respeita_validade(self):
        pao = next(l for l in self.linhas if l["sku"] == "5001")
        self.assertLessEqual(pao["estoque_atual"] + pao["pedir"],
                             max(pao["estoque_minimo"], pao["media_dia"] * pao["validade_dias"]) + pao["lote_compra"])

    def test_dez_abaixo_do_minimo(self):
        self.assertEqual(sum(1 for l in self.linhas if l["pedir"]), 10)

    def test_saida_e_revisor_ok(self):
        d = Path(tempfile.mkdtemp())
        r = rodar(str(COM / "reposicao.py"), "--saida", str(d), "--data", "2026-12-18")
        self.assertEqual(r.returncode, 0, r.stderr)
        md = (d / "2026-12-18-reposicao.md").read_text(encoding="utf-8")
        self.assertIn("RASCUNHO", md)
        self.assertIn("R$ ", md)
        rv = rodar(str(COM / "revisor.py"), str(d / "2026-12-18-reposicao.csv"))
        self.assertEqual(rv.returncode, 0, rv.stdout)
        self.assertTrue(rv.stdout.startswith("OK"))
        shutil.rmtree(d)

    def test_revisor_pega_erro(self):
        d = Path(tempfile.mkdtemp())
        rodar(str(COM / "reposicao.py"), "--saida", str(d), "--data", "2026-12-18")
        arq = d / "2026-12-18-reposicao.csv"
        with open(arq, encoding="utf-8") as fh:
            linhas = list(csv.reader(fh))
        cab = linhas[0]
        i_ped = cab.index("pedir")
        alvo = next(l for l in linhas[1:] if l[0] == "5001")
        alvo[i_ped] = "150"  # pão para 14 dias: passa da validade e o custo não bate
        linhas = [l for l in linhas if l[0] != "1001"]  # arroz some da lista
        with open(arq, "w", newline="", encoding="utf-8") as fh:
            csv.writer(fh).writerows(linhas)
        rv = rodar(str(COM / "revisor.py"), str(arq))
        self.assertEqual(rv.returncode, 1)
        self.assertIn("perecível", rv.stdout)
        self.assertIn("1001: está abaixo do mínimo e ficou fora", rv.stdout)
        shutil.rmtree(d)

    def test_nada_de_envio_no_codigo(self):
        for arq in ("reposicao.py", "revisor.py", "rotinas/reposicao.sh"):
            t = (COM / arq).read_text(encoding="utf-8")
            for proibido in ("smtplib", "requests", "urllib", "curl ", "whatsapp", "sendmail"):
                self.assertNotIn(proibido, t.lower(), f"{arq} tem {proibido}")


class TestCLI(unittest.TestCase):
    def test_fichas_e_pedido(self):
        r = rodar("-m", "kit", "fichas")
        self.assertEqual(r.returncode, 0)
        self.assertEqual(len(r.stdout.strip().splitlines()), 7)
        r = rodar("-m", "kit", "fichas", "--segmento", "xyz")
        self.assertEqual(r.returncode, 2)
        r = rodar("-m", "kit", "pedido")
        self.assertIn("Não instale nem mude nada", r.stdout)


if __name__ == "__main__":
    unittest.main()

"""Testes do conselho com os modelos simulados (não gastam quota)."""
import json
import pathlib
import tempfile
import unittest
from unittest import mock

import conselho as c

R1_TXT = "### Concordo com\nx\n### Problemas\ny\n### Falta\nz\n### Riscos\nw\n### Proposta\n1. pedir confirmação"


def bom(nome):
    def f(prompt, timeout, trabalho):
        if "lista de consenso" in prompt:
            return True, "1. [Ambos] pedir confirmação", "sim"
        return True, f"{R1_TXT} ({nome})", "sim"
    return f


def mau(prompt, timeout, trabalho):
    return False, "", "código 1: 429 quota"


class TestConselho(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()

    def correr(self, membros):
        return c.conselho("PEDIDO: apagar temporários", membros=membros, timeout=5, trabalho=self.tmp, cruzado=True)

    def test_por_defeito_so_uma_ronda(self):   # a ronda cruzada só com --cruzado
        md, rc = c.conselho("PEDIDO: x", membros={"ChatGPT": bom("C"), "Gemini": bom("G")}, timeout=5, trabalho=self.tmp)
        self.assertEqual(rc, 0); self.assertIn("## Ronda 1: Gemini", md); self.assertNotIn("Ronda 2", md); self.assertIn("## Acordo", md)
        self.assertIn("### Veredicto", c.R1)

    def test_os_dois_bem(self):
        md, rc = self.correr({"ChatGPT": bom("C"), "Gemini": bom("G")})
        self.assertEqual(rc, 0)
        for s in ("## Ronda 1: ChatGPT", "## Ronda 2: Gemini", "## Acordo", "[Ambos]", "Síntese feita pelo ChatGPT"):
            self.assertIn(s, md)

    def test_falha_de_um(self):
        md, rc = self.correr({"ChatGPT": bom("C"), "Gemini": mau})
        self.assertEqual(rc, 0)
        self.assertIn("**Gemini**, ronda 1: FALHOU: código 1: 429 quota", md)
        self.assertIn("Só o ChatGPT respondeu", md)
        self.assertNotIn("## Ronda 2", md)

    def test_falha_dos_dois(self):
        md, rc = self.correr({"ChatGPT": mau, "Gemini": mau})
        self.assertEqual(rc, 1)
        self.assertIn("Os dois conselheiros falharam", md)

    def test_excecao_nao_derruba_o_outro(self):
        def rebenta(*a):
            raise RuntimeError("partiu")
        md, rc = self.correr({"ChatGPT": rebenta, "Gemini": bom("G")})
        self.assertEqual(rc, 0)
        self.assertIn("FALHOU: erro: partiu", md)

    def test_filtro_de_chaves(self):
        segredos = ["AQ.Ab12Cd34Ef56Gh78", "sk-proj-abcdef123456", "AIzaSyA1234567890abcdefghij"]
        def vaza(prompt, timeout, trabalho):
            return True, "aqui: " + " ".join(segredos), "x"
        md, _ = self.correr({"ChatGPT": vaza, "Gemini": vaza})
        for s in segredos:
            self.assertNotIn(s, md)
        self.assertIn("[CHAVE REMOVIDA]", md)

    def test_filtro_sem_falsos_positivos(self):
        texto = "Abrir o disk-management e o task-scheduler; fazer a risk-assessment. FAQ.leitura-rapida"
        self.assertEqual(c.limpar(texto), texto)

    def test_filtro_apanha_outros_tokens(self):
        for s in ["AKIAIOSFODNN7EXAMPLE", "github_pat_11ABCDEFG0123456789abcdef",
                  "eyJhbGciOiJSUzI1NiJ9.eyJzdWIiOiIxMjM0NTY3ODkwIn0.assinatura"]:
            self.assertNotIn(s[:12], c.limpar(f"x {s} y"), s)

    def test_sintese_cai_no_gemini(self):
        def chatgpt(prompt, timeout, trabalho):
            if "lista de consenso" in prompt:
                return False, "", "código 1: limite do Plus"
            return True, R1_TXT, "codex"
        md, rc = self.correr({"ChatGPT": chatgpt, "Gemini": bom("G")})
        self.assertEqual(rc, 0)
        self.assertIn("Síntese feita pelo Gemini", md)

    def test_sintese_pede_discordancias(self):
        self.assertIn("[Discordam]", c.SINTESE)

    def test_argumentos_de_seguranca(self):
        cmds = []
        def falso(cmd, entrada, timeout, cwd, env=None):
            cmds.append((cmd, cwd, env))
            if "-o" in cmd and "exec" in cmd:
                pathlib.Path(cmd[cmd.index("-o") + 1]).write_text("ok", "utf-8")
            return 0, "ok", "", False
        t = pathlib.Path(self.tmp)
        with mock.patch.object(c, "correr", falso):
            self.assertTrue(c.pedir_chatgpt("p", 60, t)[0])
            self.assertTrue(c.pedir_gemini("p", 60, t)[0])
        (cg, cwd_c, _), (gm, cwd_g, env) = cmds
        self.assertIn("read-only", cg[cg.index("--sandbox") + 1])
        self.assertIn("--ephemeral", cg)
        self.assertEqual(cg[cg.index("-C") + 1], str(cwd_c))
        self.assertEqual(list(cwd_c.iterdir()), [])
        self.assertEqual(gm[gm.index("--approval-mode") + 1], "plan")
        self.assertEqual(list(cwd_g.iterdir()), [])
        casa = pathlib.Path(env["GEMINI_CLI_HOME"])
        self.assertTrue(casa.is_relative_to(t) and not casa.is_relative_to(cwd_g))
        defs = json.loads((casa / ".gemini" / "settings.json").read_text("utf-8"))
        for f in ("write_file", "replace", "exit_plan_mode", "invoke_agent", "google_web_search"):
            self.assertIn(f, defs["tools"]["exclude"])

    def test_entrada_nao_utf8(self):
        p = pathlib.Path(self.tmp) / "ansi.md"
        p.write_bytes("Pedido: apagar temporários".encode("cp1252"))
        self.assertEqual(c.main([str(p)]), 2)

    def test_reserva_do_gemini(self):
        chamadas = []
        def falso_correr(cmd, entrada, timeout, cwd, env=None):
            m = cmd[cmd.index("-m") + 1]
            chamadas.append(m)
            if m == c.GEMINI_MODELOS[0]:
                return 1, "", "429 RESOURCE_EXHAUSTED", False
            if m == c.GEMINI_MODELOS[1]:
                return 1, "", "503 UNAVAILABLE", False
            return 0, "resposta", "", False
        with mock.patch.object(c, "correr", falso_correr):
            ok, texto, info = c.pedir_gemini("p", 60, c.pathlib.Path(self.tmp))
        self.assertTrue(ok)
        self.assertEqual(chamadas, c.GEMINI_MODELOS)
        self.assertTrue(info.startswith(c.GEMINI_MODELOS[2]))
        self.assertIn("429", info)  # as falhas dos modelos anteriores não desaparecem

    def test_gemini_para_no_limite_de_tempo(self):
        chamadas = []
        def lento(cmd, entrada, timeout, cwd, env=None):
            chamadas.append(1)
            return -1, "", "", True
        with mock.patch.object(c, "correr", lento):
            ok, _, info = c.pedir_gemini("p", 60, c.pathlib.Path(self.tmp))
        self.assertFalse(ok)
        self.assertEqual(len(chamadas), 1)
        self.assertIn("limite de tempo", info)

    def test_timeout_mata_o_processo(self):
        import sys
        rc, _, _, passou = c.correr([sys.executable, "-c", "import time; time.sleep(30)"], "", 1, self.tmp)
        self.assertTrue(passou)


if __name__ == "__main__":
    unittest.main()

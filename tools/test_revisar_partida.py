import tempfile
import unittest
from pathlib import Path

from revisar_partida import revisar


def _instancia(raiz: Path, server: str, startup: str = "", latest: str = "") -> Path:
    (raiz / "logs/kubejs").mkdir(parents=True)
    (raiz / "logs/kubejs/server.txt").write_text(server)
    (raiz / "logs/kubejs/startup.txt").write_text(startup)
    (raiz / "logs/latest.log").write_text(latest)
    return raiz


class TestRevisarPartida(unittest.TestCase):
    def test_partida_limpia(self):
        with tempfile.TemporaryDirectory() as t:
            inst = _instancia(Path(t), "[ASTRALPLUS-TEST] PASS a\n[ASTRALPLUS-TEST] RESUMEN pass=1 fail=0\n")
            r = revisar(inst)
            self.assertEqual(r["resumenes"], [(1, 0)])
            self.assertEqual(r["fallos"], [])
            self.assertEqual(r["errores"], [])
            self.assertTrue(r["ok"])

    def test_partida_con_fallo_y_error(self):
        with tempfile.TemporaryDirectory() as t:
            inst = _instancia(
                Path(t),
                "[ASTRALPLUS-TEST] FAIL wakanda/mena\n[ASTRALPLUS-TEST] RESUMEN pass=0 fail=1\n",
                startup="[12:00:00] [ERR  ] Error in 'astralplus/registro.js#3'\n")
            r = revisar(inst)
            self.assertEqual(len(r["fallos"]), 1)
            self.assertEqual(len(r["errores"]), 1)
            self.assertFalse(r["ok"])

    def test_partida_sin_abrir(self):
        with tempfile.TemporaryDirectory() as t:
            r = revisar(Path(t))
            self.assertEqual(r["resumenes"], [])
            self.assertFalse(r["ok"])


if __name__ == "__main__":
    unittest.main()

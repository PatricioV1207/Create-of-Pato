import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from validar import validar


def _repo(raiz: Path, instancia: Path, originales: dict | None = None) -> None:
    (raiz / "overlay").mkdir(parents=True)
    (raiz / "tools").mkdir(parents=True)
    (raiz / "tools/originales.json").write_text(json.dumps(originales or {}))
    instancia.mkdir(parents=True, exist_ok=True)


class TestValidar(unittest.TestCase):
    def test_validar_limpio(self):
        with tempfile.TemporaryDirectory() as t:
            raiz, inst = Path(t) / "repo", Path(t) / "inst"
            _repo(raiz, inst)
            (raiz / "overlay/bien.json").write_text('{"a": 1}\n')
            self.assertEqual(validar(raiz, inst), [])

    def test_validar_json_roto(self):
        with tempfile.TemporaryDirectory() as t:
            raiz, inst = Path(t) / "repo", Path(t) / "inst"
            _repo(raiz, inst)
            (raiz / "overlay/kubejs/data").mkdir(parents=True)
            (raiz / "overlay/kubejs/data/x.json").write_text("{")
            errores = validar(raiz, inst)
            self.assertTrue(any("x.json" in e for e in errores), errores)

    def test_validar_snbt_sin_crlf(self):
        with tempfile.TemporaryDirectory() as t:
            raiz, inst = Path(t) / "repo", Path(t) / "inst"
            _repo(raiz, inst)
            d = raiz / "overlay/config/ftbquests/quests/chapters"
            d.mkdir(parents=True)
            (d / "7.snbt").write_bytes(b"{\n\tid: \"1\"\n}\n")
            errores = validar(raiz, inst)
            self.assertTrue(any("CRLF" in e and "7.snbt" in e for e in errores), errores)

    def test_validar_snbt_con_espacios(self):
        with tempfile.TemporaryDirectory() as t:
            raiz, inst = Path(t) / "repo", Path(t) / "inst"
            _repo(raiz, inst)
            d = raiz / "overlay/config/ftbquests/quests/chapters"
            d.mkdir(parents=True)
            (d / "7.snbt").write_bytes(b"{\r\n    id: \"1\"\r\n}\r\n")
            errores = validar(raiz, inst)
            self.assertTrue(any("tabuladores" in e for e in errores), errores)

    def test_validar_original_cambiado(self):
        with tempfile.TemporaryDirectory() as t:
            raiz, inst = Path(t) / "repo", Path(t) / "inst"
            rel = "kubejs/server_scripts/misc/interaction.js"
            _repo(raiz, inst, {rel: hashlib.sha256(b"original").hexdigest()})
            (inst / rel).parent.mkdir(parents=True)
            (inst / rel).write_bytes(b"cambiado")
            errores = validar(raiz, inst)
            self.assertTrue(any("interaction.js" in e for e in errores), errores)


if __name__ == "__main__":
    unittest.main()

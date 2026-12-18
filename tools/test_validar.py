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


class TestRegistro(unittest.TestCase):
    def _repo_registro(self, t, con_idioma, con_textura):
        raiz, inst = Path(t) / "repo", Path(t) / "inst"
        _repo(raiz, inst)
        reg = raiz / "overlay/kubejs/startup_scripts/registry/astralplus"
        reg.mkdir(parents=True)
        (reg / "items.js").write_text('onEvent("item.registry", e => { e.create("astralplus:raw_calvar"); });\n')
        (reg / "blocks.js").write_text('onEvent("block.registry", e => { e.create("astralplus:veiled_stone"); });\n')
        lang = raiz / "overlay/kubejs/assets/astralplus/lang"
        lang.mkdir(parents=True)
        claves = {"item.astralplus.raw_calvar": "x", "block.astralplus.veiled_stone": "x"} if con_idioma else {}
        for f in ("en_us.json", "es_es.json"):
            (lang / f).write_bytes(json.dumps(claves).encode().replace(b"\n", b"\r\n"))
        tex = raiz / "overlay/kubejs/assets/astralplus/textures"
        if con_textura:
            (tex / "item").mkdir(parents=True)
            (tex / "block").mkdir(parents=True)
            (tex / "item/raw_calvar.png").write_bytes(b"")
            (tex / "block/veiled_stone.png").write_bytes(b"")
        return raiz, inst

    def test_registro_completo(self):
        with tempfile.TemporaryDirectory() as t:
            self.assertEqual(validar(*self._repo_registro(t, True, True)), [])

    def test_registro_sin_idioma(self):
        with tempfile.TemporaryDirectory() as t:
            errores = validar(*self._repo_registro(t, False, True))
            self.assertTrue(any("item.astralplus.raw_calvar" in e and "es_es" in e for e in errores), errores)
            self.assertTrue(any("block.astralplus.veiled_stone" in e for e in errores), errores)

    def test_registro_sin_textura(self):
        with tempfile.TemporaryDirectory() as t:
            errores = validar(*self._repo_registro(t, True, False))
            self.assertTrue(any("textures/item/raw_calvar.png" in e for e in errores), errores)
            self.assertTrue(any("textures/block/veiled_stone.png" in e for e in errores), errores)

if __name__ == "__main__":
    unittest.main()

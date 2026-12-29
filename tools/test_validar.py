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
        (reg / "items.js").write_text('onEvent("item.registry", e => { e.create("astralplus:vibranium"); });\n')
        (reg / "blocks.js").write_text('onEvent("block.registry", e => { e.create("astralplus:impure_ore"); });\n')
        lang = raiz / "overlay/kubejs/assets/astralplus/lang"
        lang.mkdir(parents=True)
        claves = {"item.astralplus.vibranium": "x", "block.astralplus.impure_ore": "x"} if con_idioma else {}
        for f in ("en_us.json", "es_es.json"):
            (lang / f).write_bytes(json.dumps(claves).encode().replace(b"\n", b"\r\n"))
        tex = raiz / "overlay/kubejs/assets/astralplus/textures"
        if con_textura:
            (tex / "item").mkdir(parents=True)
            (tex / "block").mkdir(parents=True)
            (tex / "item/vibranium.png").write_bytes(b"")
            (tex / "block/impure_ore.png").write_bytes(b"")
        return raiz, inst

    def test_registro_completo(self):
        with tempfile.TemporaryDirectory() as t:
            self.assertEqual(validar(*self._repo_registro(t, True, True)), [])

    def test_registro_sin_idioma(self):
        with tempfile.TemporaryDirectory() as t:
            errores = validar(*self._repo_registro(t, False, True))
            self.assertTrue(any("item.astralplus.vibranium" in e and "es_es" in e for e in errores), errores)
            self.assertTrue(any("block.astralplus.impure_ore" in e for e in errores), errores)

    def test_registro_sin_textura(self):
        with tempfile.TemporaryDirectory() as t:
            errores = validar(*self._repo_registro(t, True, False))
            self.assertTrue(any("textures/item/vibranium.png" in e for e in errores), errores)
            self.assertTrue(any("textures/block/impure_ore.png" in e for e in errores), errores)

class TestMaquinas(unittest.TestCase):
    def _repo_maquina(self, t, maquina):
        raiz, inst = Path(t) / "repo", Path(t) / "inst"
        _repo(raiz, inst)
        d = raiz / "overlay/kubejs/data/astralplus/machines"
        d.mkdir(parents=True)
        (d / "m.json").write_text(json.dumps(maquina))
        return raiz, inst

    def test_maquina_correcta(self):
        m = {"name": "x", "components": [{"type": "custommachinery:fluid", "id": "a"},
                                          {"type": "custommachinery:fluid", "id": "b"}]}
        with tempfile.TemporaryDirectory() as t:
            self.assertEqual(validar(*self._repo_maquina(t, m)), [])

    def test_maquina_sin_nombre(self):
        with tempfile.TemporaryDirectory() as t:
            errores = validar(*self._repo_maquina(t, {"components": []}))
            self.assertTrue(any("m.json" in e and "name" in e for e in errores), errores)

    def test_maquina_depositos_repetidos(self):
        m = {"name": "x", "components": [{"type": "custommachinery:fluid", "id": "a"},
                                          {"type": "custommachinery:fluid", "id": "a"}]}
        with tempfile.TemporaryDirectory() as t:
            errores = validar(*self._repo_maquina(t, m))
            self.assertTrue(any("m.json" in e and "'a'" in e for e in errores), errores)

class TestErroresRhino(unittest.TestCase):
    """El Rhino de KubeJS 1802 se rompe al crear un objeto Error (IllegalArgumentException: fileName).
    Un try/catch o un new Error() tapan el error real y cortan el script sin avisar."""

    def _repo_js(self, t, carpeta, texto):
        raiz, inst = Path(t) / "repo", Path(t) / "inst"
        _repo(raiz, inst)
        d = raiz / carpeta
        d.mkdir(parents=True)
        (d / "s.js").write_text(texto, encoding="utf-8")
        return raiz, inst

    def _errores_rhino(self, errores):
        return [e for e in errores if "Rhino" in e]

    def test_try_catch_en_overlay(self):
        with tempfile.TemporaryDirectory() as t:
            errores = validar(*self._repo_js(t, "overlay/kubejs/server_scripts/x", "try { a(); } catch (e) { b(); }\n"))
            self.assertTrue(any("s.js:1" in e and "catch" in e for e in self._errores_rhino(errores)), errores)

    def test_new_error_en_dev(self):
        with tempfile.TemporaryDirectory() as t:
            errores = validar(*self._repo_js(t, "dev/kubejs/server_scripts/x", "let a = 1;\nthrow new TypeError(\"x\");\n"))
            self.assertTrue(any("s.js:2" in e and "Error" in e for e in self._errores_rhino(errores)), errores)

    def test_script_limpio_y_comentarios(self):
        texto = "// aquí no se usa catch (e) ni new Error()\nconsole.info(\"catch\");\n"
        with tempfile.TemporaryDirectory() as t:
            self.assertEqual(self._errores_rhino(validar(*self._repo_js(t, "overlay/kubejs/server_scripts/x", texto))), [])

if __name__ == "__main__":
    unittest.main()

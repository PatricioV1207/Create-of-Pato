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

class TestPortales(unittest.TestCase):
    def _repo_portal(self, t, bloque, con_interaccion=True, faltan=()):
        raiz, inst = Path(t) / "repo", Path(t) / "inst"
        _repo(raiz, inst)
        portal = {"block": bloque, "dim": "ad_astra:venus", "ignitionType": "ITEM",
                  "ignitionSource": "createastral:astral_conduit", "returnDim": "ad_astra:mercury",
                  "r": 217, "g": 194, "b": 122}
        for k in faltan:
            del portal[k]
        d = raiz / "overlay/kubejs/data/astralportals/portals"
        d.mkdir(parents=True)
        (d / "venusportal.json").write_text(json.dumps(portal))
        dp = inst / "kubejs/data/astralportals/portals"
        dp.mkdir(parents=True)
        (dp / "mercuryportal.json").write_text(json.dumps({"block": "createastral:mercurian_stone"}))
        m = raiz / "overlay/kubejs/server_scripts/misc"
        m.mkdir(parents=True)
        (m / "interaction.js").write_text('const conduitBlocks = ["astralplus:veiled_stone"];\n' if con_interaccion else "const conduitBlocks = [];\n")
        return raiz, inst

    def test_portal_correcto(self):
        with tempfile.TemporaryDirectory() as t:
            self.assertEqual(validar(*self._repo_portal(t, "astralplus:veiled_stone")), [])

    def test_portal_bloque_repetido(self):
        with tempfile.TemporaryDirectory() as t:
            errores = validar(*self._repo_portal(t, "createastral:mercurian_stone"))
            self.assertTrue(any("mercurian_stone" in e for e in errores), errores)

    def test_portal_sin_campos(self):
        with tempfile.TemporaryDirectory() as t:
            errores = validar(*self._repo_portal(t, "astralplus:veiled_stone", faltan=("returnDim",)))
            self.assertTrue(any("returnDim" in e for e in errores), errores)

    def test_portal_sin_conduit(self):
        with tempfile.TemporaryDirectory() as t:
            errores = validar(*self._repo_portal(t, "astralplus:veiled_stone", con_interaccion=False))
            self.assertTrue(any("interaction.js" in e for e in errores), errores)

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

PATRON_BUENO = [
    "  CB BC  ",
    "CCBEHEBCC",
    "CBHPTPHBC",
    "CBEHTHEBC",
    "  HTSTH  ",
    "CBEHTHEBC",
    "CBHPTPHBC",
    "CCBEHEBCC",
    "  CB BC  ",
]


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

class TestPatronNucleo(unittest.TestCase):
    def _repo_cierre(self, t, filas, marcas=True):
        raiz, inst = Path(t) / "repo", Path(t) / "inst"
        _repo(raiz, inst)
        d = raiz / "overlay/kubejs/server_scripts/astralplus/recipes"
        d.mkdir(parents=True)
        cuerpo = "\n".join(f'      "{f}",' for f in filas)
        if marcas:
            cuerpo = f"      // PATRON-NUCLEO-INICIO\n{cuerpo}\n      // PATRON-NUCLEO-FIN"
        (d / "cierre.js").write_text(f"const p = [\n{cuerpo}\n];\n")
        return raiz, inst

    def _errores_patron(self, errores):
        return [e for e in errores if "cierre.js" in e]

    def test_patron_correcto(self):
        with tempfile.TemporaryDirectory() as t:
            self.assertEqual(self._errores_patron(validar(*self._repo_cierre(t, PATRON_BUENO))), [])

    def test_patron_sin_marcas(self):
        with tempfile.TemporaryDirectory() as t:
            errores = self._errores_patron(validar(*self._repo_cierre(t, PATRON_BUENO, marcas=False)))
            self.assertTrue(errores, "debería avisar de que faltan las marcas")

    def test_patron_cuenta_mal(self):
        filas = list(PATRON_BUENO)
        filas[0] = "  CB CC  "  # una B menos y una C de más
        with tempfile.TemporaryDirectory() as t:
            errores = self._errores_patron(validar(*self._repo_cierre(t, filas)))
            self.assertTrue(any("B" in e for e in errores), errores)

    def test_patron_singularidad_descentrada(self):
        filas = list(PATRON_BUENO)
        filas[4] = "  HTTSH  "
        with tempfile.TemporaryDirectory() as t:
            errores = self._errores_patron(validar(*self._repo_cierre(t, filas)))
            self.assertTrue(any("centro" in e for e in errores), errores)

    def test_patron_fila_corta(self):
        filas = list(PATRON_BUENO)
        filas[2] = "CBHPTPHB"
        with tempfile.TemporaryDirectory() as t:
            errores = self._errores_patron(validar(*self._repo_cierre(t, filas)))
            self.assertTrue(errores)

if __name__ == "__main__":
    unittest.main()

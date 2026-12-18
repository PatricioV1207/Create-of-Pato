import tempfile
import unittest
from pathlib import Path

from rutas import INSTANCIA
from validar import revisar_sintaxis_js, rhino_disponible


@unittest.skipUnless(rhino_disponible(), "sin Java 17 o sin el jar de Rhino del pack")
class TestSintaxisJs(unittest.TestCase):
    def test_script_roto(self):
        with tempfile.TemporaryDirectory() as t:
            f = Path(t) / "roto.js"
            f.write_text('onEvent("item.registry", (event) => {\n  event.create("a"\n});\n')
            errores = revisar_sintaxis_js([f])
            self.assertEqual(len(errores), 1, errores)
            self.assertIn("roto.js", errores[0])

    def test_scripts_del_pack_son_validos(self):
        scripts = sorted((INSTANCIA / "kubejs/startup_scripts/registry").rglob("*.js"))
        self.assertGreater(len(scripts), 5)
        self.assertEqual(revisar_sintaxis_js(scripts), [])


if __name__ == "__main__":
    unittest.main()

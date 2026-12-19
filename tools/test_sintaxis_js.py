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

    def _errores(self, texto):
        with tempfile.TemporaryDirectory() as t:
            f = Path(t) / "s.js"
            f.write_text(texto, encoding="utf-8")
            return revisar_sintaxis_js([f])

    # El Rhino de KubeJS 1802 lanza "redeclaration of var" con un const dentro de un bloque
    # cuando la función crea otra función, o cuando el bloque está al nivel principal del script.
    def test_const_en_bloque_con_funcion_interna(self):
        errores = self._errores("(() => {\n  const f = [1].map((x) => x);\n  if (f) {\n    const n = 1;\n  }\n})();\n")
        self.assertEqual(len(errores), 1, errores)
        self.assertIn("s.js:4", errores[0])
        self.assertIn("const", errores[0])

    def test_const_en_bloque_al_nivel_del_script(self):
        errores = self._errores("if (true) {\n  const n = 1;\n}\n")
        self.assertEqual(len(errores), 1, errores)
        self.assertIn("s.js:2", errores[0])

    def test_const_en_bloque_sin_funcion_interna(self):
        self.assertEqual(self._errores("(() => {\n  if (true) {\n    const n = 1;\n  }\n})();\n"), [])

    def test_let_en_bloque_y_const_arriba(self):
        texto = "(() => {\n  const f = () => 1;\n  if (f) {\n    let n = 1;\n  }\n})();\n"
        self.assertEqual(self._errores(texto), [])

    def test_const_en_bloque_de_una_flecha_interna_sin_funciones(self):
        texto = "(() => {\n  const f = () => 1;\n  [1].forEach((x) => {\n    if (x) {\n      const n = x;\n    }\n  });\n})();\n"
        self.assertEqual(self._errores(texto), [])

    # Visto en la partida de prueba del 2026-12-19: un const dentro del cuerpo de un bucle se queda con el
    # valor de la primera vuelta, sin dar ningún error (const en for: 0,0,0; let en for: 0,10,20). Así el
    # Propulsor de Plasma solo se rompía si estaba en la primera ranura. En cambio, `for (const x of ...)`
    # da 5,6,7 bien, y un const dentro de una flecha llamada en cada vuelta también va bien.
    def test_const_dentro_de_un_for(self):
        errores = self._errores("(() => {\n  for (let i = 0; i < 3; i++) {\n    const x = i;\n  }\n})();\n")
        self.assertEqual(len(errores), 1, errores)
        self.assertIn("s.js:3", errores[0])
        self.assertIn("bucle", errores[0])

    def test_const_dentro_de_un_if_dentro_de_un_while(self):
        texto = "(() => {\n  let i = 0;\n  while (i < 3) {\n    if (i) {\n      const x = i;\n    }\n    i++;\n  }\n})();\n"
        errores = self._errores(texto)
        self.assertEqual(len(errores), 1, errores)
        self.assertIn("s.js:5", errores[0])

    def test_const_como_variable_del_for_of_es_valido(self):
        self.assertEqual(self._errores("(() => {\n  for (const x of [1, 2]) {\n    print(x);\n  }\n})();\n"), [])

    def test_const_en_una_flecha_llamada_dentro_de_un_for_es_valido(self):
        texto = "(() => {\n  for (let i = 0; i < 3; i++) {\n    [i].forEach((x) => {\n      const y = x;\n    });\n  }\n})();\n"
        self.assertEqual(self._errores(texto), [])

    def test_scripts_del_pack_son_validos(self):
        scripts = sorted((INSTANCIA / "kubejs/startup_scripts/registry").rglob("*.js"))
        self.assertGreater(len(scripts), 5)
        self.assertEqual(revisar_sintaxis_js(scripts), [])


if __name__ == "__main__":
    unittest.main()

import unittest

from rutas import INSTANCIA
from snbt import parse


class TestSnbt(unittest.TestCase):
    def test_snbt_lee_capitulo_6(self):
        texto = (INSTANCIA / "config/ftbquests/quests/chapters/6.snbt").read_text(encoding="utf-8")
        capitulo = parse(texto)
        self.assertEqual(capitulo["filename"], "6")
        self.assertEqual(len(capitulo["quests"]), 54)

    def test_snbt_lista_tipada_y_escapes(self):
        datos = parse('{ a: [I; 1, 2], b: "x\\"y", c: 2.0d }')
        self.assertEqual(datos["a"], ["1", "2"])
        self.assertEqual(datos["b"], 'x"y')
        self.assertEqual(datos["c"], "2.0d")


if __name__ == "__main__":
    unittest.main()

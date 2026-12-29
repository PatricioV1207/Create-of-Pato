"""El mod del guardián compila, trae lo necesario y sus golpes coinciden con las animaciones."""
import json
import re
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "jefe"))
import compilar  # noqa: E402
import mod_rei  # noqa: E402

R = compilar.FUENTE / "recursos"
A = R / "assets/astralplus_jefe"
JAVA = compilar.FUENTE / "src/astralplus/jefe"


def lee(f):
    return json.loads(Path(f).read_text(encoding="utf-8"))


class TestDatos(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mov = lee(R / "astralplus_jefe_movimientos.json")
        cls.tabla = (JAVA / "Ataques.java").read_text(encoding="utf-8")
        cls.golpes = {}
        for i, n in re.findall(r'golpe\("(\w+)", (\d+),', cls.tabla):
            cls.golpes.setdefault(i, set()).add(int(n))
        for n, i in re.findall(r'for \(int i = 0; i < (\d+); i\+\+\) golpe\("(\w+)", i,', cls.tabla):
            cls.golpes.setdefault(i, set()).update(range(int(n)))

    def test_cada_movimiento_tiene_su_animacion(self):
        a = {k.split(".")[-1]: v for k, v in lee(A / "animations/guardian.animation.json")["animations"].items()}
        for i, m in self.mov.items():
            self.assertIn(i, a)
            self.assertAlmostEqual(a[i]["animation_length"], m["dur"], 3, i)
        self.assertIn("muerto", a)

    def test_cada_golpe_animado_hace_algo(self):
        """Todo golpe de una coreografía tiene daño en la tabla, y la tabla no inventa golpes."""
        especiales = {"lanza_arrojada", "relampago", "surcos", "clavar", "agarre"}  # programados aparte en Guardian.java
        for i, m in self.mov.items():
            if i not in especiales:
                self.assertEqual(self.golpes.get(i, set()), set(range(len(m["golpes"]))), i)
        self.assertLessEqual(set(self.golpes), set(self.mov))

    def test_hay_21_ataques_que_elegir(self):
        opciones = re.findall(r'opcion\("(\w+)", ([12]),', self.tabla)
        self.assertEqual(len(opciones), 20)  # más la onda morada, que sale a los 12 golpes
        self.assertLessEqual({i for i, _ in opciones}, set(self.mov))
        self.assertEqual({f for _, f in opciones}, {"1", "2"})

    def test_huesos_animados_existen(self):
        huesos = {b["name"] for b in lee(A / "geo/guardian.geo.json")["minecraft:geometry"][0]["bones"]}
        for n, a in lee(A / "animations/guardian.animation.json")["animations"].items():
            self.assertLessEqual(set(a.get("bones", {})), huesos, n)

    def test_textos_en_los_dos_idiomas(self):
        en, es = (lee(A / f"lang/{i}.json") for i in ("en_us", "es_es"))
        self.assertEqual(set(en), set(es))
        self.assertIn("entity.astralplus_jefe.guardian", en)


@unittest.skipUnless(mod_rei.se_puede_compilar(), "hace falta un JDK 17 y el perfil del pack")
class TestJar(unittest.TestCase):
    def test_compila_y_esta_al_dia(self):
        with tempfile.TemporaryDirectory() as t:
            jar = compilar.compilar(Path(t) / "j.jar")
            with zipfile.ZipFile(jar) as z:
                nombres = set(z.namelist())
                ficha = json.loads(z.read("fabric.mod.json"))
                clases = b"".join(z.read(n) for n in nombres if n.endswith(".class"))
            for lista in ficha["entrypoints"].values():
                for c in lista:
                    self.assertIn(c.replace(".", "/") + ".class", nombres)
            self.assertNotIn(b"net/minecraft/world/", clases, "quedan nombres legibles sin traducir")
            self.assertEqual(jar.read_bytes(), compilar.JAR.read_bytes(), "el jar está desfasado: py tools/jefe/compilar.py")

    def test_los_combos_no_echan_al_jugador(self):
        """Un golpe intermedio con mucho empujón aparta al jugador y el siguiente no le da nunca."""
        s = (JAVA / "Ataques.java").read_text(encoding="utf-8")
        g = [(i, int(n), float(l)) for i, n, l in re.findall(r'golpe\("(\w+)", (\d+), Forma\.\w+(?:, [\d.]+f?){3}, ([\d.]+)f?,', s)]
        ultimo = {i: max(n for j, n, _ in g if j == i) for i, _, _ in g}
        self.assertGreater(len(g), 20)
        self.assertEqual([x for x in g if x[1] < ultimo[x[0]] and x[2] > .5], [])


if __name__ == "__main__":
    unittest.main()

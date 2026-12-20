"""El mod de REI del capítulo 7 (mod/): dibuja en REI las recetas de nuestras máquinas de Custom Machinery."""
import json
import re
import subprocess
import tempfile
import unittest
import zipfile
from pathlib import Path

import mod_rei
from rutas import REPO

FUENTE = REPO / "mod"
JAVA = sorted((FUENTE / "src").rglob("*.java"))
IDIOMAS = FUENTE / "recursos" / "assets" / "astralplus_rei" / "lang"


def _claves_usadas() -> set[str]:
    texto = "\n".join(f.read_text(encoding="utf-8") for f in JAVA)
    return set(re.findall(r'"(astralplus_rei\.[a-z0-9_.]+)"', texto))


class TestModRei(unittest.TestCase):
    def test_ficha_del_mod(self):
        ficha = json.loads((FUENTE / "recursos" / "fabric.mod.json").read_text(encoding="utf-8"))
        self.assertEqual(ficha["id"], "astralplus_rei")
        self.assertEqual(ficha["version"], mod_rei.VERSION)
        # Solo hace falta en el cliente: el servidor no tiene REI y lo ignora
        self.assertEqual(ficha["environment"], "client")
        self.assertEqual(ficha["entrypoints"], {"rei_client": ["astralplus.rei.PluginRei"]})
        self.assertLessEqual({"minecraft", "roughlyenoughitems", "custommachinery", "techreborn"},
                             set(ficha["depends"]))

    def test_textos_en_los_dos_idiomas(self):
        en = json.loads((IDIOMAS / "en_us.json").read_text(encoding="utf-8"))
        es = json.loads((IDIOMAS / "es_es.json").read_text(encoding="utf-8"))
        self.assertEqual(set(en), set(es))
        usadas = _claves_usadas()
        # Las que acaban en «.» son prefijos (p. ej. el nombre de cada dimensión)
        fijas = {c for c in usadas if not c.endswith(".")}
        prefijos = {c for c in usadas if c.endswith(".")}
        self.assertEqual(fijas - set(en), set(), "faltan en el idioma")
        sobran = {c for c in en if c not in fijas and not any(c.startswith(p) for p in prefijos)}
        self.assertEqual(sobran, set(), "no las usa el mod")

    def test_jar_en_el_overlay(self):
        jars = sorted(p.name for p in (REPO / "overlay" / "mods").glob("*.jar"))
        self.assertEqual(jars, [mod_rei.JAR.name])

    def test_clases_para_java_17(self):
        with zipfile.ZipFile(mod_rei.JAR) as z:
            clases = [n for n in z.namelist() if n.endswith(".class")]
            self.assertTrue(clases)
            for n in clases:
                cabecera = z.read(n)[:8]
                self.assertEqual(cabecera[:4], b"\xca\xfe\xba\xbe", n)
                self.assertEqual(int.from_bytes(cabecera[6:8], "big"), 61, n)  # 61 = Java 17

    def test_jar_trae_ficha_e_idiomas(self):
        with zipfile.ZipFile(mod_rei.JAR) as z:
            nombres = set(z.namelist())
        self.assertLessEqual({"fabric.mod.json", "assets/astralplus_rei/lang/en_us.json",
                              "assets/astralplus_rei/lang/es_es.json"}, nombres)

    @unittest.skipUnless(mod_rei.se_puede_compilar(), "hace falta un JDK 17 y el perfil del pack")
    def test_jar_al_dia(self):
        """El jar del overlay es exactamente el que sale de compilar la fuente de mod/."""
        with tempfile.TemporaryDirectory() as tmp:
            nuevo = mod_rei.compilar(Path(tmp) / "nuevo.jar")
            self.assertEqual(nuevo.read_bytes(), mod_rei.JAR.read_bytes(),
                             "el jar está desfasado: ejecuta py tools/mod_rei.py")

    @unittest.skipUnless(mod_rei.javac(), "hace falta un JDK 17")
    def test_textos_en_java(self):
        """Números y tiempos: mod/prueba/PruebaTextos.java, con Java puro (sin Minecraft)."""
        with tempfile.TemporaryDirectory() as tmp:
            fuentes = [FUENTE / "src/astralplus/rei/Textos.java", FUENTE / "prueba/PruebaTextos.java"]
            hecho = subprocess.run([str(mod_rei.javac()), "-encoding", "UTF-8", "-d", tmp, *map(str, fuentes)],
                                   capture_output=True, text=True)
            self.assertEqual(hecho.returncode, 0, hecho.stderr)
            java = mod_rei.javac().with_name(mod_rei.javac().name.replace("javac", "java"))
            hecho = subprocess.run([str(java), "-cp", tmp, "astralplus.rei.PruebaTextos"],
                                   capture_output=True, text=True, encoding="utf-8")
            self.assertEqual(hecho.returncode, 0, hecho.stdout + hecho.stderr)
            self.assertIn("OK", hecho.stdout)


if __name__ == "__main__":
    unittest.main()

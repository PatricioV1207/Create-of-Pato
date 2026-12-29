import re
import unittest
import zipfile

from rutas import REPO


class TestReadme(unittest.TestCase):
    """20-12-2026, Patricio: la portada del repo de GitHub (README.md) explica el proyecto a los jugadores."""

    def setUp(self):
        self.texto = (REPO / "README.md").read_text(encoding="utf-8")

    def test_enlaza_instalar_md_y_el_pack_original(self):
        self.assertIn("(INSTALAR.md)", self.texto)
        self.assertIn("https://www.curseforge.com/minecraft/modpacks/create-astral", self.texto)

    def test_nombra_cada_mod_que_hay(self):
        for mod in sorted(p.name for p in REPO.glob("mod_*") if p.is_dir()):
            self.assertIn(f"`{mod}/`", self.texto)

    def test_la_descarga_existe(self):
        """El enlace de descarga lleva al último zip que hay en descargas/, y es el único."""
        m = re.search(r"https://github\.com/PatricioV1207/Create-of-Pato/raw/capitulo-7/(descargas/create-astral-plus-[\d.]+\.zip)\)", self.texto)
        self.assertTrue(m)
        self.assertEqual([p.relative_to(REPO).as_posix() for p in (REPO / "descargas").iterdir()], [m.group(1)])
        with zipfile.ZipFile(REPO / m.group(1)) as z:
            self.assertEqual(z.read("INSTALAR.md"), (REPO / "INSTALAR.md").read_bytes())

    def test_no_nombra_carpetas_que_ya_no_estan(self):
        for carpeta in ("`mod/`", "`mod_nave/`"):
            self.assertNotIn(carpeta, self.texto)


if __name__ == "__main__":
    unittest.main()

import json
import re
import unittest

from rutas import REPO


class TestReadme(unittest.TestCase):
    """20-12-2026, Patricio: el repo de GitHub explica en su portada (README.md) cómo instalar el capítulo.
    Lo que dice tiene que coincidir con el capítulo y con INSTALAR.md."""

    def setUp(self):
        self.texto = (REPO / "README.md").read_text(encoding="utf-8")

    def test_numero_de_misiones(self):
        misiones = json.loads((REPO / "fuente/misiones_cap7.json").read_text(encoding="utf-8"))["misiones"]
        self.assertIn(f"{len(misiones)} misiones", self.texto)

    def test_comandos_para_abrir_el_capitulo(self):
        """Los mismos dos comandos que INSTALAR.md, que se comprobaron en una partida."""
        instalar = (REPO / "INSTALAR.md").read_text(encoding="utf-8")
        comandos = re.findall(r"^[ \t]*(/ftbquests change_progress @s complete \w+)\r?$", instalar, re.M)
        self.assertEqual(len(comandos), 2)
        for c in comandos:
            self.assertIn(c, self.texto)

    def test_enlaza_instalar_md_y_el_pack_original(self):
        self.assertIn("(INSTALAR.md)", self.texto)
        self.assertIn("https://www.curseforge.com/minecraft/modpacks/create-astral", self.texto)

    def test_pasos_de_curseforge(self):
        """La app de CurseForge puede estar en inglés o en español: se nombran los dos botones."""
        for boton in ("Clone as", "Open Folder", "Releases"):
            self.assertIn(boton, self.texto)


if __name__ == "__main__":
    unittest.main()

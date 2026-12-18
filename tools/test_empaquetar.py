import tempfile
import unittest
import zipfile
from pathlib import Path

from empaquetar import empaquetar
from rutas import REPO


class TestEmpaquetar(unittest.TestCase):
    def test_contenido_del_zip(self):
        with tempfile.TemporaryDirectory() as t:
            zip_ = empaquetar(REPO, "prueba", Path(t))
            self.assertEqual(zip_.name, "create-astral-plus-cap7-prueba.zip")
            nombres = zipfile.ZipFile(zip_).namelist()
            self.assertIn("kubejs/startup_scripts/registry/astralplus/items.js", nombres)
            self.assertIn("config/ftbquests/quests/chapters/7.snbt", nombres)
            self.assertIn("INSTALAR.md", nombres)
            self.assertFalse([n for n in nombres if "astralplus_dev" in n])
            self.assertFalse([n for n in nombres if n.startswith("overlay/") or n.endswith(".DS_Store")])


if __name__ == "__main__":
    unittest.main()

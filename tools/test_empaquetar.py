import json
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
            self.assertEqual(zip_.name, "create-astral-plus-prueba.zip")
            with zipfile.ZipFile(zip_) as z:
                nombres = z.namelist()
            self.assertIn("INSTALAR.md", nombres)
            # Los mods de otras personas no se reparten: cada uno los instala desde CurseForge
            versiones = {m.parent.parent.name.removeprefix("mod_"): json.loads(m.read_text(encoding="utf-8"))["version"]
                         for m in REPO.glob("mod_*/recursos/fabric.mod.json")}
            self.assertEqual(set(versiones), {"jefe", "refineria", "traje", "wakanda"})
            self.assertEqual(sorted(n for n in nombres if n.endswith(".jar")), sorted(f"mods/astralplus-{n}-{v}.jar" for n, v in versiones.items()))
            self.assertFalse([n for n in nombres if "astralplus_dev" in n])
            self.assertFalse([n for n in nombres if n.startswith("overlay/") or n.endswith(".DS_Store")])

    def test_avisa_si_falta_compilar_un_mod(self):
        with tempfile.TemporaryDirectory() as t:
            (Path(t) / "mod_nuevo/recursos").mkdir(parents=True)
            (Path(t) / "mod_nuevo/recursos/fabric.mod.json").write_text('{"version": "2.0"}', encoding="utf-8")
            with self.assertRaisesRegex(SystemExit, "astralplus-nuevo-2.0.jar"):
                empaquetar(Path(t), "prueba")


if __name__ == "__main__":
    unittest.main()

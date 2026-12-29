"""Las piezas comunes con las que se compilan los mods del proyecto (tools/mod_rei.py)."""
import tempfile
import unittest
import zipfile
from pathlib import Path

import mod_rei


class TestCompilarMods(unittest.TestCase):
    def test_jar_siempre_igual(self):
        """Mismos archivos, mismo jar, aunque lleguen en otro orden: así se sabe si un jar está al día."""
        with tempfile.TemporaryDirectory() as t:
            a, b = Path(t) / "a.jar", Path(t) / "mods" / "b.jar"
            mod_rei._escribir_jar(a, {"uno.txt": b"1", "dos.txt": b"2"})
            mod_rei._escribir_jar(b, {"dos.txt": b"2", "uno.txt": b"1"})
            self.assertEqual(a.read_bytes(), b.read_bytes())
            with zipfile.ZipFile(a) as z:
                self.assertEqual({n: z.read(n) for n in z.namelist()}, {"uno.txt": b"1", "dos.txt": b"2"})

    @unittest.skipUnless(mod_rei.se_puede_compilar(), "hace falta un JDK 17 y el perfil del pack")
    def test_classpath_con_minecraft_y_los_mods(self):
        nombres = [p.name for p in mod_rei.classpath()]
        self.assertEqual(nombres[0], "client-intermediary.jar")
        self.assertTrue(any(n.startswith("geckolib") for n in nombres), "falta GeckoLib, que usan los mobs")


if __name__ == "__main__":
    unittest.main()

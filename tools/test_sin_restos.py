"""28-12-2026, Patricio: los capítulos 7 (Venus) y 8 (El Varadero) antiguos se eliminaron enteros. Que no vuelvan."""
import json
import re
import unittest

from rutas import REPO

VIEJO = re.compile(r"venus|calvar|varadero|antimatter|plasma_forge|fusion_reactor|jump_core|asteroid|cap8|"
                   r"bosses_of_mass|more_structures|astralplus[_-](nave|rei)|astralplus:", re.I)
TEXTO = {".js", ".json", ".json5", ".snbt", ".java", ".txt", ".mcmeta"}
CARPETAS = ["overlay", "dev", "fuente", *(p.name for p in sorted(REPO.glob("mod*")) if p.is_dir())]
# La autoprueba pregunta por objetos «astralplus:no_existe» para ver que sabe decir que no
PERMITIDO = "astralplus:no_existe"


class TestSinRestos(unittest.TestCase):
    def test_ningun_archivo_de_los_capitulos_viejos(self):
        self.assertIn("mod_wakanda", CARPETAS)
        restos = []
        for carpeta in CARPETAS:
            for f in sorted((REPO / carpeta).rglob("*")):
                if not f.is_file():
                    continue
                ruta = f.relative_to(REPO).as_posix()
                if VIEJO.search(ruta):
                    restos.append(ruta)
                elif f.suffix in TEXTO:
                    hallado = VIEJO.search(f.read_text(encoding="utf-8").replace(PERMITIDO, ""))
                    if hallado:
                        restos.append(f"{ruta}: {hallado.group(0)}")
        self.assertEqual(restos, [])

    def test_no_se_sustituye_nada_del_pack(self):
        """Los 8 archivos del pack que cambiaban los capítulos viejos vuelven a ser los originales."""
        self.assertEqual(json.loads((REPO / "tools/originales.json").read_text(encoding="utf-8")), {})


if __name__ == "__main__":
    unittest.main()

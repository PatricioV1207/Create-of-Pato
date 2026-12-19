import tempfile
import unittest
from pathlib import Path

from rutas import REPO
from texturas import FUENTE, escribir_png, generar, leer_plantilla, leer_png, paleta

OVERLAY = REPO / "overlay/kubejs/assets/astralplus/textures"


def _plantillas() -> list[Path]:
    return sorted(FUENTE.glob("*/*.txt"))


class TestTexturas(unittest.TestCase):
    def test_png_ida_y_vuelta(self):
        pixeles = [(x * 16, y * 16, 128, 255 if (x + y) % 3 else 0) for y in range(16) for x in range(16)]
        self.assertEqual(leer_png(escribir_png(16, 16, pixeles)), (16, 16, pixeles))

    def test_plantillas_16x16_con_letras_de_la_paleta(self):
        letras = set(paleta())
        self.assertGreater(len(_plantillas()), 0)
        for f in _plantillas():
            filas = leer_plantilla(f)
            self.assertEqual(len(filas), 16, f.name)
            for n, fila in enumerate(filas, 1):
                self.assertEqual(len(fila), 16, f"{f.name} fila {n}")
                self.assertFalse(set(fila) - letras, f"{f.name} fila {n}: letras sin color")

    def test_cada_textura_tiene_plantilla(self):
        hechas = {p.relative_to(OVERLAY).with_suffix("") for p in OVERLAY.rglob("*.png")}
        plantillas = {p.relative_to(FUENTE).with_suffix("") for p in _plantillas()}
        self.assertEqual(hechas, plantillas)

    def test_overlay_al_dia(self):
        """Los PNG del repositorio son los que salen de las plantillas (nadie olvidó regenerar)."""
        with tempfile.TemporaryDirectory() as t:
            for p in generar(Path(t)):
                rel = p.relative_to(t)
                self.assertEqual((OVERLAY / rel).read_bytes(), p.read_bytes(), f"regenerar: {rel}")

    def test_bloques_opacos(self):
        colores = paleta()
        for f in FUENTE.glob("block/*.txt"):
            transparentes = [c for fila in leer_plantilla(f) for c in fila if colores[c][3] < 255]
            self.assertEqual(transparentes, [], f.name)

    def test_incompletas_distintas_de_su_pieza(self):
        for f in FUENTE.glob("item/incomplete_*.txt"):
            pieza = f.with_name(f.name.removeprefix("incomplete_"))
            if not pieza.exists():
                pieza = FUENTE / "block" / pieza.name
            distintos = sum(a != b for fa, fb in zip(leer_plantilla(f), leer_plantilla(pieza)) for a, b in zip(fa, fb))
            self.assertGreaterEqual(distintos, 20, f.name)


if __name__ == "__main__":
    unittest.main()

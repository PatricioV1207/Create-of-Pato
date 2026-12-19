import struct
import tempfile
import unittest
import zlib
from pathlib import Path

from rutas import INSTANCIA, REPO
from texturas import (FUENTE, TEXTURAS, escribir_png, generar_plantillas, generar_recoloreadas, leer_plantilla,
                      leer_png, paleta, recolorear)

OVERLAY = REPO / "overlay/kubejs/assets/astralplus/textures"


def _png_rgba(ancho: int, alto: int, pixel: tuple) -> bytes:
    fila = b"\x00" + bytes(pixel) * ancho
    datos = zlib.compress(fila * alto)

    def trozo(tipo, cuerpo):
        return struct.pack(">I", len(cuerpo)) + tipo + cuerpo + struct.pack(">I", zlib.crc32(tipo + cuerpo))

    cabecera = struct.pack(">IIBBBBB", ancho, alto, 8, 6, 0, 0, 0)
    return b"\x89PNG\r\n\x1a\n" + trozo(b"IHDR", cabecera) + trozo(b"IDAT", datos) + trozo(b"IEND", b"")


def _plantillas() -> list[Path]:
    return sorted(FUENTE.glob("*/*.txt"))


def _nombres_plantillas() -> set[str]:
    return {f"{p.parent.name}/{p.stem}" for p in _plantillas()}


def _nombres_recoloreadas() -> set[str]:
    return {f"{carpeta}/{nombre}" for carpeta, nombre, *_ in TEXTURAS}


def _comparar(test, escritos: list[Path], raiz: str):
    for p in escritos:
        rel = p.relative_to(raiz)
        test.assertEqual((OVERLAY / rel).read_bytes(), p.read_bytes(), f"regenerar: {rel}")


class TestRecolorear(unittest.TestCase):
    def test_recolorear_tamano(self):
        salida = recolorear(_png_rgba(16, 16, (10, 20, 30, 255)), (83, 102, 115))
        ancho, alto, _ = leer_png(salida)
        self.assertEqual((ancho, alto), (16, 16))

    def test_recolorear_blanco(self):
        salida = recolorear(_png_rgba(1, 1, (255, 255, 255, 255)), (83, 102, 115))
        self.assertEqual(leer_png(salida)[2][0], (83, 102, 115, 255))

    def test_recolorear_respeta_transparencia(self):
        salida = recolorear(_png_rgba(1, 1, (255, 255, 255, 0)), (83, 102, 115))
        self.assertEqual(leer_png(salida)[2][0][3], 0)

    def test_leer_paleta_4_bits(self):
        # 2x1 píxeles con paleta de 2 colores: índice 0 rojo, índice 1 verde transparente
        cuerpo = struct.pack(">IIBBBBB", 2, 1, 4, 3, 0, 0, 0)

        def trozo(tipo, c):
            return struct.pack(">I", len(c)) + tipo + c + struct.pack(">I", zlib.crc32(tipo + c))
        png = (b"\x89PNG\r\n\x1a\n" + trozo(b"IHDR", cuerpo)
               + trozo(b"PLTE", bytes([255, 0, 0, 0, 255, 0])) + trozo(b"tRNS", bytes([255, 0]))
               + trozo(b"IDAT", zlib.compress(b"\x00\x01")) + trozo(b"IEND", b""))
        self.assertEqual(leer_png(png)[2], [(255, 0, 0, 255), (0, 255, 0, 0)])

    def test_png_ida_y_vuelta(self):
        pixeles = [(x * 16, y * 16, 128, 255 if (x + y) % 3 else 0) for y in range(16) for x in range(16)]
        self.assertEqual(leer_png(escribir_png(16, 16, pixeles)), (16, 16, pixeles))


class TestOrigenDeCadaTextura(unittest.TestCase):
    def test_solo_el_propulsor_esta_dibujado_a_mano(self):
        """Patricio eligió (18-12-2026) dejar a mano solo las dos del propulsor; el resto, como antes."""
        self.assertEqual(_nombres_plantillas(), {"item/plasma_thruster", "item/incomplete_plasma_thruster"})

    def test_cada_textura_tiene_un_solo_origen(self):
        hechas = {p.relative_to(OVERLAY).with_suffix("").as_posix() for p in OVERLAY.rglob("*.png")}
        a_mano, recoloreadas = _nombres_plantillas(), _nombres_recoloreadas()
        self.assertEqual(a_mano & recoloreadas, set())
        self.assertEqual(hechas, a_mano | recoloreadas)


class TestPlantillas(unittest.TestCase):
    def test_plantillas_16x16_con_letras_de_la_paleta(self):
        letras = set(paleta())
        for f in _plantillas():
            filas = leer_plantilla(f)
            self.assertEqual(len(filas), 16, f.name)
            for n, fila in enumerate(filas, 1):
                self.assertEqual(len(fila), 16, f"{f.name} fila {n}")
                self.assertFalse(set(fila) - letras, f"{f.name} fila {n}: letras sin color")

    def test_plantillas_al_dia(self):
        """Los PNG dibujados a mano son los que salen de sus plantillas (nadie olvidó regenerar)."""
        with tempfile.TemporaryDirectory() as t:
            _comparar(self, generar_plantillas(Path(t)), t)

    def test_incompleta_distinta_de_la_pieza(self):
        incompleta = leer_plantilla(FUENTE / "item/incomplete_plasma_thruster.txt")
        pieza = leer_plantilla(FUENTE / "item/plasma_thruster.txt")
        distintos = sum(a != b for fa, fb in zip(incompleta, pieza) for a, b in zip(fa, fb))
        self.assertGreaterEqual(distintos, 20)


@unittest.skipUnless((INSTANCIA / "mods").is_dir(), "hace falta la instancia original para leer las texturas base")
class TestRecoloreadasComoAntes(unittest.TestCase):
    def test_recoloreadas_al_dia(self):
        """Las 14 recoloreadas salen idénticas a las del repositorio."""
        with tempfile.TemporaryDirectory() as t:
            escritos = generar_recoloreadas(Path(t))
            self.assertEqual(len(escritos), 14)
            _comparar(self, escritos, t)


if __name__ == "__main__":
    unittest.main()

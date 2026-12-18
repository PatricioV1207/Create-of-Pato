import struct
import unittest
import zlib

from texturas import leer_png, recolorear


def _png_rgba(ancho: int, alto: int, pixel: tuple) -> bytes:
    fila = b"\x00" + bytes(pixel) * ancho
    datos = zlib.compress(fila * alto)

    def trozo(tipo, cuerpo):
        return struct.pack(">I", len(cuerpo)) + tipo + cuerpo + struct.pack(">I", zlib.crc32(tipo + cuerpo))

    cabecera = struct.pack(">IIBBBBB", ancho, alto, 8, 6, 0, 0, 0)
    return b"\x89PNG\r\n\x1a\n" + trozo(b"IHDR", cabecera) + trozo(b"IDAT", datos) + trozo(b"IEND", b"")


class TestTexturas(unittest.TestCase):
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

if __name__ == "__main__":
    unittest.main()

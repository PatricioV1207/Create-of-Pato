import gzip
import struct
import tempfile
import unittest
from pathlib import Path

from revisar_mundo import revisar


# ---------- Pequeño escritor de NBT para las pruebas ----------

def _nombre(texto: str) -> bytes:
    b = texto.encode("utf-8")
    return len(b).to_bytes(2, "big") + b


def texto(nombre: str, valor: str) -> bytes:
    return b"\x08" + _nombre(nombre) + _nombre(valor)


def entero(nombre: str, valor: int) -> bytes:
    return b"\x03" + _nombre(nombre) + valor.to_bytes(4, "big", signed=True)


def dobles(nombre: str, valores: list[float]) -> bytes:
    return b"\x09" + _nombre(nombre) + b"\x06" + len(valores).to_bytes(4, "big") + b"".join(
        struct.pack(">d", v) for v in valores)


def compuesto(nombre: str, *hijos: bytes) -> bytes:
    return b"\x0a" + _nombre(nombre) + b"".join(hijos) + b"\x00"


def jugador(carpeta: Path, uuid: str, *etiquetas: bytes) -> None:
    datos = carpeta / "playerdata"
    datos.mkdir(exist_ok=True)
    cuerpo = [entero("DataVersion", 2975), dobles("Pos", [1.0, 64.0, 2.0])] + list(etiquetas)
    (datos / f"{uuid}.dat").write_bytes(gzip.compress(compuesto("", *cuerpo)))


class TestRevisarMundo(unittest.TestCase):
    def test_revisar_mundo_con_venus(self):
        with tempfile.TemporaryDirectory() as t:
            mundo = Path(t)
            region = mundo / "dimensions/ad_astra/venus/region"
            region.mkdir(parents=True)
            (region / "r.0.0.mca").write_bytes(b"x")
            jugador(mundo, "1111-aaaa", texto("Dimension", "ad_astra:venus"))
            jugador(mundo, "2222-bbbb", texto("Dimension", "minecraft:overworld"))
            r = revisar(mundo)
            self.assertEqual(r["regiones_venus"], ["r.0.0.mca"])
            self.assertEqual(r["jugadores_en_venus"], ["1111-aaaa"])

    def test_revisar_mundo_limpio(self):
        with tempfile.TemporaryDirectory() as t:
            r = revisar(Path(t))
            self.assertEqual(r, {"regiones_venus": [], "regiones_orbita": [], "jugadores_en_venus": [],
                                 "jugadores_en_orbita": [], "camas_en_venus": []})

    def test_jugador_en_la_orbita_antigua(self):
        """La órbita de Venus deja de ser la del Viejo Mundo: quien esté allí debe salir antes."""
        with tempfile.TemporaryDirectory() as t:
            mundo = Path(t)
            (mundo / "dimensions/ad_astra/venus_orbit/region").mkdir(parents=True)
            (mundo / "dimensions/ad_astra/venus_orbit/region/r.0.0.mca").write_bytes(b"x")
            jugador(mundo, "3333-cccc", texto("Dimension", "ad_astra:venus_orbit"))
            r = revisar(mundo)
            self.assertEqual(r["jugadores_en_venus"], [])
            self.assertEqual(r["jugadores_en_orbita"], ["3333-cccc"])
            self.assertEqual(r["regiones_orbita"], ["r.0.0.mca"])

    def test_cama_en_venus(self):
        """Quien tenga la cama en Venus reaparecería a 464 °C una y otra vez."""
        with tempfile.TemporaryDirectory() as t:
            mundo = Path(t)
            jugador(mundo, "4444-dddd", texto("Dimension", "minecraft:overworld"),
                    entero("SpawnX", 10), texto("SpawnDimension", "ad_astra:venus"))
            self.assertEqual(revisar(mundo)["camas_en_venus"], ["4444-dddd"])

    def test_solo_cuenta_la_raiz(self):
        """Un «Dimension» dentro de otro compuesto (p. ej. un objeto) no es la dimensión del jugador."""
        with tempfile.TemporaryDirectory() as t:
            mundo = Path(t)
            jugador(mundo, "5555-eeee",
                    compuesto("Objeto", texto("Dimension", "ad_astra:venus")),
                    texto("Dimension", "minecraft:the_nether"))
            r = revisar(mundo)
            self.assertEqual(r["jugadores_en_venus"], [])

    def test_archivo_roto_no_rompe(self):
        with tempfile.TemporaryDirectory() as t:
            mundo = Path(t)
            (mundo / "playerdata").mkdir()
            (mundo / "playerdata/6666-ffff.dat").write_bytes(gzip.compress(b"\x0a\x00\x00\x08\x00\x09Dimen"))
            (mundo / "playerdata/7777-0000.dat").write_bytes(b"no es gzip")
            self.assertEqual(revisar(mundo)["jugadores_en_venus"], [])


if __name__ == "__main__":
    unittest.main()

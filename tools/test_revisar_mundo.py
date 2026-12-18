import gzip
import tempfile
import unittest
from pathlib import Path

from revisar_mundo import revisar


class TestRevisarMundo(unittest.TestCase):
    def test_revisar_mundo_con_venus(self):
        with tempfile.TemporaryDirectory() as t:
            mundo = Path(t)
            region = mundo / "dimensions/ad_astra/venus/region"
            region.mkdir(parents=True)
            (region / "r.0.0.mca").write_bytes(b"x")
            jugadores = mundo / "playerdata"
            jugadores.mkdir()
            (jugadores / "1111-aaaa.dat").write_bytes(gzip.compress(b"\x08\x00\x09Dimension\x00\x0ead_astra:venus"))
            (jugadores / "2222-bbbb.dat").write_bytes(gzip.compress(b"\x08\x00\x09Dimension\x00\x13minecraft:overworld"))
            r = revisar(mundo)
            self.assertEqual(r["regiones_venus"], ["r.0.0.mca"])
            self.assertEqual(r["jugadores_en_venus"], ["1111-aaaa"])

    def test_revisar_mundo_limpio(self):
        with tempfile.TemporaryDirectory() as t:
            r = revisar(Path(t))
            self.assertEqual(r, {"regiones_venus": [], "jugadores_en_venus": []})


    def test_orbita_de_venus_no_cuenta(self):
        with tempfile.TemporaryDirectory() as t:
            jugadores = Path(t) / "playerdata"
            jugadores.mkdir()
            (jugadores / "3333-cccc.dat").write_bytes(gzip.compress(b"\x08\x00\x09Dimension\x00\x14ad_astra:venus_orbit"))
            self.assertEqual(revisar(Path(t))["jugadores_en_venus"], [])

if __name__ == "__main__":
    unittest.main()

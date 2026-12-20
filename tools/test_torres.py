"""Las torres pygro de Venus: guardias propios de Venus y cofres con botín de Venus, no de la Luna (19-12-2026)."""
import collections
import json
import re
import tempfile
import unittest
import zipfile
from pathlib import Path

import nbt
from rutas import INSTANCIA, REPO

TORRE = "overlay/kubejs/data/ad_astra/structures/venus_tower.nbt"
BOTIN = REPO / "overlay/kubejs/data/astralplus/loot_tables/chests/venus_tower.json"
WORLDGEN = REPO / "overlay/kubejs/startup_scripts/astralplus/worldgen.js"
ETIQUETAS = REPO / "overlay/kubejs/server_scripts/astralplus/etiquetas.js"


def _torre(ruta: Path) -> dict:
    return nbt.leer(ruta.read_bytes())


def _guardias(raiz: dict) -> list[dict]:
    return [e["nbt"][1] for e in raiz["entities"][1][1]]


def _cofres(raiz: dict) -> list[str]:
    return [b["nbt"][1]["LootTable"][1] for b in raiz["blocks"][1][1] if "nbt" in b and "LootTable" in b["nbt"][1]]


class TestNbt(unittest.TestCase):
    def test_ida_y_vuelta(self):
        raiz = {"a": (nbt.TEXTO, "pygro"), "b": (nbt.LISTA, (nbt.DOBLE, [1.5, -2.0])),
                "c": (nbt.COMPUESTO, {"d": (nbt.BYTE, -1), "e": (nbt.ENTEROS, [1, 2, 3])})}
        self.assertEqual(nbt.leer(nbt.escribir(raiz)), raiz)

    def test_mismos_datos_mismos_bytes(self):
        raiz = {"a": (nbt.LARGO, 7)}
        self.assertEqual(nbt.escribir(raiz), nbt.escribir(raiz))


@unittest.skipUnless((INSTANCIA / "mods").is_dir(), "hace falta la instancia original para leer la torre de Ad Astra")
class TestTorre(unittest.TestCase):
    def setUp(self):
        self.torre = _torre(REPO / TORRE)

    def test_cofres_con_botin_de_venus(self):
        """El pack les puso la tabla «minecraft:loot», la misma de los meteoritos de la Luna."""
        cofres = _cofres(self.torre)
        self.assertEqual(len(cofres), 5)
        self.assertEqual(set(cofres), {"astralplus:chests/venus_tower"})

    def test_guardias_de_venus(self):
        """Moglers y pygros solos también salen en Marte: la torre lleva brutos y moglers zombificados."""
        ids = collections.Counter(g["id"][1] for g in _guardias(self.torre))
        self.assertGreaterEqual(ids["ad_astra:pygro_brute"], 5)
        self.assertGreaterEqual(ids["ad_astra:zombified_mogler"], 3)
        self.assertGreaterEqual(ids["ad_astra:pygro"], 10, "sigue siendo una torre pygro")
        self.assertEqual(ids["ad_astra:mogler"], 0)

    def test_brutos_armados_y_con_su_vida(self):
        """Un bruto con los datos de un pygro tendría 16 de vida y 5 de daño: se quitan para que use los suyos."""
        for g in _guardias(self.torre):
            if g["id"][1] in ("ad_astra:pygro_brute", "ad_astra:zombified_mogler"):
                self.assertNotIn("Health", g)
                self.assertNotIn("Attributes", g)
            if g["id"][1] == "ad_astra:pygro_brute":
                self.assertEqual(g["HandItems"][1][1][0]["id"][1], "minecraft:golden_axe")

    def test_torre_al_dia(self):
        """La torre del overlay es la que sale de la del mod con torres.py (nadie olvidó regenerar)."""
        import torres
        with tempfile.TemporaryDirectory() as t:
            torres.generar(INSTANCIA, Path(t))
            self.assertEqual((Path(t) / TORRE).read_bytes(), (REPO / TORRE).read_bytes())

    def test_resto_de_la_torre_intacto(self):
        """Solo cambian guardias y cofres: los bloques y su posición son los del mod."""
        jar = next((INSTANCIA / "mods").glob("ad_astra-fabric-*.jar"))
        original = nbt.leer(zipfile.ZipFile(jar).read("data/ad_astra/structures/venus_tower.nbt"))
        for clave in ("size", "palette", "DataVersion"):
            self.assertEqual(self.torre[clave], original[clave])
        posiciones = lambda r: [b["pos"] for b in r["blocks"][1][1]]
        self.assertEqual(posiciones(self.torre), posiciones(original))
        self.assertEqual(len(_guardias(self.torre)), len(_guardias(original)))


class TestBotinDeLaTorre(unittest.TestCase):
    def setUp(self):
        self.tabla = json.loads(BOTIN.read_text(encoding="utf-8"))
        self.objetos = [e["name"] for p in self.tabla["pools"] for e in p["entries"]]

    def test_botin_de_venus(self):
        self.assertEqual(self.tabla["type"], "minecraft:chest")
        self.assertGreaterEqual(len(set(self.objetos)), 12)
        for de_venus in ("astralplus:raw_calvar", "ad_astra:raw_calorite", "ad_astra:venus_sand"):
            self.assertIn(de_venus, self.objetos)
        de_la_luna = [o for o in self.objetos if "moon" in o or "desh" in o or "silver" in o]
        self.assertEqual(de_la_luna, [])


class TestBichosDeVenus(unittest.TestCase):
    def test_bichos_nuevos_solo_en_venus(self):
        """Solo en las tierras baldías de Venus: el pack usa los páramos infernales de Venus también en Marte."""
        js = WORLDGEN.read_text(encoding="utf-8")
        bloques = re.findall(r"addSpawn\(\(spawn\) => \{(.*?)\}\);", js, re.S)
        bichos = {re.search(r'spawn\.entity = "([^"]+)"', b).group(1) for b in bloques}
        self.assertEqual(bichos, {"ad_astra:zombified_mogler", "minecraft:magma_cube"})
        for b in bloques:
            self.assertIn('spawn.biomes = ["ad_astra:venus_wastelands"]', b)

    def test_cubos_de_magma_aguantan_la_lluvia_acida(self):
        """La lluvia ácida de Ad Astra daña a todo bicho que no esté en ad_astra:entities/fire_immune."""
        js = ETIQUETAS.read_text(encoding="utf-8")
        self.assertRegex(js, r'"ad_astra:entities/fire_immune",\s*\[[^\]]*"minecraft:magma_cube"')


if __name__ == "__main__":
    unittest.main()

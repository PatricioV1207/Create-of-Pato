"""El generador de misiones, con un capítulo de mentira (las misiones de Wakanda aún no están escritas)."""
import copy
import json
import tempfile
import unittest
from pathlib import Path

from misiones import CAPITULOS, ENTRADA_DEP, ids_del_pack, generar
from rutas import INSTANCIA
from snbt import parse

CAPITULO = "overlay/config/ftbquests/quests/chapters/7.snbt"
TABLA = "overlay/config/ftbquests/quests/reward_tables/chapter_7.snbt"
LANG = "overlay/kubejs/assets/astralplus_misiones/lang"
AUTOPRUEBA = "dev/kubejs/server_scripts/astralplus_dev/95_misiones.js"


def _textos(nombre: str) -> dict:
    return {i: {"title": f"{nombre} {i}", "subtitle": "s", "description": ["uno", "dos"]} for i in ("en", "es")}


def _mision(clave: str, depende_de: list, **mas) -> dict:
    return {"clave": clave, "x": 1, "y": 2, "icono": "minecraft:stone", "depende_de": depende_de,
            "tareas": [{"item": "minecraft:dirt", "cantidad": 4}], "textos": _textos(clave), **mas}


FUENTE = {
    "capitulo": {"titulo": {"en": "Chapter", "es": "Capítulo"}, "icono": "minecraft:diamond"},
    "tabla_botin": {"titulo": {"en": "Loot", "es": "Botín"}, "icono": "minecraft:chest",
                    "caja": {"id": "chapter_7", "nombre": "Caja", "color": 1},
                    "premios": [{"item": "minecraft:apple", "cantidad": 2, "peso": 5}]},
    "misiones": [
        _mision("inicio", [ENTRADA_DEP], recompensas=[{"xp": 10}, {"botin": True}]),
        _mision("liquido", ["inicio"], tareas=[{"fluido": "minecraft:water", "cubo": "minecraft:water_bucket",
                                                "nombre": {"en": "Water", "es": "agua"}}]),
        _mision("extra", ["inicio"], opcional=True, recompensas=[{"botin": "capitulo_5_6"}]),
    ],
}


@unittest.skipUnless((INSTANCIA / "config/ftbquests").is_dir(), "hace falta la instancia original")
class TestMisiones(unittest.TestCase):
    def setUp(self):
        carpeta = tempfile.TemporaryDirectory()
        self.addCleanup(carpeta.cleanup)
        self.t = Path(carpeta.name)

    def _generar(self, fuente: dict = FUENTE) -> Path:
        (self.t / "fuente.json").write_text(json.dumps(fuente), encoding="utf-8")
        generar(self.t / "fuente.json", self.t / "ids.json", INSTANCIA, self.t / "salida")
        return self.t / "salida"

    def _ids(self) -> dict:
        return json.loads((self.t / "ids.json").read_text(encoding="utf-8"))

    def test_solo_queda_el_capitulo_7(self):
        self.assertEqual(list(CAPITULOS), [7])

    def test_capitulo(self):
        salida = self._generar()
        ids, datos = self._ids(), (salida / CAPITULO).read_bytes()
        self.assertNotIn(b"\n", datos.replace(b"\r\n", b""), "FTB Quests usa CRLF")
        inicio, liquido, extra = parse(datos.decode("utf-8"))["quests"]
        self.assertEqual(inicio["dependencies"], [ENTRADA_DEP])
        self.assertEqual(liquido["dependencies"], [ids["inicio"]])
        self.assertEqual(liquido["min_required_tasks"], "1")   # celda o cubo: basta con una
        self.assertEqual(len(liquido["tasks"]), 2)
        self.assertEqual(extra["optional"], "true")
        self.assertIn("minecraft:apple", (salida / TABLA).read_text(encoding="utf-8"))
        self.assertIn('"minecraft:dirt"', (salida / AUTOPRUEBA).read_text(encoding="utf-8"))

    def test_textos_en_los_dos_idiomas(self):
        salida = self._generar()
        en, es = (json.loads((salida / f"{LANG}/{i}.json").read_text(encoding="utf-8")) for i in ("en_us", "es_es"))
        self.assertEqual(set(en), set(es))
        self.assertEqual(es["ftbquests.chapter.7.quests0.title"], "inicio es")

    def test_ids_estables_al_reordenar_y_sin_choques(self):
        self._generar()
        antes = self._ids()
        otra = copy.deepcopy(FUENTE)
        otra["misiones"][1:] = reversed(otra["misiones"][1:])
        self._generar(otra)
        self.assertEqual(antes, self._ids())
        self.assertFalse(set(antes.values()) & ids_del_pack(INSTANCIA))

    def test_avisa_si_depende_de_algo_que_no_existe(self):
        mala = copy.deepcopy(FUENTE)
        mala["misiones"][1]["depende_de"] = ["no_existe"]
        with self.assertRaises(ValueError):
            self._generar(mala)


if __name__ == "__main__":
    unittest.main()

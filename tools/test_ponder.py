"""Escenas de Ponder (la tecla W) de las 6 máquinas del capítulo 7.

Patricio, 19-12-2026: al pulsar W sobre una máquina salía «Specified Ponder override
"astralplus:plasma_forge_dummy" is not registered». El pack abre, para cada máquina, la escena registrada
en su bloque <máquina>_dummy (kubejs/client_scripts/ponder.js), y las nuestras no tenían ninguna.
Tampoco el Gas Mixer del pack, que el capítulo usa para el tritio.
"""
import json
import re
import shutil
import tempfile
import unittest
from pathlib import Path

import nbt
import ponder
from rutas import REPO

MAQUINAS = sorted(p.stem for p in (REPO / "overlay/kubejs/data/astralplus/machines").glob("*.json"))
CON_ESCENA = sorted(MAQUINAS + ["gas_mixer"])
BLOQUES = {m: f"astralplus:{m}_dummy" for m in MAQUINAS} | {"gas_mixer": "createastral:gas_mixer_dummy"}
HAY_NODE = shutil.which("node") is not None


def _bloques(raiz: dict) -> dict[tuple, tuple]:
    """Posición → (bloque, propiedades) de una plantilla de estructura."""
    paleta = raiz["palette"][1][1]
    salida = {}
    for b in raiz["blocks"][1][1]:
        estado = paleta[b["state"][1]]
        props = {k: v[1] for k, v in estado.get("Properties", (nbt.COMPUESTO, {}))[1].items()}
        salida[tuple(b["pos"][1][1])] = (estado["Name"][1], props)
    return salida


class TestPlantilla(unittest.TestCase):
    """Cómo se pasa un patrón de Custom Machinery a una plantilla de Ponder."""

    def setUp(self):
        # Una capa; la fila de atrás es «ab» y la de delante «cm» (el controlador mira al frente)
        self.estructura = {"pattern": [["ab", "cm"]], "keys": {"a": "x:a", "b": "x:b", "c": "x:c"}}
        self.raiz = ponder.plantilla("forja", self.estructura)
        self.bloques = _bloques(self.raiz)

    def test_tamano_con_borde_y_suelo(self):
        self.assertEqual(self.raiz["size"][1][1], [4, 2, 4])
        self.assertEqual(self.raiz["DataVersion"][1], 2975)

    def test_suelo_entero(self):
        suelo = [p for p in self.bloques if p[1] == 0]
        self.assertEqual(len(suelo), 16)

    def test_girada_para_que_el_frente_mire_al_norte(self):
        """Las escenas del pack ponen el controlador en el lado norte, mirando al norte: el frente se ve."""
        self.assertEqual(self.bloques[(1, 1, 1)], ("astralplus:forja_dummy", {}))
        self.assertEqual(self.bloques[(2, 1, 1)][0], "x:c")
        self.assertEqual(self.bloques[(1, 1, 2)][0], "x:b")
        self.assertEqual(self.bloques[(2, 1, 2)][0], "x:a")

    def test_sin_aire(self):
        self.assertEqual(len(self.bloques), 16 + 4)

    def test_barrotes_conectados(self):
        raiz = ponder.plantilla("t", {"pattern": [["bbb", "bcb", "bmb"]], "keys": {"b": "minecraft:iron_bars", "c": "x:c"}})
        bloques = _bloques(raiz)
        # El barrote de la esquina del fondo (en la plantilla, sur-este) toca a dos barrotes
        nombre, props = bloques[(1, 1, 3)]
        self.assertEqual(nombre, "minecraft:iron_bars")
        self.assertEqual((props["north"], props["east"], props["south"], props["west"]), ("true", "true", "false", "false"))


class TestEscenas(unittest.TestCase):
    def setUp(self):
        self.js = ponder.ESCENAS.read_text(encoding="utf-8")
        self.datos = json.loads(re.search(r"const ESCENAS = (\[.*?\]);\n", self.js, re.S).group(1))

    def test_cada_maquina_tiene_escena(self):
        self.assertEqual(sorted(e["maquina"] for e in self.datos), CON_ESCENA)
        self.assertIn("event\n        .create(e.bloque)", self.js)
        for e in self.datos:
            self.assertEqual(e["bloque"], BLOQUES[e["maquina"]])
        for m in CON_ESCENA:
            self.assertTrue((ponder.PLANTILLAS / f"{m}.nbt").is_file(), m)

    def test_mezclador_con_eje_que_gira(self):
        """El Gas Mixer gira en el eje vertical (Custom Machinery Create): el eje va debajo del controlador."""
        mezclador = next(e for e in self.datos if e["maquina"] == "gas_mixer")
        bloques = _bloques(nbt.leer((ponder.PLANTILLAS / "gas_mixer.nbt").read_bytes()))
        controlador = next(p for p, (nombre, _) in bloques.items() if nombre == "createastral:gas_mixer_dummy")
        debajo = (controlador[0], controlador[1] - 1, controlador[2])
        self.assertEqual(bloques[debajo], ("create:shaft", {"axis": "y", "waterlogged": "false"}))
        self.assertEqual(mezclador["giran"], [list(debajo)])
        self.assertIn("scene.world.setKineticSpeed(", self.js)

    def test_textos_en_los_dos_idiomas(self):
        idiomas = {i: json.loads((ponder.IDIOMAS / f"{i}.json").read_text(encoding="utf-8")) for i in ("en_us", "es_es")}
        for e in self.datos:
            claves = [f"kubejs.ponder.astralplus_{e['maquina']}.header"]
            claves += [f"kubejs.ponder.astralplus_{e['maquina']}.text_{n}" for n in range(1, len(e["textos"]) + 1)]
            for clave in claves:
                self.assertTrue(idiomas["en_us"].get(clave), clave)
                self.assertTrue(idiomas["es_es"].get(clave), clave)
                self.assertNotEqual(idiomas["en_us"][clave], idiomas["es_es"][clave], clave)
            self.assertEqual(idiomas["en_us"][claves[0]], e["titulo"])
            self.assertEqual([idiomas["en_us"][c] for c in claves[1:]], [t["texto"] for t in e["textos"]])

    def test_cada_texto_senala_bloques_de_la_escena(self):
        for e in self.datos:
            bloques = _bloques(nbt.leer((ponder.PLANTILLAS / f"{e['maquina']}.nbt").read_bytes()))
            for t in e["textos"]:
                self.assertTrue(t["marcar"])
                for pos in t["marcar"]:
                    self.assertIn(tuple(pos), bloques, e["maquina"])


@unittest.skipUnless(HAY_NODE, "hace falta Node.js para leer las estructuras de las recetas")
class TestIgualQueLasRecetas(unittest.TestCase):
    def test_seis_maquinas_con_estructura(self):
        estructuras = ponder.estructuras()
        self.assertEqual(sorted(estructuras), sorted([f"astralplus:{m}" for m in MAQUINAS] + ["createastral:gas_mixer"]))
        self.assertIsNone(estructuras["astralplus:atmospheric_fractionator"])
        self.assertEqual(sum(1 for e in estructuras.values() if e), 6)

    def test_al_dia(self):
        """Lo generado coincide con lo guardado: una receta y su escena no se separan."""
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            for archivo in ponder.generar(tmp):
                rel = archivo.relative_to(tmp)
                self.assertEqual(archivo.read_bytes(), (REPO / rel).read_bytes(), rel)


if __name__ == "__main__":
    unittest.main()

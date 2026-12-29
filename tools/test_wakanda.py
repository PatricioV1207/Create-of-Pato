"""La mena de minerales impuros y el Taladro Subatómico (mod_wakanda/): lo que dice el documento del grupo."""
import collections
import json
import re
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent / "wakanda"))
import objetos  # noqa: E402

A = objetos.FUENTE / "recursos/assets/astralplus_wakanda"
D = objetos.FUENTE / "recursos/data"
DIBUJOS = objetos.rutas.REPO / "docs/planes/capitulo-7-wakanda/taladro"


def lee(f):
    return json.loads(Path(f).read_text(encoding="utf-8"))


def java(n):
    return (objetos.FUENTE / f"src/astralplus/wakanda/{n}.java").read_text(encoding="utf-8")


class TestWakanda(unittest.TestCase):
    def test_crafteo_del_taladro_incompleto(self):
        """La tabla del documento: 15 objetos en 7 × 3, con el mango a la izquierda."""
        r = lee(D / "astralplus_wakanda/recipes/incomplete_subatomic_drill.json")
        self.assertEqual((r["type"], r["result"]), ("create:mechanical_crafting", {"item": "astralplus_wakanda:incomplete_subatomic_drill", "count": 1}))
        self.assertEqual(r["pattern"], ["C YBY  ", "HCISUUU", "C YBY  "])
        n = collections.Counter("".join(r["pattern"]).replace(" ", ""))
        self.assertEqual({r["key"][k]["item"]: v for k, v in n.items()}, {
            "ad_astra:calorite_block": 3, "yttr:yttrium_block": 4, "yttr:bedrock_shard": 2, "create:brass_hand": 1,
            "techreborn:industrial_circuit": 1, "astraladditions:fragile_item_2": 1, "createastral:subatomic_ingot": 3})

    def test_montaje_del_taladro(self):
        """Fragmento de bedrock, estrella del Nether y lingote de itrio, en ese orden y tres veces."""
        r = lee(D / "astralplus_wakanda/recipes/subatomic_drill.json")
        paso = {"item": "astralplus_wakanda:subatomic_drill_in_process"}
        self.assertEqual((r["type"], r["loops"], r["transitionalItem"]), ("create:sequenced_assembly", 3, paso))
        self.assertEqual(r["ingredient"], {"item": "astralplus_wakanda:incomplete_subatomic_drill"})
        self.assertEqual(r["results"], [{"item": "astralplus_wakanda:subatomic_drill"}])
        self.assertEqual([(s["type"], s["ingredients"], s["results"]) for s in r["sequence"]], [
            ("create:deploying", [paso, {"item": q}], [paso]) for q in ("yttr:bedrock_shard", "minecraft:nether_star", "yttr:yttrium_ingot")])

    def test_pepitas_de_bedrock(self):
        r = lee(D / "astralplus_wakanda/recipes/bedrock_shard.json")
        self.assertEqual((r["ingredients"], r["result"]), ([{"item": "astralplus_wakanda:bedrock_nugget"}] * 9, {"item": "yttr:bedrock_shard", "count": 1}))

    def test_la_mena_no_suelta_nada_sola(self):
        """El mineral lo da el programa, solo a un jugador con el taladro. Así no sale con otra herramienta ni con máquinas."""
        self.assertNotIn("pools", lee(D / "astralplus_wakanda/loot_tables/blocks/impure_ore.json"))

    def test_numeros_del_documento(self):
        """100 usos: 10 menas o 100 bloques. 20 segundos por mena y 5 pepitas por bedrock."""
        n = {k: int(v) for k, v in re.findall(r"int (\w+) = (\d+)", java("Taladro"))}
        self.assertEqual((n["USOS"], n["POR_MENA"], n["TICKS_MENA"], n["PEPITAS"]), (100, 10, 400, 5))

    def test_dibujos_del_documento(self):
        """Los taladros, iguales a los del documento. El completo va en dos partes, porque solo brilla la punta."""
        with Image.open(A / "textures/item/subatomic_drill_body.png") as c, Image.open(A / "textures/item/subatomic_drill_tip.png") as p, Image.open(DIBUJOS / "taladro_completo.png") as t:
            self.assertEqual(c.size, (128, 128))
            junto = Image.alpha_composite(c.convert("RGBA"), p.convert("RGBA"))
            self.assertEqual(junto.tobytes(), t.convert("RGBA").tobytes())
            self.assertFalse([1 for a, b in zip(c.getchannel("A").getdata(), p.getchannel("A").getdata()) if a and b], "las dos partes no se pisan")
        self.assertEqual((A / "textures/item/incomplete_subatomic_drill.png").read_bytes(), (DIBUJOS / "taladro_incompleto.png").read_bytes())

    def test_modelo_en_la_mano(self):
        """El modelo 3D cumple los límites de Minecraft, y la punta va aparte y centrada, para poder girar."""
        for f in A.glob("models/item/*3d*.json"):
            for e in lee(f)["elements"]:
                self.assertTrue(all(-16 <= q <= 32 for q in (*e["from"], *e["to"])), f.name)
                self.assertTrue(all(a < b for a, b in zip(e["from"], e["to"])), f"{f.name}: {e}")
                self.assertIn(e.get("rotation", {"angle": 0})["angle"], (-45, -22.5, 0, 22.5, 45))
                self.assertTrue(all(0 <= u <= 16 for c in e["faces"].values() for u in c["uv"]))
                if "tip" in f.name:
                    self.assertAlmostEqual(e["from"][0] + e["to"][0], 16, 2)
                    self.assertAlmostEqual(e["from"][1] + e["to"][1], 16, 2)
        for n in ("subatomic_drill", "incomplete_subatomic_drill"):
            m = lee(A / f"models/item/{n}.json")
            self.assertEqual(m["parent"], "minecraft:builtin/entity")
            self.assertNotIn("gui", m["display"], "el inventario no cambia")
        self.assertEqual(len(re.findall(r'm\("', java("cliente/TaladroDibujo"))), 7)
        for n in re.findall(r'm\("(\w+)"\)', java("cliente/TaladroDibujo")):
            self.assertTrue((A / f"models/item/{n}.json").exists(), n)

    def test_al_minar_solo_gira(self):
        """Patricio, 28-12-2026: al minar no tiembla ni empuja, solo gira la punta; y casi sin pausa entre bloques."""
        d = java("cliente/TaladroDibujo")
        self.assertNotIn(".016 * fuerza", d)
        self.assertNotIn("-.12 * fuerza", d)
        self.assertIn("field_3716 = 1;", java("mixin/RitmoMixin"))

    def test_modelos_texturas_y_textos(self):
        es, en = lee(A / "lang/es_es.json"), lee(A / "lang/en_us.json")
        self.assertEqual(set(es), set(en))
        for f in (A / "models").rglob("*.json"):
            for t in lee(f).get("textures", {}).values():
                if t.startswith("astralplus_wakanda:"):
                    self.assertTrue((A / f"textures/{t.split(':')[1]}.png").exists(), f"{f.name}: {t}")
        for n in ("incomplete_subatomic_drill", "subatomic_drill", "subatomic_drill_in_process", "bedrock_nugget"):
            self.assertIn(f"item.astralplus_wakanda.{n}", es)
            self.assertTrue((A / f"models/item/{n}.json").exists(), n)
        self.assertIn("block.astralplus_wakanda.impure_ore", es)
        usados = set(re.findall(r'"((?:tooltip)\.astralplus_wakanda\.[\w.]+)"', java("Taladro") + java("TaladroIncompleto") + java("Mena")))
        self.assertTrue(usados and usados <= set(es), usados - set(es))

    def test_el_palacio_del_guardian_resiste(self):
        """El taladro rompe cualquier bloque, menos el sello del tesoro del guardián."""
        v = lee(D / "astralplus_wakanda/tags/blocks/drill_immune.json")["values"]
        self.assertEqual(v, [{"id": f"astralplus_jefe:{n}", "required": False} for n in ("throne_seal", "sealed_bricks")])

    def test_compila(self):
        with tempfile.TemporaryDirectory() as t:
            jar = objetos.compilar(Path(t) / "x.jar")
            with zipfile.ZipFile(jar) as z:
                n = z.namelist()
                self.assertIn("astralplus/wakanda/WakandaMod.class", n)
                mix = json.loads(z.read("astralplus_wakanda.mixins.json"))
                for m in (*mix["mixins"], *mix["client"]):
                    self.assertIn(f"astralplus/wakanda/mixin/{m}.class", n)


if __name__ == "__main__":
    unittest.main()

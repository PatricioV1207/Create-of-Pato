"""Las piezas de la Refinería de Vibranium: modelos válidos para Minecraft, estados completos y mod que compila."""
import json
import re
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent / "refineria"))
import piezas  # noqa: E402
import mod_rei  # noqa: E402

A = piezas.FUENTE / "recursos/assets/astralplus_refineria"
D = piezas.FUENTE / "recursos/data"


def lee(f):
    return json.loads(Path(f).read_text(encoding="utf-8"))


class TestPiezas(unittest.TestCase):
    def test_modelos_dentro_de_los_limites(self):
        """Minecraft solo admite cajas entre -16 y 32 y giros de 22,5 en 22,5 hasta 45 grados."""
        for f in (A / "models").rglob("*.json"):
            for e in lee(f).get("elements", []):
                for q in (*e["from"], *e["to"]):
                    self.assertTrue(-16 <= q <= 32, f"{f.name}: {q}")
                self.assertTrue(all(a < b for a, b in zip(e["from"], e["to"])), f.name)
                if "rotation" in e:
                    self.assertIn(e["rotation"]["angle"], (-45, -22.5, 0, 22.5, 45))
                for c in e["faces"].values():
                    self.assertTrue(all(0 <= u <= 16 for u in c["uv"]), f"{f.name}: {c['uv']}")

    def test_las_ocho_piezas_del_plano(self):
        """Los tamaños del plano aprobado: 38 piezas que llenan 10 × 5 × 3 sin chocar."""
        self.assertEqual({n: p["mide"] for n, p in piezas.PIEZAS.items()}, {
            "base_plate": (1, 1, 1), "port": (2, 1, 1), "control_desk": (1, 1, 1), "support": (2, 1, 1), "tank": (2, 1, 1),
            "core_chamber": (2, 3, 3), "drum_section": (2, 3, 3), "end_cap": (1, 3, 3)})

    def test_un_estado_por_lado_y_celda(self):
        for n, p in piezas.PIEZAS.items():
            v = lee(A / f"blockstates/{n}.json")["variants"]
            largo, alto, fondo = p["mide"]
            celdas = largo * alto * fondo
            self.assertEqual(len(v), {"base_plate": 1, "control_desk": 16}.get(n, 4 * celdas), n)
            dibujadas = [k for k, x in v.items() if x["model"].endswith("/" + n)]
            self.assertEqual(len(dibujadas), 1 if n == "base_plate" else 4, "solo una celda dibuja la pieza entera")  # y el pupitre, además, con cada tarjeta

    def test_el_ducto_no_lleva_un_color_fijo(self):
        """El color lo pone el juego con el líquido que hay de verdad (AroDibujo.java). El tinte normal de los bloques no
        vale: Sodium lo mezcla con el de los bloques vecinos y salía a medias."""
        m = lee(A / "models/block/port.json")
        self.assertFalse([1 for e in m["elements"] for c in e["faces"].values() if "tintindex" in c])
        with Image.open(A / "textures/block/ducto_aro.png") as aro, Image.open(A / "textures/block/ducto.png") as metal:
            aro, metal = aro.convert("RGBA"), metal.convert("RGBA")
        zona = [(x, y) for x in range(16) for y in range(16) if aro.getpixel((x, y))[3]]
        self.assertGreater(len(zona), 60)
        self.assertTrue(all(len(set(aro.getpixel(q)[:3])) == 1 for q in zona), "el aro que se tiñe es gris")
        self.assertTrue(all(max(metal.getpixel(q)[:3]) - min(metal.getpixel(q)[:3]) < 60 for q in zona), "sin líquido es metal")

    def test_texturas_y_textos(self):
        for f in (A / "models").rglob("*.json"):
            for t in lee(f).get("textures", {}).values():
                if t.startswith("astralplus_refineria:"):
                    with Image.open(A / f"textures/{t.split(':')[1]}.png") as im:
                        if not (A / f"textures/{t.split(':')[1]}.png.mcmeta").is_file():  # las animadas llevan un fotograma debajo de otro
                            self.assertEqual(im.width, im.height)
                        self.assertIn(im.width, (16, 32, 64), "potencia de 2 para que Minecraft la reduzca bien")
        en, es = (lee(A / f"lang/{i}.json") for i in ("en_us", "es_es"))
        self.assertEqual(set(en), set(es))
        self.assertLessEqual({f"block.astralplus_refineria.{n}" for n in (*piezas.PIEZAS, *piezas.LIQUIDOS)} | {f"item.astralplus_refineria.{n}" for n in piezas.OBJETOS}, set(en))

    def test_ninguna_textura_estirada(self):
        """Todas las caras van a 16 píxeles por bloque: si una se estira, se ve borrosa al lado de las demás."""
        for n in piezas.PIEZAS:
            m = lee(A / f"models/block/{n}.json")
            for e in m["elements"]:
                mide = [b - a for a, b in zip(e["from"], e["to"])]
                for cara, c in e["faces"].items():
                    with Image.open(A / f"textures/{m['textures'][c['texture'][1:]].split(':')[1]}.png") as im:
                        px = im.width / 16
                    u, v = abs(c["uv"][2] - c["uv"][0]) * px, abs(c["uv"][3] - c["uv"][1]) * px
                    if c.get("rotation"):
                        u, v = v, u
                    ancho, alto = {"up": (0, 2), "down": (0, 2), "north": (0, 1), "south": (0, 1), "east": (2, 1), "west": (2, 1)}[cara]
                    for t, k in ((u, mide[ancho]), (v, mide[alto])):
                        self.assertLess(abs(t - k), 1.7, f"{n} {cara}: {t} píxeles en {k}")

    def test_el_liquido_no_va_pintado(self):
        """El color y la cantidad salen del líquido real: el modelo del depósito va vacío."""
        m = lee(A / "models/block/tank.json")
        self.assertFalse([t for t in m["textures"].values() if "liquid" in t])
        self.assertFalse(list(A.rglob("liquido*.png")))

    def test_cada_pieza_suelta_un_objeto(self):
        for n in piezas.PIEZAS:
            t = lee(D / f"astralplus_refineria/loot_tables/blocks/{n}.json")
            self.assertEqual(t["pools"][0]["entries"][0]["name"], f"astralplus_refineria:{n}")


    def test_crafteos_gastan_la_lista_del_grupo(self):
        """Para las 38 piezas hace falta justo la lista del documento, y no sobra ninguna."""
        hay = {"base_plate": 24, "port": 3, "control_desk": 1, "support": 1, "tank": 3, "core_chamber": 1, "drum_section": 3, "end_cap": 2}
        gasto = {}
        for n, faltan in hay.items():
            r = lee(D / f"astralplus_refineria/recipes/{n}.json")
            self.assertEqual((r["type"], r["result"]["item"]), ("create:mechanical_crafting", f"astralplus_refineria:{n}"))
            self.assertEqual([len(f) for f in r["pattern"]], [3, 3, 3], n)
            letras = "".join(r["pattern"]).replace(" ", "")
            self.assertEqual(set(letras), set(r["key"]), n)
            veces, sobran = divmod(faltan, r["result"].get("count", 1))
            self.assertEqual(sobran, 0, n)
            for c in letras:
                o = r["key"][c]["item"]
                gasto[o] = gasto.get(o, 0) + veces
        self.assertEqual(gasto, {"astralplus_refineria:subatomic_block": 13, "dbe:computer_terminal_steel": 1, "techreborn:industrial_circuit": 2,
                                 "techreborn:quantum_tank_unit": 3, "createendertransmission:chunk_loader": 1, "create:fluid_tank": 2,
                                 "dbe:purple_gilded_boiler": 1, "ad_astra:calorite_plate": 49, "create:framed_glass": 16})

    def test_las_mejoras_son_los_dibujos_del_documento(self):
        """Patricio (28-12-2026): iguales a los del documento. Son de 30×27 cuadros, así que van en 32×32 y sin tocar."""
        for n in (1, 2, 3):
            with Image.open(A / f"textures/item/upgrade_tier_{n}.png") as im, Image.open(piezas.pintar.BOCETOS.parent.parent / f"mejoras/tarjeta_{n}.png") as copia:
                self.assertEqual((im.size, im.getchannel("A").getbbox()), ((32, 32), (1, 2, 31, 29)))
                self.assertEqual(im.convert("RGBA").tobytes(), copia.convert("RGBA").tobytes())

    def test_crafteos_de_las_mejoras(self):
        """Las fotos del documento: esquinas, arriba y abajo, lados y centro. La celda tiene que llevar criocombustible."""
        celda = {"type": "forge:nbt", "item": "techreborn:cell", "nbt": {"fluid": "ad_astra:cryo_fuel"}}
        fotos = {1: ("ad_astra:calorite_plate", "yttr:yttrium_ingot", "astralsignals:polyvinyl_sheet", celda),
                 2: ("yttr:armor_plating", "yttr:haemopal", "astralsignals:shimmer_polyvinyl_sheet", "yttr:promethium_glob"),
                 3: ("techreborn:data_storage_chip", "ae2:singularity", "astralsignals:yttric_polyvinyl_sheet", "createastral:astral_singularity")}
        for nivel, foto in fotos.items():
            r = lee(D / f"astralplus_refineria/recipes/upgrade_tier_{nivel}.json")
            self.assertEqual((r["type"], r["result"]), ("create:mechanical_crafting", {"item": f"astralplus_refineria:upgrade_tier_{nivel}", "count": 1}))
            e, v, l, c = (o if isinstance(o, dict) else {"item": o} for o in foto)
            self.assertEqual([[r["key"][x] for x in f] for f in r["pattern"]], [[e, v, e], [l, c, l], [e, v, e]], nivel)

    def test_bloque_subatomico(self):
        """Se hace con 4 lingotes y se puede deshacer sin ganar ni perder ninguno."""
        r, v = (lee(D / f"astralplus_refineria/recipes/{n}.json") for n in ("subatomic_block", "subatomic_ingot_from_block"))
        self.assertEqual((r["pattern"], r["key"], r["result"]["item"]), (["II", "II"], {"I": {"item": "createastral:subatomic_ingot"}}, "astralplus_refineria:subatomic_block"))
        self.assertEqual((v["ingredients"], v["result"]), ([{"item": "astralplus_refineria:subatomic_block"}], {"item": "createastral:subatomic_ingot", "count": 4}))
        for t in lee(A / "models/block/subatomic_block.json")["textures"].values():
            with Image.open(A / f"textures/{t.split(':')[1]}.png") as im:
                self.assertEqual(im.size, (16, 16))
        self.assertTrue((A / "blockstates/subatomic_block.json").is_file())
        self.assertEqual(lee(D / "astralplus_refineria/loot_tables/blocks/subatomic_block.json")["pools"][0]["entries"][0]["name"], "astralplus_refineria:subatomic_block")
        self.assertIn("block.astralplus_refineria.subatomic_block", lee(A / "lang/es_es.json"))
        self.assertIn("astralplus_refineria:subatomic_block", lee(D / "minecraft/tags/blocks/mineable/pickaxe.json")["values"])

@unittest.skipUnless(mod_rei.se_puede_compilar(), "hace falta un JDK 17 y el perfil del pack")
class TestJar(unittest.TestCase):
    def test_lo_que_sale_de_cada_mineral(self):
        """Las probabilidades del documento del grupo, medidas tirando los dados 200 000 veces por nivel."""
        prueba = """package astralplus.refineria;
            public class Dados { public static void main(String[] a) {
                java.util.Random r = new java.util.Random(7); int n = 200000;
                for (int nivel = 0; nivel < 4; nivel++) {
                    double[] m = new double[3]; int doblesV = 0, triplesV = 0, alMenosDos = 0, pasados = 0;
                    for (int i = 0; i < n; i++) { int[] t = Reparto.tira(nivel, r); int d = 0;
                        for (int j = 0; j < 3; j++) { m[j] += t[j]; if (t[j] > 1) d++; if (t[j] > Reparto.MAXIMO[nivel][j]) pasados++; }
                        if (t[2] == 2) doblesV++; if (t[2] == 3) triplesV++; if (d >= 2 && t[2] > 1) alMenosDos++; }
                    System.out.printf(java.util.Locale.ROOT, "%f %f %f %f %f %f %d %f %d%n", m[0] / n, m[1] / n, m[2] / n, doblesV / (double) n, triplesV / (double) n, alMenosDos / (double) n, pasados, Reparto.TOTAL / (double) Reparto.PASO[nivel], Reparto.RACION);
                } } }"""
        with tempfile.TemporaryDirectory() as t:
            (Path(t) / "Dados.java").write_text(prueba, encoding="utf-8")
            piezas._jefe.corre(mod_rei.javac(), "-d", t, piezas.FUENTE / "src/astralplus/refineria/Reparto.java", Path(t) / "Dados.java")
            r = subprocess.run([str(piezas._jefe.programa("java")), "-cp", t, "astralplus.refineria.Dados"], capture_output=True, text=True, check=True)
        n = [[float(x) for x in f.split()] for f in r.stdout.splitlines()]
        self.assertEqual([f[6] for f in n], [0, 0, 0, 0], "ninguna tirada pasa del máximo que se reserva en los depósitos")
        self.assertEqual([f[7] for f in n], [2400, 1600, 1200, 600], "2 minutos, y 1,5, 2 y 4 veces más rápido")
        self.assertEqual([f[8] for f in n], [3000] * 4, "3 pepitas de cada líquido")
        self.assertEqual(n[0][:3], [1, 1, 1])
        self.assertEqual(n[1][:2], [1, 1])
        self.assertAlmostEqual(n[1][3], .25, delta=.01)
        self.assertAlmostEqual(n[2][3], .75, delta=.01)
        self.assertAlmostEqual(n[2][5], .75, delta=.01, msg="cuando duplica, son dos o más y uno es Vibranium")
        self.assertAlmostEqual(n[2][0], n[2][1], delta=.01)
        self.assertEqual(n[3][:2], [2, 2])
        self.assertAlmostEqual(n[3][4], .25, delta=.01)

    def test_objetos_y_liquidos(self):
        for n in (*piezas.OBJETOS, *(f"{q}_bucket" for q in piezas.LIQUIDOS)):
            m = lee(A / f"models/item/{n}.json")
            self.assertTrue((A / f"textures/{m['textures']['layer0'].split(':')[1]}.png").is_file(), n)
        for q in piezas.LIQUIDOS:
            for t in ("still", "flow"):
                f = A / f"textures/block/{q}_{t}.png"
                with Image.open(f) as im:
                    lado = 16 if t == "still" else 32
                    self.assertEqual((im.width, im.height % lado), (lado, 0))
                self.assertIn("animation", lee(f"{f}.mcmeta"))

    def test_textos_del_programa(self):
        """Todo texto que pide el programa existe en los dos idiomas."""
        pide = set()
        for f in (piezas.FUENTE / "src").rglob("*.java"):
            pide |= set(re.findall(r'"((?:gui|item|block)\.astralplus_refineria\.[a-z0-9_.]+)"', f.read_text(encoding="utf-8")))
        self.assertTrue(pide)
        es, en = (lee(A / f"lang/{i}.json") for i in ("es_es", "en_us"))
        self.assertEqual(set(es), set(en))
        pide |= {f"gui.astralplus_refineria.piece.{n}" for n in piezas.PIEZAS}
        for k in pide:
            self.assertTrue(k in es or k.endswith(".") and any(x.startswith(k) for x in es), k)

    def test_el_plano_del_programa_es_el_aprobado(self):
        """Estructura.java lleva las mismas 38 piezas, y no hay dos en el mismo sitio."""
        t = (piezas.FUENTE / "src/astralplus/refineria/Estructura.java").read_text(encoding="utf-8")
        nombres = dict(re.findall(r"// (\w) = (\w+)", t))
        filas = re.findall(r'\{"(\w)", "([\d ,]+)"\}', t)
        ocupa, cuenta = set(), {}
        for k, sitios in filas:
            for s in sitios.split(","):
                x, y, z = map(int, s.split())
                cuenta[nombres[k]] = cuenta.get(nombres[k], 0) + 1
                a, b, c = piezas.PIEZAS[nombres[k]]["mide"]
                nuevas = {(x + i, y + j, z + l) for i in range(a) for j in range(b) for l in range(c)}
                self.assertFalse(ocupa & nuevas, (k, s))
                ocupa |= nuevas
        self.assertEqual(cuenta, {"base_plate": 24, "port": 3, "control_desk": 1, "support": 1, "tank": 3, "core_chamber": 1, "drum_section": 3, "end_cap": 2})
        self.assertEqual((max(p[0] for p in ocupa), max(p[1] for p in ocupa), max(p[2] for p in ocupa)), (9, 4, 2))

    def test_compila(self):
        with tempfile.TemporaryDirectory() as t:
            with zipfile.ZipFile(piezas.compilar(Path(t) / "j.jar")) as z:
                nombres = set(z.namelist())
                ficha = json.loads(z.read("fabric.mod.json"))
                clases = b"".join(z.read(n) for n in nombres if n.endswith(".class"))
        for lista in ficha["entrypoints"].values():
            for c in lista:
                self.assertIn(c.replace(".", "/") + ".class", nombres)
        self.assertNotIn(b"net/minecraft/world/", clases, "quedan nombres legibles sin traducir")


if __name__ == "__main__":
    unittest.main()

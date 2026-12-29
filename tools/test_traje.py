"""El Vibranium Suit: recursos completos, mod que compila y piezas que siguen al cuerpo del jugador."""
import json
import math
import sys
import tempfile
import unittest
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent / "traje"))
import banco as banco_traje  # noqa: E402
import objetos  # noqa: E402
import mod_rei  # noqa: E402

FUENTE = banco_traje.FUENTE
A = FUENTE / "recursos/assets/astralplus_traje"
PIEZAS = {"vibranium_helmet": "head", "vibranium_chestplate": "chest", "vibranium_leggings": "legs", "vibranium_boots": "feet"}
# Hueso del modelo → parte del jugador que lo mueve, por casilla
HUESOS = {"head": {"armorHead": "head"}, "chest": {"armorBody": "body", "armorRightArm": "rightArm", "armorLeftArm": "leftArm"},
          "legs": {"armorWaist": "body", "armorRightLeg": "rightLeg", "armorLeftLeg": "leftLeg"},
          "feet": {"armorRightBoot": "rightLeg", "armorLeftBoot": "leftLeg"}}


# Lo que pide el documento del grupo, letra por letra
CLAVES = {"L": "astralplus_traje:vibranium_ingot", "P": "astralplus_traje:vibranium_plate", "C": "astralplus_traje:quantum_circuit",
          "T": "astralplus_traje:vibranium_tank", "M": "astralplus_traje:vibranium_engine", "N": "createastral:navigation_mechanism"}
CRAFTEOS = {"vibranium_helmet": ["L P L", " PCP ", " L L "],
            "vibranium_chestplate": [" L L ", "LPNPL", "LTCTL", " PMP ", "L L L"],
            "vibranium_leggings": ["L PPP L", "  P P  ", " LC CL ", "  L L  "],
            "vibranium_boots": ["L     L", "  P P  ", "  C C  ", " LL LL "]}
# Empieza con, a medio hacer, vueltas y pasos de cada vuelta
CADENAS = {"resonant_vibranium_ingot": ("astralplus_traje:dormant_vibranium_ingot", "incomplete_vibranium_ingot", 10, ["minecraft:amethyst_shard"]),
           "unstable_vibranium_ingot": ("astralplus_traje:resonant_vibranium_ingot", "incomplete_vibranium_ingot", 100, ["prensa"]),
           "vibranium_ingot": ("astralplus_traje:unstable_vibranium_ingot", "unstable_vibranium_ingot", 100, [("minecraft:water", 81000)]),  # 1 cubo
           "vibranium_plate": (CLAVES["L"], "incomplete_vibranium_plate", 50, ["prensa"]),
           "vibranium_engine": ("ad_astra:calorite_engine", "incomplete_vibranium_engine", 4, [CLAVES["P"], CLAVES["C"], CLAVES["L"], CLAVES["P"], "prensa"]),
           "quantum_circuit": ("techreborn:industrial_circuit", "incomplete_quantum_circuit", 3,
                               [("astralplus_refineria:molten_refined_silicon", 4050), "createastral:subatomic_ingot", "createastral:pure_star_shard", "prensa"])}
DIBUJADOS = ["vibranium_ingot", "vibranium_plate", "vibranium_tank", "vibranium_engine", "incomplete_vibranium_engine", "quantum_circuit"]
R = FUENTE / "recursos/data/astralplus_traje/recipes"


def lee(f):
    return json.loads(Path(f).read_text(encoding="utf-8"))


def giro(x, y, z):
    """Z·Y·X, el orden de Minecraft y el de Blockbench."""
    cx, sx, cy, sy, cz, sz = (f(a) for a in (x, y, z) for f in (math.cos, math.sin))
    return (np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]]) @ np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
            @ np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]]))


class TestRecursos(unittest.TestCase):
    def test_iconos(self):
        for p in PIEZAS:
            self.assertEqual(lee(A / f"models/item/{p}.json")["textures"]["layer0"], f"astralplus_traje:item/{p}")
            a = np.array(Image.open(A / f"textures/item/{p}.png").convert("RGBA"))
            self.assertEqual(a.shape, (48, 48, 4), p)
            self.assertEqual(set(np.unique(a[..., 3])), {0, 255}, p)
            borde = np.pad(a[..., 3] == 0, 1, constant_values=True)
            borde = borde[2:, 1:-1] | borde[:-2, 1:-1] | borde[1:-1, 2:] | borde[1:-1, :-2]
            m = (a[..., 3] > 0) & borde
            self.assertLess(int(a[m][:, :3].max()), 90, f"{p}: quedan restos claros del fondo en el contorno")

    def test_textos_en_los_dos_idiomas(self):
        en, es = lee(A / "lang/en_us.json"), lee(A / "lang/es_es.json")
        self.assertEqual(set(en), set(es))
        self.assertLessEqual({f"item.astralplus_traje.{p}" for p in PIEZAS}, set(en))

    def test_lo_que_brilla_no_se_pinta_dos_veces(self):
        """La capa de brillo se suma encima: debajo tiene que estar negro para que el color salga exacto."""
        base, luz = (np.array(Image.open(A / f"textures/armor/{n}.png").convert("RGBA")) for n in ("vibranium_suit", "vibranium_suit_brillo"))
        m = luz[..., 3] > 0
        self.assertGreater(int(m.sum()), 500)
        self.assertEqual(int(base[m][:, :3].max()), 0)
        self.assertEqual(int(base[m][:, 3].min()), 255)

    def test_huesos(self):
        b = lee(A / "geo/vibranium_suit.geo.json")["minecraft:geometry"][0]["bones"]
        self.assertEqual({h["name"] for h in b}, {h for v in HUESOS.values() for h in v})
        self.assertEqual(sum(len(h["cubes"]) for h in b), 139)


class TestObjetos(unittest.TestCase):
    def test_estan_todos_y_al_dia(self):
        """Textura, modelo y nombre de cada objeto; y lo escrito es lo que genera objetos.py."""
        self.assertLessEqual(set(DIBUJADOS), set(objetos.NOMBRES))
        for n in objetos.NOMBRES:
            self.assertEqual(lee(A / f"models/item/{n}.json")["textures"]["layer0"], f"astralplus_traje:item/{n}")
            for i in ("en_us", "es_es"):
                self.assertIn(f"item.astralplus_traje.{n}", lee(A / f"lang/{i}.json"))
            a = Image.open(A / f"textures/item/{n}.png").convert("RGBA")
            self.assertEqual(np.array(a).tolist(), np.array(objetos.imagen(n)).tolist(), f"{n}: py tools/traje/objetos.py")
            self.assertEqual((a.width, a.height % 16), (16, 0), n)
            self.assertEqual(a.height > 16, (A / f"textures/item/{n}.png.mcmeta").exists(), n)

    def test_son_los_dibujos_del_grupo(self):
        for n in DIBUJADOS:
            a, filas = np.array(objetos.imagen(n))[:16], objetos.DIBUJOS[n]
            self.assertEqual(int((a[..., 3] > 0).sum()), sum(f[i:i + 6] != "......" for f in filas for i in range(0, len(f), 6)), n)
        self.assertGreater(objetos.imagen("vibranium_ingot").height, 16, "el lingote vibra en el inventario")


class TestCrafteos(unittest.TestCase):
    def test_piezas(self):
        for p, filas in CRAFTEOS.items():
            r = lee(R / f"{p}.json")
            self.assertEqual((r["type"], r["pattern"], r["result"]), ("create:mechanical_crafting", filas, {"item": f"astralplus_traje:{p}"}))
            self.assertEqual({k: v["item"] for k, v in r["key"].items()}, {k: CLAVES[k] for k in set("".join(filas)) - {" "}}, p)

    def test_cadenas(self):
        for n, (inicio, medio, vueltas, pasos) in CADENAS.items():
            r, medio = lee(R / f"{n}.json"), {"item": f"astralplus_traje:{medio}"}
            self.assertEqual((r["type"], r["ingredient"], r["transitionalItem"], r["loops"], r["results"]),
                             ("create:sequenced_assembly", {"item": inicio}, medio, vueltas, [{"item": f"astralplus_traje:{n}"}]), n)
            hay = []
            for q in r["sequence"]:
                self.assertEqual((q["ingredients"][0], q["results"]), (medio, [medio]), n)
                otro = q["ingredients"][1] if len(q["ingredients"]) > 1 else None
                hay.append({"create:pressing": lambda: "prensa", "create:deploying": lambda: otro["item"],
                            "create:filling": lambda: (otro["fluid"], otro["amount"])}[q["type"]]())
            self.assertEqual(hay, pasos, n)

    def test_tanque_y_colada(self):
        r = lee(R / "vibranium_tank.json")
        self.assertEqual((r["pattern"], r["key"]), ([" P ", "PTP", " P "], {"P": {"item": CLAVES["P"]}, "T": {"item": "ad_astra:calorite_tank"}}))
        for n, gasta in (("multi", False), ("single", True)):
            r = lee(R / f"casting/dormant_vibranium_ingot_{n}_use.json")
            self.assertEqual(r["fluid"], {"name": "astralplus_refineria:molten_dormant_vibranium", "amount": 9000})
            self.assertEqual((r["cast"], r.get("cast_consumed", False), r["result"]),
                             ({"tag": f"tconstruct:casts/{n}_use/ingot"}, gasta, "astralplus_traje:dormant_vibranium_ingot"))

    @unittest.skipUnless((banco_traje.PERFIL / "kubejs/startup_scripts").exists(), "hace falta el perfil de PRUEBAS")
    def test_los_ingredientes_existen_en_el_pack(self):
        """Los que crean los scripts del pack, en sus scripts; los de otros mods, por su modelo."""
        scripts = "".join(f.read_text(encoding="utf-8") for f in (banco_traje.PERFIL / "kubejs/startup_scripts").rglob("*.js"))
        for n in ("createastral:navigation_mechanism", "createastral:subatomic_ingot", "createastral:pure_star_shard"):
            self.assertIn(f'"{n}"', scripts)
        self.assertIn("block.astralplus_refineria.molten_refined_silicon", lee(banco_traje.rutas.REPO / "mod_refineria/recursos/assets/astralplus_refineria/lang/es_es.json"))
        self.assertEqual(lee(R / "quantum_circuit.json")["fabric:load_conditions"], [{"condition": "fabric:all_mods_loaded", "values": ["astralplus_refineria"]}])
        for mod, n in (("ad_astra-fabric", "ad_astra/models/item/calorite_tank"), ("ad_astra-fabric", "ad_astra/models/item/calorite_engine"), ("TechReborn", "techreborn/models/item/industrial_circuit")):
            with zipfile.ZipFile(next((banco_traje.PERFIL / "mods").glob(f"{mod}*.jar"))) as z:
                self.assertIn(f"assets/{n}.json", z.namelist())

    def test_un_traje_cuesta_59_lingotes_y_10_circuitos(self):
        """Las cuentas del diseño salen de estas mismas recetas."""
        def cuesta(n, que):
            if n == que:
                return 1
            f = R / f"{n.split(':')[1]}.json"
            if not n.startswith("astralplus_traje:") or not f.exists():
                return 0
            r = lee(f)
            if "pattern" in r:
                return sum(cuesta(r["key"][c]["item"], que) for c in "".join(r["pattern"]) if c != " ")
            return cuesta(r["ingredient"]["item"], que) + r["loops"] * sum(cuesta(i["item"], que) for q in r["sequence"] for i in q["ingredients"][1:] if "item" in i)
        self.assertEqual([sum(cuesta(f"astralplus_traje:{p}", CLAVES[k]) for p in PIEZAS) for k in "LC"], [59, 10])


@unittest.skipUnless(mod_rei.se_puede_compilar(), "hace falta un JDK 17 y el perfil del pack")
class TestMod(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with tempfile.TemporaryDirectory() as t:
            jar = banco_traje.compilar.compilar(Path(t) / "t.jar")
            cls.jar = jar.read_bytes()
            with zipfile.ZipFile(jar) as z:
                cls.archivos = {n: z.read(n) for n in z.namelist()}
        with ThreadPoolExecutor(3) as hilos:  # los tres bancos a la vez
            a, b, c = hilos.submit(banco_traje.corre), hilos.submit(banco_traje.poderes), hilos.submit(banco_traje.poderes, True)
            cls.r, cls.poderes, cls.lectores = a.result(), b.result(), c.result()

    def test_compila_y_esta_al_dia(self):
        for lista in json.loads(self.archivos["fabric.mod.json"])["entrypoints"].values():
            for c in lista:
                self.assertIn(c.replace(".", "/") + ".class", self.archivos)
        self.assertNotIn(b"net/minecraft/world/", b"".join(v for n, v in self.archivos.items() if n.endswith(".class")))
        f = banco_traje.rutas.REPO / f"dist/pruebas/astralplus-traje-{banco_traje.compilar.version()}.jar"
        self.assertEqual(self.jar, f.read_bytes(), "el jar está desfasado: py tools/traje/compilar.py")

    def test_protege_como_el_jet_suit(self):
        o = self.r["objetos"]
        self.assertEqual({n: v["casilla"] for n, v in o.items()}, PIEZAS)
        self.assertEqual(sum(v["armadura"] for v in o.values()), 24)
        self.assertEqual(sum(v["dureza"] for v in o.values()), 16)
        self.assertTrue(all(v["resiste_fuego"] for v in o.values()))

    def test_poderes_y_vuelo(self):
        """BancoPoderes.java: un jugador de mentira con Ad Astra y Per Aspera de verdad."""
        self.assertGreaterEqual(len(self.poderes), 30)
        self.assertEqual([n for n, (bien, _) in self.poderes.items() if not bien], [], self.poderes)

    def test_create_y_tinkers_leen_los_crafteos(self):
        self.assertEqual({n[7:] for n, (bien, _) in self.lectores.items() if bien and n.startswith("receta.")}, {f.relative_to(R).with_suffix("").as_posix() for f in R.rglob("*.json")}, self.lectores)

    def test_despertar_con_las_piezas_de_create(self):
        """10 amatistas, 100 golpes y 100 cubos con la receta de Create de verdad, y lo que pasa sobre un depósito y una cinta."""
        hay = {n: v for n, v in self.lectores.items() if n.startswith("despertar.")}
        self.assertGreaterEqual(len(hay), 20, hay)
        self.assertEqual([n for n, (bien, _) in hay.items() if not bien], [], hay)

    def test_brazo_en_primera_persona(self):
        """El brazo que se ve en la mano es el del traje, y va antes que el de Ad Astra, que pintaría el del traje espacial."""
        geo = {b["name"]: b for b in lee(A / "geo/vibranium_suit.geo.json")["minecraft:geometry"][0]["bones"]}
        for lado, hueso in (("derecho", "armorRightArm"), ("izquierdo", "armorLeftArm")):
            for capa in ("base", "brillo"):
                self.assertEqual(len(self.r["brazos"][lado][capa]), len(geo[hueso]["cubes"]) * 24, (lado, capa))
        for metodo in self.r["orden_brazos"]:
            self.assertEqual(len(metodo), 2, metodo)
            self.assertIn("astralplus", metodo[0])
            self.assertIn("adastra", metodo[1])

    def test_cada_pieza_sigue_al_cuerpo(self):
        """Lo que dibuja el juego, vértice a vértice, contra el modelo colocado a mano sobre cada parte del jugador."""
        geo = {b["name"]: b for b in lee(A / "geo/vibranium_suit.geo.json")["minecraft:geometry"][0]["bones"]}
        self.assertGreaterEqual(len(self.r["posturas"]), 3)
        for postura in self.r["posturas"]:
            for casilla, huesos in HUESOS.items():
                esperado = []
                for h, parte in huesos.items():
                    x, y, z, rx, ry, rz = postura["partes"][parte]
                    R, piv = giro(rx, ry, rz), np.array(geo[h]["pivot"], float)
                    for c in geo[h]["cubes"]:
                        o, s = np.array(c["origin"], float), np.array(c["size"], float)
                        P = np.array([o + s * (i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)])
                        if "rotation" in c:  # en este archivo los giros en x, z van al revés
                            g = np.radians(c["rotation"]) * (-1, 1, -1)
                            q = np.array(c["pivot"], float)
                            P = (P - q) @ giro(*g).T + q
                        # del modelo (y hacia arriba) al espacio del jugador (y hacia abajo)
                        V = (P - piv) * (1, -1, 1)
                        esperado.append(V @ R.T + (x, y, z))
                E = np.concatenate(esperado) / 16
                for capa in ("base", "brillo"):
                    D = np.array(postura["dibujo"][casilla][capa])
                    self.assertEqual(len(D), sum(len(geo[h]["cubes"]) for h in huesos) * 24, (postura["nombre"], casilla, capa))
                    lejos = np.abs(D[:, None, :3] - E[None]).max(2).min(1).max()
                    falta = np.abs(E[:, None] - D[None, :, :3]).max(2).min(1).max()
                    self.assertLess(max(lejos, falta), .012, (postura["nombre"], casilla, capa))

    def test_el_brillo_no_depende_de_la_luz(self):
        d = self.r["posturas"][0]["dibujo"]["chest"]
        self.assertEqual({v[5] for v in d["base"]}, {0})
        self.assertEqual({v[5] for v in d["brillo"]}, {15728640})


if __name__ == "__main__":
    unittest.main()

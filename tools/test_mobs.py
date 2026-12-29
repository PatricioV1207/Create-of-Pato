"""Los mobs de Wakanda: cumplen las reglas del diseño, sus golpes coinciden con lo que se ve y GeckoLib sabe leerlos."""
import gzip
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent / "jefe"))
import compilar  # noqa: E402
import mod_rei  # noqa: E402

R = compilar.FUENTE / "recursos"
A = R / "assets/astralplus_jefe"
D = R / "data/astralplus_jefe"
JAVA = compilar.FUENTE / "src/astralplus/jefe/mobs"
# Diseño: vida y daño de cada ataque
DISENO = {"espiritu_demonio": ("demon_spirit", 40, {"zarpazo": 8}), "rinoceronte": ("war_rhino", 100, {"carga": 12, "cornada": 8}),
          "anansi": ("anansi", 60, {"mordisco": 8, "red": 0}), "guardia_real": ("royal_guard", 80, {"estocada": 10, "barrido": 8}),
          "gorila": ("white_gorilla", 160, {"martillazo": 14, "golpe_suelo": 10}),
          "pantera": ("corrupted_panther", 30, {"salto": 8}), "cocodrilo": ("sobek_crocodile", 50, {"mordisco": 10}),
          "leona": ("sekhmet_lioness", 50, {"zarpazo": 8, "rugido": 0}), "simbi": ("simbi", 70, {"tajo": 10, "coletazo": 8}),
          "enjambre": ("swarm", 30, {"picado": 6}), "guardia_aerea": ("winged_guard", 60, {"embestida": 10}),
          "elefante": ("sound_elephant", 180, {"pisada": 12, "barrito": 10})}
# Pegan por contacto, con un proyectil, con una onda o con un soplo: su alcance no es el del cuerpo
SIN_ALCANCE = ("carga", "red", "golpe_suelo", "salto", "picado", "embestida", "pisada", "barrito", "rugido")


def lee(f):
    return json.loads(Path(f).read_text(encoding="utf-8"))


def tabla():
    """Lo que dice Especie.java: {mob: (id, vida, {ataque: (daño, máximo, golpe)})}"""
    s = (JAVA / "Especie.java").read_text(encoding="utf-8")
    out = {}
    for trozo in re.split(r"\n    (?=[A-Z_]+\(\")", s)[1:]:
        m = re.match(r'[A-Z_]+\("(\w+)", "(\w+)", (\d+),', trozo)
        ataques = {}
        for a in re.finditer(r'ataque\("(\w+)", ([\d.]+)f?, ([\d.]+)f?, (\d+), Forma\.(\w+), ([\d.]+)f?, ([\d.]+)f?, (\d+),', trozo):
            ataques[a[1]] = dict(min=float(a[2]), max=float(a[3]), espera=int(a[4]), forma=a[5], a=float(a[6]), b=float(a[7]), dano=int(a[8]))
        out[m[1]] = (m[2], int(m[3]), ataques)
    return out


class TestReglas(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.t, cls.datos = tabla(), lee(R / "astralplus_jefe_mobs.json")

    def test_vida_y_dano_del_diseno(self):
        self.assertEqual({k: (i, v, {n: a["dano"] for n, a in q.items()}) for k, (i, v, q) in self.t.items()}, DISENO)

    def test_uno_o_dos_ataques_y_aviso(self):
        for mob, (_, vida, ataques) in self.t.items():
            self.assertLessEqual(len(ataques), 1 if vida <= 50 and mob != "leona" else 2, mob)
            self.assertLess(vida, 400, "ninguno aguanta como el guardián")
            for n in ataques:
                d = self.datos[mob]
                aviso = d["carga_aviso"]["dur"] if n == "carga" else d[n]["golpes"][0]
                self.assertGreaterEqual(aviso, .6, f"{mob}.{n} no avisa bastante")

    def test_el_dano_llega_hasta_donde_se_ve(self):
        for mob, (_, _, ataques) in self.t.items():
            for n, a in ataques.items():
                if n in SIN_ALCANCE:
                    continue
                alcance = a["a"] + (a["b"] if a["forma"] == "CIRCULO" else 0)
                visto = self.datos[mob][n]["alcance"][0]
                self.assertAlmostEqual(alcance, visto, delta=.9 if a["forma"] == "CIRCULO" else .5, msg=f"{mob}.{n}")
                self.assertLessEqual(a["max"], alcance + .3, f"{mob}.{n} empieza a pegar sin llegar")

    def test_no_sueltan_vibranium(self):
        for i, _, _ in self.t.values():
            s = (D / f"loot_tables/entities/{i}.json").read_text(encoding="utf-8")
            self.assertNotRegex(s, "vibranium|impur|astralplus")
            self.assertTrue(lee(D / f"loot_tables/entities/{i}.json")["pools"], i)

    def test_nadie_mas_corta_el_vuelo(self):
        for f in JAVA.rglob("*.java"):
            self.assertNotIn("SIN_VUELO", f.read_text(encoding="utf-8"), f.name)

    def test_aparecen_en_su_bioma(self):
        s = (JAVA / "Mobs.java").read_text(encoding="utf-8")
        for quien, biomas in {"RINOCERONTE": {"golden_forest"}, "ANANSI": {"mycotic_forest", "old_mycotic_forest"}, "GORILA": {"brainstorm"}, "PANTERA": {"pulse_forest"}, "COCODRILO": {"lakeside_desert"},
                              "LEONA": {"golden_forest"}, "SIMBI": {"mycotic_forest", "old_mycotic_forest"}, "ELEFANTE": {"brainstorm"}}.items():
            m = re.search(rf"aparece\(Especie\.{quien}, [^;]+;", s)
            self.assertEqual(set(re.findall(r'"(\w+)"', m[0])), biomas)
        self.assertIn("aparece(Especie.ENJAMBRE", s)
        for quien in ("GUARDIA", "AEREA"):
            self.assertNotIn(f"aparece(Especie.{quien}", s, "las guardias viven en el palacio")
        self.assertIn("aparece(Especie.DEMONIO, 40, 1, 2, TIERRA)", s, "de uno en uno o de dos en dos: si no, llenan el sitio de los demás")


class TestRecursos(unittest.TestCase):
    def test_animaciones_y_huesos(self):
        datos = lee(R / "astralplus_jefe_mobs.json")
        self.assertEqual(set(datos), set(DISENO))
        for mob, clips in datos.items():
            huesos = [b["name"] for b in lee(A / f"geo/{mob}.geo.json")["minecraft:geometry"][0]["bones"]]
            self.assertEqual(len(huesos), len(set(huesos)), f"{mob}: GeckoLib no admite huesos repetidos")
            self.assertIn("mascara" if mob == "enjambre" else "cabeza", huesos)
            anim = lee(A / f"animations/{mob}.animation.json")["animations"]
            self.assertEqual({f"animation.{mob}.{c}" for c in clips}, set(anim))
            for c, v in clips.items():
                a = anim[f"animation.{mob}.{c}"]
                self.assertAlmostEqual(a["animation_length"], v["dur"], 3)
                self.assertLessEqual(set(a["bones"]), set(huesos))
                self.assertNotRegex(json.dumps(a), "lerp_mode|\"post\"|\"pre\"", f"{mob}.{c}: curvas que GeckoLib 3 no lee")

    def test_texturas(self):
        for mob in DISENO:
            d = lee(A / f"geo/{mob}.geo.json")["minecraft:geometry"][0]["description"]
            for f in (f"{mob}.png", f"{mob}_brillo.png"):
                self.assertEqual(Image.open(A / "textures/entity" / f).size, (d["texture_width"], d["texture_height"]), f)
        self.assertEqual(Image.open(A / "textures/mob_effect/tangled.png").size, (18, 18))

    def test_textos_y_huevos(self):
        for idioma in ("en_us", "es_es"):
            t = lee(A / f"lang/{idioma}.json")
            for i, _, _ in DISENO.values():
                self.assertIn(f"entity.astralplus_jefe.{i}", t)
                self.assertIn(f"item.astralplus_jefe.{i}_spawn_egg", t)
            self.assertIn("effect.astralplus_jefe.tangled", t)
            self.assertIn("entity.astralplus_jefe.web", t)
        for i, _, _ in DISENO.values():
            self.assertEqual(lee(A / f"models/item/{i}_spawn_egg.json")["parent"], "minecraft:item/template_spawn_egg")

    def test_guardias_en_el_palacio(self):
        n = sum(gzip.decompress(f.read_bytes()).count(b"astralplus_jefe:royal_guard") for f in (D / "structures/palace").glob("*.nbt"))
        self.assertEqual(n, 4)
        n = sum(gzip.decompress(f.read_bytes()).count(b"astralplus_jefe:winged_guard") for f in (D / "structures/palace").glob("*.nbt"))
        self.assertEqual(n, 2, "dos guardias aéreas sobre la plaza")


PRUEBA = """
import com.google.gson.*;
import java.nio.file.*;
import software.bernie.geckolib3.core.molang.MolangParser;
import software.bernie.geckolib3.geo.raw.pojo.*;
import software.bernie.geckolib3.geo.raw.tree.RawGeometryTree;
import software.bernie.geckolib3.geo.render.GeoBuilder;
import software.bernie.geckolib3.util.json.JsonAnimationUtils;
public class Lee {
    public static void main(String[] a) throws Exception {
        Path r = Path.of(a[0]);
        for (int i = 1; i < a.length; i++) {
            var g = GeoBuilder.getGeoBuilder("x").constructGeoModel(RawGeometryTree.parseHierarchy(Converter.fromJsonString(Files.readString(r.resolve("geo/" + a[i] + ".geo.json")))));
            int n = 0;
            Path f = r.resolve("animations/" + a[i] + ".animation.json");
            if (Files.exists(f)) for (var e : JsonAnimationUtils.getAnimations(JsonParser.parseString(Files.readString(f)).getAsJsonObject())) {
                var x = JsonAnimationUtils.deserializeJsonToAnimation(e, new MolangParser());
                if (x.boneAnimations.isEmpty()) throw new IllegalStateException(e.getKey());
                n++;
            }
            System.out.println(a[i] + " " + g.topLevelBones.size() + " " + n);
        }
    }
}
"""


@unittest.skipUnless(mod_rei.se_puede_compilar(), "hace falta un JDK 17 y el perfil del pack")
class TestGeckoLib(unittest.TestCase):
    def test_geckolib_lee_los_archivos(self):
        """El lector del juego, sin abrir el juego."""
        cp = (";" if compilar.programa("java").suffix else ":").join(map(str, [compilar.legible(), *(p for p in mod_rei.classpath() if "libraries" in p.parts)]))
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
            f = Path(t) / "Lee.java"
            f.write_text(PRUEBA, encoding="utf-8")
            (Path(t) / "cp.txt").write_text('-cp "' + cp.replace("\\", "/") + '"', encoding="utf-8")
            r = subprocess.run([str(compilar.programa("java")), f"@{t}/cp.txt", str(f), str(A), *DISENO, "red"], capture_output=True, text=True, cwd=t)
        self.assertEqual(r.returncode, 0, r.stderr[-2500:])
        datos = lee(R / "astralplus_jefe_mobs.json")
        for linea in r.stdout.split("\n")[:len(DISENO)]:
            n, _, clips = linea.split()
            self.assertEqual(int(clips), len(datos[n]))

    def test_peleas_en_un_mundo_falso(self):
        """Cada mob contra un jugador de mentira: se acerca, avisa, pega una vez lo que dice el diseño y se puede esquivar."""
        import banco
        s = banco.corre()
        lineas = [q[q.index("BANCO"):] for q in s.splitlines() if "BANCO" in q]
        self.assertTrue(any("RESUMEN" in q for q in lineas), s[-3000:])
        self.assertEqual([q for q in lineas if "FALLO" in q], [])
        self.assertGreater(sum("bien " in q for q in lineas), 100)


if __name__ == "__main__":
    unittest.main()

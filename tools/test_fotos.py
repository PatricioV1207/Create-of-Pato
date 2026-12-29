"""El fotógrafo (tools/fotos/): entiende lo que se le pide, encadena bien los ensambladores y no toca el perfil."""
import json
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "fotos"))
import fotos  # noqa: E402

PASO = {"right": (1, 0), "left": (-1, 0), "up": (0, -1), "down": (0, 1)}


class TestPedidos(unittest.TestCase):
    def test_crafteos(self):
        """Todos los crafteos con dibujo de los mods: están todos los materiales y cada ensamblador acaba llegando a la salida."""
        hay = [f for f in fotos.recetas() if "pattern" in json.loads(f.read_text(encoding="utf-8"))]
        self.assertGreater(len(hay), 10)
        for f in hay:
            r = json.loads(f.read_text(encoding="utf-8"))
            with self.subTest(f.stem):
                p = fotos.lee("crafteo:" + r["result"]["item"])
                c = {(x, y): (hacia, que) for x, y, hacia, que, _ in p["casillas"]}
                self.assertEqual(len(c), len(p["casillas"]))
                con = {(x, y) for y, fila in enumerate(r["pattern"]) for x, k in enumerate(fila) if k != " "}
                self.assertEqual({k for k, v in c.items() if v[1]}, con)
                salidas = set()
                for k in c:
                    vistos = set()
                    while k in c:
                        self.assertNotIn(k, vistos, "da vueltas sin salir")
                        vistos.add(k)
                        ultimo, k = k, (k[0] + PASO[c[k][0]][0], k[1] + PASO[c[k][0]][1])
                    salidas.add(ultimo)
                self.assertEqual(len(salidas), 1)

    def test_la_celda_lleva_su_liquido(self):
        """La Mejora 1 pide la celda con criocombustible: sin ese dato el crafteo no saldría."""
        p = fotos.lee("crafteo:upgrade_tier_1")
        self.assertEqual([json.loads(n) for *_, q, n in p["casillas"] if q == "techreborn:cell"], [{"fluid": "ad_astra:cryo_fuel"}])

    def test_nombres_cortos(self):
        self.assertEqual(fotos.lee("icono:vibranium_ingot")["objeto"], "astralplus_traje:vibranium_ingot")
        self.assertEqual(fotos.lee("rei:create:cogwheel")["objeto"], "create:cogwheel")
        self.assertEqual(fotos.lee("mob:simbi")["objeto"], "astralplus_jefe:simbi")
        self.assertEqual(fotos.lee("mob:guardian@6.6")["alto"], 6.6)
        self.assertEqual(fotos.lee("traje")["tipo"], "traje")
        self.assertEqual(len(fotos.lee("despertar")["fotos"]), 5)

    def test_pedidos_mal_escritos(self):
        for q in ("foto:x", "crafteo:no_existe", "crafteo:vibranium_plate", "icono:", "icono:no_existe", "traje:x", "despertar:x", "mob:simbi@alto"):
            with self.subTest(q), self.assertRaises(SystemExit):
                fotos.lee(q)


class TestCopia(unittest.TestCase):
    def test_version_mas_nueva(self):
        with tempfile.TemporaryDirectory() as t:
            for n in ("astralplus-traje-0.9.0", "astralplus-traje-0.10.0", "astralplus-jefe-1.0.0"):
                (Path(t) / f"{n}.jar").touch()
            self.assertEqual(sorted(p.name for p in fotos.nuestros([Path(t)])), ["astralplus-jefe-1.0.0.jar", "astralplus-traje-0.10.0.jar"])

    def test_no_se_lleva_mundos_ni_servidores(self):
        with tempfile.TemporaryDirectory() as t:
            perfil, juego = Path(t) / "perfil", Path(t) / "juego"
            for n in ("mods/create.jar", "mods/astralplus-traje-0.1.0.jar", "config/a.toml", "kubejs/b.js", "saves/mundo/level.dat", "screenshots/c.png", "servers.dat", "options.txt"):
                (perfil / n).parent.mkdir(parents=True, exist_ok=True)
                (perfil / n).write_text(n)
            antes = sorted(perfil.rglob("*"))
            fotos.copia(perfil, juego)
            self.assertEqual(sorted(perfil.rglob("*")), antes)
            hay = {p.relative_to(juego).as_posix() for p in juego.rglob("*") if p.is_file()}
            self.assertLessEqual({"mods/create.jar", "config/a.toml", "kubejs/b.js", "options.txt"}, hay)
            self.assertNotIn("mods/astralplus-traje-0.1.0.jar", hay)  # va la última que se haya compilado
            self.assertFalse([n for n in hay if n.startswith(("saves", "screenshots", "servers"))])
            self.assertIn("soundCategory_master:0.0", (juego / "options.txt").read_text(encoding="utf-8"))


@unittest.skipUnless(fotos.mod_rei.se_puede_compilar(), "falta el JDK 17 o el perfil del pack")
class TestMod(unittest.TestCase):
    def test_compila(self):
        with tempfile.TemporaryDirectory() as t:
            j = fotos.compila(Path(t) / "fotografo.jar")
            with zipfile.ZipFile(j) as z:
                self.assertIn("fotos/Fotos.class", z.namelist())
                self.assertIn("fabric.mod.json", z.namelist())


if __name__ == "__main__":
    unittest.main()

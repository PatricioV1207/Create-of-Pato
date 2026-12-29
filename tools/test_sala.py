"""El palacio del guardián: piezas al día, sitio para la pelea, caminos abiertos, luz y botín."""
import json
import sys
import unittest
from collections import deque
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "jefe"))
import sala  # noqa: E402

M = sala.M
LADOS = ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))
BLANDOS = {M + n for n in ("air", "light", "allium", "fern", "amethyst_cluster", "spore_blossom", "cave_vines", "cave_vines_plant", "purple_carpet",
                           "magenta_carpet", "black_carpet", "yellow_carpet", "moss_carpet", "polished_blackstone_button")}
LUCES = {M + "lantern": 15, M + "campfire": 15, M + "end_rod": 14, M + "amethyst_cluster": 5, M + "sea_lantern": 15, sala.LUZ: 14}
CLAROS = ("glass", "stairs", "slab", "wall", "chain", "leaves", "lantern", "end_rod", "campfire", "chest", "water", "pot", "azalea", "bars", "anvil", "grindstone", "cutter")


def nombre(b):
    return b.partition("[")[0]


class TestSala(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.o = sala.palacio()
        cls.cerrado = cls.recorrido()
        cls.puertas = {p for p, b in cls.o.items() if b == sala.SELLO}
        entera = cls.o
        cls.o = sala.Obra(entera)
        cls.o.update({p: sala.AIRE for p in cls.puertas})    # como queda al morir el guardián
        cls.pies = cls.recorrido()
        cls.o = entera

    @classmethod
    def libre(cls, p):
        b = cls.o.get(p)
        return b is None or nombre(b) in BLANDOS

    @classmethod
    def recorrido(cls):
        """Dónde se puede llegar andando y saltando un bloque desde el pie de la escalera."""
        o = cls.o
        firme = lambda x, y, z: cls.libre((x, y, z)) and cls.libre((x, y + 1, z)) and (x, y - 1, z) in o and not cls.libre((x, y - 1, z))
        ini = (0, sala.BASE + 1, sala.PLAZA - 2)
        assert firme(*ini)
        vistos, cola = {ini}, deque([ini])
        while cola:
            x, y, z = cola.popleft()
            for i, _, k in LADOS:
                if not (i or k):
                    continue
                for dy in (1, 0, -1, -2, -3):
                    q = (x + i, y + dy, z + k)
                    paso = cls.libre((x, y + 2, z)) if dy > 0 else all(cls.libre((x + i, y + j, z + k)) for j in range(dy, 2))
                    if q not in vistos and paso and firme(*q):
                        vistos.add(q)
                        cola.append(q)
        return vistos

    def test_piezas_al_dia(self):
        nuevos = sala.archivos(self.o)
        self.assertEqual({f.name for f in sala.CARPETA.glob("*.nbt")}, {f.name for f in nuevos if f.suffix == ".nbt"})
        for f, d in nuevos.items():
            self.assertEqual(f.read_bytes(), d, f"{f.name} está desfasado: py tools/jefe/sala.py")

    def test_se_llega_al_trono_y_a_cada_sala(self):
        for n, (x, y, z) in {"salón": (0, 1, 20), "trono": (0, 4, -31), "nave": (22, 1, 0), "armería": (-14, 1, 50), "tesoro": (0, 1, -45)}.items():
            self.assertIn((x, y, z), self.pies, n)
        self.assertTrue(any(x > 11 and x < 25 and 34 < z < 52 and 0 < y < 4 for x, y, z in self.pies), "jardín")

    def test_el_tesoro_esta_cerrado_hasta_vencer_al_guardian(self):
        self.assertEqual(len(self.puertas), 24)
        self.assertIn((0, 4, -31), self.cerrado)
        self.assertNotIn((0, 1, -45), self.cerrado)
        self.assertIn((0, 1, -45), self.pies)

    def test_al_tesoro_no_se_entra_picando(self):
        """Desde dentro, atravesando todo menos lo sellado, no se sale: ni paredes, ni suelo, ni techo."""
        duros = {sala.SELLO, sala.SELLADA}
        vistos, cola = {(0, 1, -45)}, deque([(0, 1, -45)])
        while cola:
            p = cola.popleft()
            self.assertTrue(abs(p[0]) < 30 and -4 < p[1] < 14 and -58 < p[2] < -39, f"hay un hueco en {p}")
            for d in LADOS:
                q = (p[0] + d[0], p[1] + d[1], p[2] + d[2])
                if q not in vistos and self.o.get(q) not in duros:
                    vistos.add(q)
                    cola.append(q)

    def test_se_llega_a_todos_los_cofres(self):
        cofres = [p for p, b in self.o.items() if nombre(b) == M + "chest"]
        self.assertGreaterEqual(len(cofres), 4)
        for x, y, z in cofres:
            self.assertTrue(any((x + i, y + j, z + k) in self.pies for i in (-1, 0, 1) for j in (-1, 0, 1) for k in (-1, 0, 1)), (x, y, z))
            self.assertTrue(self.libre((x, y + 1, z)) or "stairs" in self.o[x, y + 1, z], f"el cofre {x, y, z} no se abre")

    def test_hueco_para_los_saltos(self):
        """El salto más alto sube 7,6 y el guardián mide 4,4."""
        for x in range(-14, 15):
            for z in range(-22, 25):
                for y in range(1, 14):
                    self.assertTrue(self.libre((x, y, z)), (x, y, z, self.o.get((x, y, z))))
        x0, y0, z0 = sala.TRONO
        for x in range(-2, 3):
            for z in range(z0, z0 + 12):
                for y in range(y0, y0 + 5):
                    self.assertTrue(self.libre((x, y, z)), (x, y, z, self.o.get((x, y, z))))
        self.assertFalse(self.libre((x0, y0 - 1, z0)))

    def test_no_salen_monstruos_dentro(self):
        """En 1.18 los monstruos solo aparecen donde la luz de los bloques es 0."""
        def opaco(p):
            b = self.o.get(p)
            return b is not None and nombre(b) not in BLANDOS and nombre(b) not in LUCES and not any(c in b for c in CLAROS)
        luz, capas = {}, [[] for _ in range(16)]
        for p, b in self.o.items():
            n = int(b.split("level=")[1][:-1]) if b.startswith(M + "light[") else LUCES.get(nombre(b), 0)
            if n:
                capas[n].append(p)
        for n in range(15, 0, -1):
            for p in capas[n]:
                if luz.get(p, 0) >= n:
                    continue
                luz[p] = n
                for d in LADOS:
                    q = (p[0] + d[0], p[1] + d[1], p[2] + d[2])
                    if n > 1 and luz.get(q, 0) < n - 1 and not opaco(q):
                        capas[n - 1].append(q)
        dentro = [p for p in self.pies if abs(p[0]) <= 27 and -54 <= p[2] <= 58 and p[1] >= 1 and p not in self.puertas]
        self.assertGreater(len(dentro), 3000)
        self.assertEqual([p for p in dentro if luz.get(p, 0) < 1], [])

    def test_guardian_y_botin(self):
        self.assertEqual(sum(b"astralplus_jefe:guardian" in __import__("gzip").decompress(f.read_bytes()) for f in sala.CARPETA.glob("*.nbt")), 1)
        t = json.loads((sala.RECURSOS / "data/astralplus_jefe/loot_tables/chests/palace.json").read_text(encoding="utf-8"))
        self.assertTrue(t["pools"][0]["entries"])


if __name__ == "__main__":
    unittest.main()

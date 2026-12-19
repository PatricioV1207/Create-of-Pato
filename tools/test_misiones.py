import json
import math
import re
import shutil
import tempfile
import unittest
from pathlib import Path

from misiones import ENTRADA_DEP, generar
from rutas import INSTANCIA, REPO
from snbt import parse

FUENTE = REPO / "fuente/misiones_cap7.json"
IDS = REPO / "fuente/ids_cap7.json"
CAPITULO = "overlay/config/ftbquests/quests/chapters/7.snbt"
TABLA = "overlay/config/ftbquests/quests/reward_tables/chapter_7.snbt"
LANG = "overlay/kubejs/assets/astralplus_misiones/lang"
AUTOPRUEBA = "dev/kubejs/server_scripts/astralplus_dev/95_misiones.js"
SALIDAS = [CAPITULO, TABLA, f"{LANG}/en_us.json", f"{LANG}/es_es.json", AUTOPRUEBA]


def _generar(t: Path, fuente: Path = FUENTE) -> tuple[Path, Path]:
    """Genera en una carpeta temporal, con una copia de los IDs. Devuelve (salida, ids)."""
    salida, ids = t / "salida", t / "ids.json"
    shutil.copy(IDS, ids)
    generar(fuente, ids, INSTANCIA, salida)
    return salida, ids


def _num(v) -> float:
    return float(str(v).rstrip("dfL"))


def _se_cortan(a, b, c, d) -> bool:
    if len({a, b, c, d}) < 4:
        return False
    o = lambda p, q, r: (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    return o(a, b, c) * o(a, b, d) < 0 and o(c, d, a) * o(c, d, b) < 0


def _distancia_a_segmento(p, a, b) -> float:
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (dx * dx + dy * dy)))
    return math.dist(p, (a[0] + t * dx, a[1] + t * dy))


def _misiones(salida: Path) -> list:
    return parse((salida / CAPITULO).read_text(encoding="utf-8"))["quests"]


def _lang(salida: Path, idioma: str) -> dict:
    return json.loads((salida / f"{LANG}/{idioma}.json").read_text(encoding="utf-8"))


class TestMisiones(unittest.TestCase):
    def test_ids_estables(self):
        with tempfile.TemporaryDirectory() as t:
            salida, ids = _generar(Path(t))
            primera = {s: (salida / s).read_bytes() for s in SALIDAS}
            ids_antes = ids.read_bytes()
            generar(FUENTE, ids, INSTANCIA, salida)
            for s in SALIDAS:
                self.assertEqual(primera[s], (salida / s).read_bytes(), s)
            self.assertEqual(ids_antes, ids.read_bytes())

    def test_overlay_al_dia(self):
        """Lo que hay en el repositorio es lo que sale del generador (nadie olvidó regenerar)."""
        with tempfile.TemporaryDirectory() as t:
            salida, ids = _generar(Path(t))
            for s in SALIDAS:
                self.assertEqual((REPO / s).read_bytes(), (salida / s).read_bytes(), f"regenerar: {s}")
            self.assertEqual(IDS.read_bytes(), ids.read_bytes())

    def test_reordenar_no_cambia_ids(self):
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            fuente = json.loads(FUENTE.read_text(encoding="utf-8"))
            m = fuente["misiones"]
            m[3], m[10] = m[10], m[3]
            (t / "fuente.json").write_text(json.dumps(fuente, ensure_ascii=False), encoding="utf-8")
            salida, ids = _generar(t, t / "fuente.json")
            self.assertEqual(json.loads(IDS.read_text()), json.loads(ids.read_text()))
            ids_por_clave = json.loads(ids.read_text())
            titulo_por_id = {ids_por_clave[q["clave"]]: q["textos"]["en"]["title"] for q in m}
            en = _lang(salida, "en_us")
            for n, q in enumerate(_misiones(salida)):
                self.assertEqual(q["title"], f"{{ftbquests.chapter.7.quests{n}.title}}")
                self.assertEqual(en[f"ftbquests.chapter.7.quests{n}.title"], titulo_por_id[q["id"]])

    def test_sin_choques(self):
        with tempfile.TemporaryDirectory() as t:
            salida, _ = _generar(Path(t))
            nuestros = set(re.findall(r'"([0-9A-F]{16})"', (salida / CAPITULO).read_text(encoding="utf-8")))
            nuestros |= set(re.findall(r'"([0-9A-F]{16})"', (salida / TABLA).read_text(encoding="utf-8")))
            nuestros.discard(ENTRADA_DEP)
            for f in (INSTANCIA / "config/ftbquests").rglob("*.snbt"):
                ajenos = set(re.findall(r'"([0-9A-F]{16})"', f.read_text(encoding="utf-8", errors="replace")))
                self.assertFalse(nuestros & ajenos, f.name)

    def test_estructura(self):
        with tempfile.TemporaryDirectory() as t:
            salida, _ = _generar(Path(t))
            cap = parse((salida / CAPITULO).read_text(encoding="utf-8"))
            self.assertEqual(cap["order_index"], "8")
            self.assertEqual(cap["filename"], "7")
            qs = cap["quests"]
            self.assertEqual(len(qs), 57)
            todos = {q["id"] for q in qs}
            for q in qs:
                for d in q.get("dependencies", []):
                    self.assertTrue(d in todos or d == ENTRADA_DEP, d)
            entrada = [q for q in qs if ENTRADA_DEP in q.get("dependencies", [])]
            self.assertEqual(len(entrada), 1)
            self.assertEqual(entrada[0]["shape"], "pentagon")
            salidas = [q for q in qs if q.get("size") == "5.0d"]
            self.assertEqual(len(salidas), 1)
            self.assertEqual(salidas[0]["shape"], "gear")
            for q in qs:
                self.assertTrue(q.get("tasks"), q["id"])

    def test_textos(self):
        with tempfile.TemporaryDirectory() as t:
            salida, _ = _generar(Path(t))
            usadas = set(re.findall(r"\{(ftbquests\.[a-z0-9_.]+)\}", (salida / CAPITULO).read_text(encoding="utf-8")))
            usadas |= set(re.findall(r"\{(ftbquests\.[a-z0-9_.]+)\}", (salida / TABLA).read_text(encoding="utf-8")))
            self.assertGreater(len(usadas), 57 * 3)
            for idioma in ("en_us", "es_es"):
                datos = (salida / f"{LANG}/{idioma}.json").read_bytes()
                self.assertNotIn(b"\n", datos.replace(b"\r\n", b""), f"{idioma} debe usar CRLF")
                lang = _lang(salida, idioma)
                for k in usadas:
                    self.assertTrue(lang.get(k, "").strip(), f"{idioma}: falta {k}")

    def test_posiciones_de_la_fuente(self):
        fuente = json.loads(FUENTE.read_text(encoding="utf-8"))["misiones"]
        ids = json.loads(IDS.read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as t:
            salida, _ = _generar(Path(t))
            por_id = {q["id"]: q for q in _misiones(salida)}
            for q in fuente:
                hecha = por_id[ids[q["clave"]]]
                self.assertEqual((_num(hecha["x"]), _num(hecha["y"])), (q["x"], q["y"]), q["clave"])

    def test_mapa_ordenado(self):
        """Como en los capítulos originales: sin cruces, sin líneas sobre otras misiones, sin misiones encimadas."""
        with tempfile.TemporaryDirectory() as t:
            salida, _ = _generar(Path(t))
            qs = _misiones(salida)
        centro = {q["id"]: (_num(q["x"]), _num(q["y"])) for q in qs}
        radio = {q["id"]: _num(q.get("size", "1.0d")) / 2 for q in qs}
        nombre = {q["id"]: q["title"] for q in qs}
        lineas = [(d, q["id"]) for q in qs for d in q.get("dependencies", []) if d in centro]
        cruces = [(nombre[a], nombre[b], nombre[c], nombre[d]) for i, (a, b) in enumerate(lineas)
                  for (c, d) in lineas[i + 1:] if _se_cortan(centro[a], centro[b], centro[c], centro[d])]
        self.assertEqual(cruces, [])
        encima = [(nombre[a], nombre[b], nombre[k]) for a, b in lineas for k in centro if k not in (a, b)
                  and _distancia_a_segmento(centro[k], centro[a], centro[b]) < radio[k] + 0.15]
        self.assertEqual(encima, [])
        ids_ = list(centro)
        encimadas = [(nombre[a], nombre[b]) for i, a in enumerate(ids_) for b in ids_[i + 1:]
                     if math.dist(centro[a], centro[b]) < radio[a] + radio[b] + 0.3]
        self.assertEqual(encimadas, [])

    def test_biomas(self):
        with tempfile.TemporaryDirectory() as t:
            salida, _ = _generar(Path(t))
            for q in _misiones(salida):
                for tarea in q["tasks"]:
                    if tarea["type"] == "biome":
                        self.assertNotEqual(tarea["biome"], "ad_astra:infernal_venus_barrens")


    def test_celdas_comprueban_el_fluido(self):
        """Item Filters ignora el NBT de las celdas: una celda dentro de un filtro «o» valdría vacía."""
        with tempfile.TemporaryDirectory() as t:
            salida, _ = _generar(Path(t))
            texto = (salida / CAPITULO).read_text(encoding="utf-8")
            for q in _misiones(salida):
                for tarea in q["tasks"]:
                    item = tarea.get("item")
                    if isinstance(item, dict) and item["id"] == "itemfilters:or":
                        ids = [i["id"] for i in item["tag"]["items"]]
                        self.assertNotIn("techreborn:cell", ids, q["id"])
                    if isinstance(item, dict) and item["id"] == "techreborn:cell":
                        self.assertTrue(item["tag"]["fluid"], q["id"])
                        self.assertEqual(tarea.get("match_nbt"), "true", q["id"])
                        self.assertEqual(q.get("min_required_tasks"), "1", q["id"])
            self.assertIn('"techreborn:cell"', texto)

    def test_fauna_del_diseno(self):
        """El diseño pide moglers y sulfur creepers, que aparecen solos en Venus (el pygro solo sale en torres)."""
        with tempfile.TemporaryDirectory() as t:
            salida, _ = _generar(Path(t))
            matar = {tarea["entity"] for q in _misiones(salida) for tarea in q["tasks"] if tarea["type"] == "kill"}
            self.assertIn("ad_astra:mogler", matar)
            self.assertIn("ad_astra:sulfur_creeper", matar)
            self.assertNotIn("ad_astra:pygro", matar)

    def test_no_sustituye_idiomas_del_pack(self):
        """Los textos van en un archivo de idioma propio: el pack conserva los suyos intactos."""
        with tempfile.TemporaryDirectory() as t:
            salida, _ = _generar(Path(t))
            self.assertFalse((salida / "overlay/kubejs/assets/createastral").exists())
            en = _lang(salida, "en_us")
            self.assertTrue(all(k.startswith("ftbquests.") for k in en), "solo textos de misiones")

if __name__ == "__main__":
    unittest.main()

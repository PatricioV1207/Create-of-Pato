import json
import math
import re
import shutil
import tempfile
import unittest
import zipfile
from pathlib import Path

from misiones import ENTRADA_DEP, generar
from rutas import INSTANCIA, MINECRAFT_JAR, REPO
from snbt import parse

FUENTE = REPO / "fuente/misiones_cap7.json"
IDS = REPO / "fuente/ids_cap7.json"
CAPITULO = "overlay/config/ftbquests/quests/chapters/7.snbt"
TABLA = "overlay/config/ftbquests/quests/reward_tables/chapter_7.snbt"
LANG = "overlay/kubejs/assets/astralplus_misiones/lang"
AUTOPRUEBA = "dev/kubejs/server_scripts/astralplus_dev/95_misiones.js"
SALIDAS = [CAPITULO, TABLA, f"{LANG}/en_us.json", f"{LANG}/es_es.json", AUTOPRUEBA]
TABLA_CAP_5_6 = "184075C9E8247561"  # «Loot Crate: Chapter 5-6» del pack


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
            self.assertEqual(len(qs), 61)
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

    def test_mapa_compacto(self):
        """Patricio vio el mapa «muy lineal de izquierda a derecha» (55 de ancho por 9 de alto).

        Los capítulos 2 a 6 del pack son bloques compactos: de ancho a alto miden entre 0,7 y 2,3 veces.
        """
        with tempfile.TemporaryDirectory() as t:
            salida, _ = _generar(Path(t))
            qs = _misiones(salida)
        xs = [_num(q["x"]) for q in qs]
        ys = [_num(q["y"]) for q in qs]
        ancho, alto = max(xs) - min(xs), max(ys) - min(ys)
        self.assertLessEqual(ancho, 30, "el capítulo 5 del pack, uno de los grandes, mide 32 de ancho")
        self.assertLessEqual(ancho / alto, 2.0, f"{ancho:.1f} de ancho por {alto:.1f} de alto")
        self.assertGreaterEqual(ancho / alto, 0.5, f"{ancho:.1f} de ancho por {alto:.1f} de alto")

    def test_misiones_opcionales(self):
        """Misiones secundarias, como en el pack: se marcan opcionales, dan premio y nada obligatorio depende de ellas."""
        with tempfile.TemporaryDirectory() as t:
            salida, _ = _generar(Path(t))
            qs = _misiones(salida)
        opcionales = {q["id"] for q in qs if q.get("optional") == "true"}
        self.assertGreaterEqual(len(opcionales), 5)
        for q in qs:
            if q["id"] in opcionales:
                self.assertTrue(q.get("rewards"), f"{q['title']}: una opcional sin premio no la hace nadie")
            else:
                self.assertFalse(set(q.get("dependencies", [])) & opcionales,
                                 f"{q['title']}: una misión obligatoria no puede depender de una opcional")

    def test_imagenes_del_capitulo(self):
        """Como los capítulos del pack, el mapa lleva imágenes de fondo, y todas existen en el juego."""
        with tempfile.TemporaryDirectory() as t:
            salida, _ = _generar(Path(t))
            cap = parse((salida / CAPITULO).read_text(encoding="utf-8"))
        imagenes = cap.get("images", [])
        self.assertTrue(any("venus" in im["image"] for im in imagenes), "falta una imagen de Venus")
        jars = sorted((INSTANCIA / "mods").glob("*.jar"))
        if MINECRAFT_JAR.exists():
            jars.append(MINECRAFT_JAR)
        contenidos = set()
        for j in jars:
            with zipfile.ZipFile(j) as z:
                contenidos.update(n for n in z.namelist() if "/textures/" in n)
        # el pack también trae texturas propias en kubejs/assets (por ejemplo, el dibujo del portal)
        for base in (INSTANCIA / "kubejs", REPO / "overlay" / "kubejs"):
            contenidos.update(p.relative_to(base).as_posix() for p in (base / "assets").rglob("*.png"))
        for im in imagenes:
            ns, ruta = im["image"].split(":", 1)
            if ns == "minecraft" and not MINECRAFT_JAR.exists():
                continue
            self.assertIn(f"assets/{ns}/{ruta}", contenidos, im["image"])
            for campo in ("x", "y", "width", "height"):
                self.assertIn(campo, im)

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
        """El diseño pide moglers y sulfur creepers, que aparecen solos en Venus (el pygro solo sale en torres).

        Solo cuenta en las misiones obligatorias: la opcional «Asalto a la torre» sí pide pygros, en su torre.
        """
        with tempfile.TemporaryDirectory() as t:
            salida, _ = _generar(Path(t))
            matar = {tarea["entity"] for q in _misiones(salida) if q.get("optional") != "true"
                     for tarea in q["tasks"] if tarea["type"] == "kill"}
            self.assertIn("ad_astra:mogler", matar)
            self.assertIn("ad_astra:sulfur_creeper", matar)
            self.assertNotIn("ad_astra:pygro", matar)

    def test_premios_como_el_pack(self):
        """Como los capítulos 3 a 6 del pack (19-12-2026, Patricio): más de la mitad de las misiones dan premio,
        también con la caja del capítulo anterior, y la llegada al planeta da comida y experiencia."""
        with tempfile.TemporaryDirectory() as t:
            salida, _ = _generar(Path(t))
            qs = _misiones(salida)
        con_premio = [q for q in qs if q.get("rewards")]
        self.assertGreaterEqual(len(con_premio) / len(qs), 0.55)
        tablas = [r["table_id"] for q in qs for r in q.get("rewards", []) if r["type"] == "loot"]
        anterior = str(int(TABLA_CAP_5_6, 16))
        self.assertGreaterEqual(sum(str(x).rstrip("L") == anterior for x in tablas), 3,
                                "la caja del capítulo 5-6 también sale, como hacen los capítulos 3 y 4")
        llegada = next(q for q in qs if any(t["type"] == "dimension" for t in q["tasks"]))
        tipos = {r["type"] for r in llegada.get("rewards", [])}
        self.assertEqual(tipos, {"item", "xp"}, "llegar a Venus da comida y experiencia, como llegar a Marte")

    def test_caja_de_botin_variada(self):
        """La caja del capítulo es una mezcla amplia, como las del pack, y no solo materiales del capítulo 7."""
        with tempfile.TemporaryDirectory() as t:
            salida, _ = _generar(Path(t))
            tabla = parse((salida / TABLA).read_text(encoding="utf-8"))
        premios = [p["item"] if isinstance(p["item"], str) else p["item"]["id"] for p in tabla["rewards"]]
        self.assertGreaterEqual(len(premios), 50)
        del_capitulo = [p for p in premios if p.startswith("astralplus:") or "calvar" in p]
        self.assertLessEqual(len(del_capitulo) / len(premios), 0.15)
        self.assertEqual(len(premios), len(set(premios)), "cada objeto una sola vez")
        self.assertEqual(tabla.get("icon"), "ad_astra:venus_globe", "como el globo lunar y el marciano del pack")
        self.assertEqual(tabla["loot_crate"]["string_id"], "chapter_7")

    def test_iconos_poco_repetidos(self):
        """El pack repite pocas veces un icono en un capítulo; aquí, como mucho dos misiones con el mismo."""
        fuente = json.loads(FUENTE.read_text(encoding="utf-8"))
        iconos = [q["icono"] for q in fuente["misiones"] if isinstance(q["icono"], str)]
        repetidos = {i: iconos.count(i) for i in set(iconos) if iconos.count(i) > 1}
        self.assertLessEqual(max(repetidos.values(), default=1), 2, repetidos)
        self.assertLessEqual(len(repetidos), 2, repetidos)

    def test_la_singularidad_abre_el_capitulo(self):
        """19-12-2026, Patricio: la primera misión, la de la señal, lleva de icono la Astral Singularity, y ninguna
        otra la vuelve a pedir: el crafteo del Núcleo de Salto ya enseña que hace falta otra."""
        with tempfile.TemporaryDirectory() as t:
            salida, _ = _generar(Path(t))
            qs = _misiones(salida)
        propias = {q["id"] for q in qs}
        primeras = [q for q in qs if not set(q.get("dependencies", [])) & propias]
        self.assertEqual(len(primeras), 1, [q["title"] for q in primeras])
        self.assertEqual(primeras[0].get("icon"), "createastral:astral_singularity")
        piden = [q["title"] for q in qs for tarea in q["tasks"]
                 if tarea.get("item") == "createastral:astral_singularity"]
        self.assertEqual(piden, [primeras[0]["title"]])

    def test_no_sustituye_idiomas_del_pack(self):
        """Los textos van en un archivo de idioma propio: el pack conserva los suyos intactos."""
        with tempfile.TemporaryDirectory() as t:
            salida, _ = _generar(Path(t))
            self.assertFalse((salida / "overlay/kubejs/assets/createastral").exists())
            en = _lang(salida, "en_us")
            self.assertTrue(all(k.startswith("ftbquests.") for k in en), "solo textos de misiones")

if __name__ == "__main__":
    unittest.main()

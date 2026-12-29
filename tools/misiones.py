"""Genera el capítulo 7 del libro de misiones (FTB Quests) a partir de fuente/misiones_cap7.json.

Ese archivo aún no existe: las misiones de Wakanda están sin escribir. Escribe:
- overlay/config/ftbquests/quests/chapters/7.snbt (las misiones)
- overlay/config/ftbquests/quests/reward_tables/chapter_7.snbt (la caja de botín)
- overlay/kubejs/assets/astralplus_misiones/lang/{en_us,es_es}.json (solo los textos de las misiones; Minecraft
  junta los textos de todas las carpetas de idioma, así que no hace falta tocar los archivos del pack)
- dev/kubejs/server_scripts/astralplus_dev/95_misiones.js (autoprueba: existen los objetos usados)

Los IDs de FTB Quests (16 cifras hexadecimales) se guardan en fuente/ids_cap7.json, por clave.
Una clave que ya tiene ID lo conserva siempre: reordenar misiones no cambia ningún ID.

Formato de la fuente: {"capitulo": {...}, "tabla_botin": {...}, "misiones": [misión, ...]}.
El capítulo lleva titulo, icono e imagenes (lista de {imagen, x, y, ancho, alto}: dibujos de fondo del mapa,
como los planetas de los capítulos del pack). Cada misión:
  clave, etapa (1-12), x, y (posición en el mapa, colocada a mano), forma, icono,
  depende_de (claves o ENTRADA_DEP), tareas, recompensas, tamano (opcional), fragil (opcional),
  opcional (true: misión secundaria, no cuenta para terminar el capítulo),
  textos.en / textos.es con title, subtitle y description (lista de párrafos).
Tareas: {"item", "cantidad"?} · {"maquina"} · {"fluido", "cubo", "nombre", "cantidad"?} · {"alguno": [...], "nombre"}
        · {"dimension"} · {"bioma", "icono"} · {"estructura", "icono"} · {"matar", "cantidad", "icono"}
        · {"marca": true}
Recompensas: {"xp"} · {"item", "cantidad"?} · {"botin": true} (caja del capítulo 7)
             · {"botin": "capitulo_5_6"} (caja de un capítulo anterior, ver TABLAS)
La tabla de botín lleva titulo, icono, caja ({id, nombre, color}) y premios ({item, cantidad?, peso}).
"""
import json
import re
import secrets
import sys
from pathlib import Path

from rutas import INSTANCIA, REPO

ENTRADA_DEP = "0938969824F4D4CB"  # misión final del capítulo 6 (la Astral Singularity)
FUENTES = REPO / "fuente"

# Cajas de botín de otros capítulos que también se reparten, como los capítulos 3 y 4 reparten las anteriores.
TABLAS = {"capitulo_3": "48E82776955518FB", "capitulo_4": "2671EF8763519011",
          "capitulo_5_6": "184075C9E8247561"}  # «Loot Crate: Chapter 5-6»
CAPITULOS = {
    7: {"orden": 8, "tabla": 7, "textos": "astralplus_misiones", "autoprueba": "95_misiones.js"},
}


# ---------- Escritura de SNBT con el estilo de FTB Quests ----------

class D(float):
    """Número decimal (sufijo d)."""


class L(int):
    """Número largo (sufijo L)."""


class B(int):
    """Byte (sufijo b)."""


def _escribir(v, nivel: int) -> str:
    sangria = "\t" * nivel
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, D):
        return f"{float(v)}d"
    if isinstance(v, L):
        return f"{int(v)}L"
    if isinstance(v, B):
        return f"{int(v)}b"
    if isinstance(v, int):
        return str(v)
    if isinstance(v, str):
        return '"' + v.replace("\\", "\\\\").replace('"', '\\"') + '"'
    if isinstance(v, dict):
        if not v:
            return "{ }"
        dentro = "".join(f"{sangria}\t{k}: {_escribir(x, nivel + 1)}\n" for k, x in v.items())
        return "{\n" + dentro + sangria + "}"
    if isinstance(v, list):
        if not v:
            return "[ ]"
        if len(v) == 1 and isinstance(v[0], (dict, str)):
            return "[" + _escribir(v[0], nivel) + "]"
        dentro = "".join(f"{sangria}\t{_escribir(x, nivel + 1)}\n" for x in v)
        return "[\n" + dentro + sangria + "]"
    raise TypeError(f"tipo no admitido en SNBT: {type(v)}")


def escribir_snbt(v) -> bytes:
    return (_escribir(v, 0) + "\n").replace("\n", "\r\n").encode("utf-8")


# ---------- IDs ----------

def ids_del_pack(pack: Path) -> set[str]:
    ids = set()
    for f in (pack / "config/ftbquests").rglob("*.snbt"):
        ids |= set(re.findall(r'"([0-9A-F]{16})"', f.read_text(encoding="utf-8", errors="replace")))
    return ids


class Ids:
    def __init__(self, archivo: Path, pack: Path):
        self.archivo = archivo
        self.por_clave = json.loads(archivo.read_text(encoding="utf-8")) if archivo.exists() else {}
        self.ocupados = ids_del_pack(pack) | set(self.por_clave.values())
        for otro in FUENTES.glob("ids_cap*.json"):
            self.ocupados |= set(json.loads(otro.read_text(encoding="utf-8")).values())

    def __call__(self, clave: str) -> str:
        if clave not in self.por_clave:
            while True:
                # La primera cifra va de 0 a 7: así el ID cabe en un número largo con signo
                nuevo = f"{secrets.randbelow(8):X}" + secrets.token_hex(15)[:15].upper()
                if nuevo not in self.ocupados:
                    break
            self.por_clave[clave] = nuevo
            self.ocupados.add(nuevo)
        return self.por_clave[clave]

    def guardar(self) -> None:
        texto = json.dumps(dict(sorted(self.por_clave.items())), indent=2, ensure_ascii=False) + "\n"
        self.archivo.write_text(texto, encoding="utf-8", newline="\n")   # LF también en Windows


# ---------- Misiones ----------

def _item(id_: str, tag: dict | None = None):
    if tag is None:
        return id_
    return {"id": id_, "Count": B(1), "tag": tag}


def _o(items: list) -> dict:
    """Filtro de Item Filters que acepta cualquiera de los objetos (como hace el pack con las celdas)."""
    return {"id": "itemfilters:or", "Count": B(1), "tag": {"items": [
        {"id": i["id"], "Count": B(1), "tag": i["tag"]} if isinstance(i, dict) else {"id": i, "Count": B(1)}
        for i in items]}}


def _tarea(t: dict, id_: str, titulo: str | None) -> dict:
    out = {"id": id_}
    if "item" in t:
        out.update(type="item", item=_item(t["item"], t.get("nbt")))
        if t.get("nbt"):
            out["match_nbt"] = True
    elif "maquina" in t:
        out.update(type="item", item=_item("custommachinery:custom_machine_item", {"machine": t["maquina"]}),
                   match_nbt=True)
    elif "celda" in t:
        # Tarea propia y no dentro de un filtro «o»: Item Filters no mira el NBT de las celdas
        out.update(type="item", title=titulo, item=_item("techreborn:cell", {"fluid": t["celda"]}), match_nbt=True)
    elif "alguno" in t:
        out.update(type="item", title=titulo, item=_o(t["alguno"]), match_nbt=True)
    elif "dimension" in t:
        out.update(type="dimension", dimension=t["dimension"])
    elif "bioma" in t:
        out.update(type="biome", icon=t["icono"], biome=t["bioma"])
    elif "estructura" in t:
        out.update(type="structure", icon=t["icono"], structure=t["estructura"])
    elif "matar" in t:
        out.update(type="kill", icon=t["icono"], entity=t["matar"], value=L(t.get("cantidad", 1)))
        return out
    elif t.get("marca"):
        out.update(type="checkmark")
        return out
    else:
        raise ValueError(f"tarea desconocida: {t}")
    if t.get("cantidad", 1) > 1:
        out["count"] = L(t["cantidad"])
    return out


def _recompensa(r: dict, id_: str, tabla_id: str) -> dict:
    if "xp" in r:
        return {"id": id_, "type": "xp", "xp": r["xp"]}
    if "item" in r:
        out = {"id": id_, "type": "item", "item": r["item"]}
        if r.get("cantidad", 1) > 1:
            out["count"] = r["cantidad"]
        return out
    if r.get("botin"):
        tabla = tabla_id if r["botin"] is True else TABLAS[r["botin"]]
        return {"id": id_, "type": "loot", "exclude_from_claim_all": True, "table_id": L(int(tabla, 16))}
    raise ValueError(f"recompensa desconocida: {r}")


def _titulo_tarea(t: dict, idioma: str) -> str | None:
    if "celda" in t:
        return f"{t['nombre']['en']} Cell" if idioma == "en" else f"Celda de {t['nombre']['es']}"
    if "alguno" in t:
        return t["nombre"][idioma]
    return None


def _expandir(q: dict) -> list[dict]:
    """Tareas de la misión tal como van al libro.

    - Un fluido se pide en celda (con su fluido comprobado) o en cubo: dos tareas, basta con una.
    - Un objeto frágil lleva además una marca, como en el pack: basta con una de las dos.
    En ambos casos la misión no puede tener otras tareas, porque bastaría con cualquiera.
    """
    tareas = []
    for t in q["tareas"]:
        if "fluido" in t:
            n = {"cantidad": t["cantidad"]} if t.get("cantidad", 1) > 1 else {}
            tareas += [{"celda": t["fluido"], "nombre": t["nombre"], **n}, {"item": t["cubo"], **n}]
        else:
            tareas.append(t)
    if q.get("fragil"):
        tareas.append({"marca": True})
    if (q.get("fragil") or any("fluido" in t for t in q["tareas"])) and len(q["tareas"]) != 1:
        raise ValueError(f"{q['clave']}: una misión de fluido o frágil solo puede tener una tarea")
    return tareas


def _icono(icono):
    if isinstance(icono, dict) and "maquina" in icono:
        return _item("custommachinery:custom_machine_item", {"machine": icono["maquina"]})
    return icono


def _mision(q: dict, base: str, ids: Ids, claves: list[str], tabla_id: str, textos: dict, objetos: set, fluidos: set) -> dict:
    """Una misión tal como va al libro. Apunta por el camino sus textos y los objetos y fluidos que usa."""
    if not isinstance(q.get("x"), (int, float)) or not isinstance(q.get("y"), (int, float)):
        raise ValueError(f"{q['clave']}: falta su posición (x, y)")
    x, y = q["x"], q["y"]
    en, es = q["textos"]["en"], q["textos"]["es"]
    if len(en["description"]) != len(es["description"]):
        raise ValueError(f"{q['clave']}: la descripción tiene distinto número de párrafos en en y es")
    descripcion = []
    for j in range(len(en["description"])):
        if j:
            descripcion.append("")
        descripcion.append(f"{{{base}.description{2 * j}}}")
        textos["en"][f"{base}.description{2 * j}"] = en["description"][j]
        textos["es"][f"{base}.description{2 * j}"] = es["description"][j]
    for idioma, t in (("en", en), ("es", es)):
        textos[idioma][f"{base}.title"] = t["title"]
        textos[idioma][f"{base}.subtitle"] = t["subtitle"]

    out = {"title": f"{{{base}.title}}", "icon": _icono(q["icono"]), "x": D(x), "y": D(y)}
    if q.get("forma"):
        out["shape"] = q["forma"]
    out["subtitle"] = f"{{{base}.subtitle}}"
    out["description"] = descripcion
    deps = []
    for d in q["depende_de"]:
        if d == ENTRADA_DEP:
            deps.append(d)
            out["hide_dependency_lines"] = True
        elif d in claves:
            deps.append(ids(d))
        else:
            raise ValueError(f"{q['clave']}: depende de una clave que no existe: {d}")
    out["dependencies"] = deps
    if q.get("opcional"):
        out["optional"] = True
    if q.get("tamano"):
        out["size"] = D(q["tamano"])
    tareas_fuente = _expandir(q)
    if q.get("fragil") or any("fluido" in t for t in q["tareas"]):
        out["min_required_tasks"] = 1
    out["id"] = ids(q["clave"])
    tareas = []
    for i, t in enumerate(tareas_fuente):
        titulo = None
        if _titulo_tarea(t, "en"):
            titulo = f"{{{base}.tasks{i}.title}}"
            for idioma in textos:
                textos[idioma][f"{base}.tasks{i}.title"] = _titulo_tarea(t, idioma)
        tareas.append(_tarea(t, ids(f"{q['clave']}/tarea{i}"), titulo))
        objetos.update(x for x in [t.get("item"), t.get("cubo")] + t.get("alguno", []) if x)
        if "maquina" in t:
            objetos.add("custommachinery:custom_machine_item")
        if "celda" in t:
            fluidos.add(t["celda"])
            objetos.add("techreborn:cell")
    out["tasks"] = tareas
    if q.get("recompensas"):
        out["rewards"] = [_recompensa(r, ids(f"{q['clave']}/recompensa{i}"), tabla_id)
                          for i, r in enumerate(q["recompensas"])]
        objetos.update(r["item"] for r in q["recompensas"] if "item" in r)
    if isinstance(q["icono"], str):
        objetos.add(q["icono"])
    return out


def construir(fuente: dict, ids: Ids, numero: int = 7) -> tuple[dict, dict, dict[str, dict[str, str]], list[str], list[str]]:
    """Devuelve (capítulo, tabla, textos por idioma, objetos usados, fluidos usados)."""
    misiones = fuente["misiones"]
    claves = [q["clave"] for q in misiones]
    if len(set(claves)) != len(claves):
        raise ValueError("hay claves de misión repetidas")
    cap = f"ftbquests.chapter.{numero}"
    tabla_titulo = f"ftbquests.reward_tables.chapter_{numero}.title"
    tabla_id = ids("tabla_botin")
    textos = {"en": {}, "es": {}}
    objetos, fluidos = set(), set()

    cap_info = fuente["capitulo"]
    for idioma in textos:
        textos[idioma][f"{cap}.title"] = cap_info["titulo"][idioma]
        textos[idioma][tabla_titulo] = fuente["tabla_botin"]["titulo"][idioma]

    quests = [_mision(q, f"{cap}.quests{n}", ids, claves, tabla_id, textos, objetos, fluidos) for n, q in enumerate(misiones)]

    capitulo = {
        "id": ids("capitulo"),
        "group": "",
        "order_index": CAPITULOS[numero]["orden"],
        "filename": str(numero),
        "title": f"{{{cap}.title}}",
        "icon": {"id": cap_info["icono"], "Count": B(1), "tag": {}},
        "default_quest_shape": "",
        "default_hide_dependency_lines": False,
        "images": [{"x": D(im["x"]), "y": D(im["y"]), "width": D(im["ancho"]), "height": D(im["alto"]),
                    "rotation": D(0.0), "image": im["imagen"], "hover": [], "click": "", "dev": False,
                    "corner": False} for im in cap_info.get("imagenes", [])],
        "quests": quests,
    }
    premios = []
    for p in fuente["tabla_botin"]["premios"]:
        premio = {"item": p["item"]}
        if p.get("cantidad", 1) > 1:
            premio["count"] = p["cantidad"]
        premio["weight"] = p["peso"]
        premios.append(premio)
        objetos.add(p["item"])
    info_tabla = fuente["tabla_botin"]
    tabla = {
        "id": tabla_id,
        "order_index": CAPITULOS[numero]["tabla"],
        "title": f"{{{tabla_titulo}}}",
        "icon": info_tabla["icono"],
        "loot_size": 1,
        "use_title": True,
        "rewards": premios,
        # Como las cajas del pack: nombre y color propios; no cae de ningún bicho (drops a 0)
        "loot_crate": {"drops": {"boss": 0, "passive": 0, "monster": 0}, "color": info_tabla["caja"]["color"],
                       "item_name": info_tabla["caja"]["nombre"], "glow": B(1), "string_id": info_tabla["caja"]["id"]},
    }
    objetos.add(info_tabla["icono"])
    objetos.add(cap_info["icono"])
    return capitulo, tabla, textos, sorted(objetos), sorted(fluidos)


def escribir_textos(textos: dict[str, str]) -> bytes:
    """Archivo de idioma con saltos de línea CRLF, como los del pack."""
    return (json.dumps(textos, ensure_ascii=False, indent=2) + "\n").replace("\n", "\r\n").encode("utf-8")


def autoprueba(objetos: list[str], fluidos: list[str], numero: int = 7) -> str:
    lista = lambda xs: "\n".join(f'    "{x}",' for x in xs)
    return f"""// Create: Astral Plus — capítulo {numero} — autoprueba de las misiones.
// GENERADO por tools/misiones.py: no se edita a mano.
(function misionesCheck{"" if numero == 7 else numero}() {{
  const t = global.apTest;
  const objetos = [
{lista(objetos)}
  ];
  const fluidos = [
{lista(fluidos)}
  ];
  t.alCargar(() => {{
    objetos.forEach((id) => t.check(`misiones{"" if numero == 7 else numero}/objeto/${{id}}`, t.item(id)));
    fluidos.forEach((id) => t.check(`misiones{"" if numero == 7 else numero}/fluido/${{id}}`, t.fluid(id)));
  }});
}})();
"""


def generar(fuente: Path, ids: Path, pack: Path, salida: Path, numero: int = 7) -> None:
    gestor = Ids(ids, pack)
    datos = json.loads(fuente.read_text(encoding="utf-8"))
    capitulo, tabla, textos, objetos, fluidos = construir(datos, gestor, numero)
    info = CAPITULOS[numero]

    def escribir(ruta: str, contenido: bytes) -> None:
        f = salida / ruta
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_bytes(contenido)

    escribir(f"overlay/config/ftbquests/quests/chapters/{numero}.snbt", escribir_snbt(capitulo))
    escribir(f"overlay/config/ftbquests/quests/reward_tables/chapter_{numero}.snbt", escribir_snbt(tabla))
    for idioma, archivo in (("en", "en_us"), ("es", "es_es")):
        escribir(f"overlay/kubejs/assets/{info['textos']}/lang/{archivo}.json", escribir_textos(textos[idioma]))
    escribir(f"dev/kubejs/server_scripts/astralplus_dev/{info['autoprueba']}", autoprueba(objetos, fluidos, numero).encode("utf-8"))
    gestor.guardar()


if __name__ == "__main__":
    for n in CAPITULOS:
        if not (FUENTES / f"misiones_cap{n}.json").is_file():
            sys.exit(f"misiones: aún no hay fuente/misiones_cap{n}.json")
        generar(FUENTES / f"misiones_cap{n}.json", FUENTES / f"ids_cap{n}.json", INSTANCIA, REPO, n)
        print(f"misiones: capítulo {n} generado")
    sys.exit(0)

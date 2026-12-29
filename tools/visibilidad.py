"""Qué capítulos del libro de misiones se ven, según las misiones completas.

Copia la regla de FTB Quests 1802.3.15 (Quest.isVisible y Chapter.isVisible, leídas del jar del pack):

- Una misión `invisible` que no está completa no se ve.
- Sin dependencias, se ve.
- Con `hide: true`, se ve solo si todas sus dependencias están completas.
- Si no, se ve si alguna de sus dependencias se ve (y así hacia atrás).
- Un capítulo se ve si se ve alguna de sus misiones.

Sirve para saber qué hay que completar para que un capítulo nuevo salga en el libro.
"""
from pathlib import Path

import snbt


def leer_capitulos(*carpetas: Path) -> dict:
    """{nombre del archivo sin .snbt: capítulo}. Una carpeta posterior reemplaza los archivos con el mismo nombre."""
    capitulos = {}
    for carpeta in carpetas:
        for f in sorted(Path(carpeta).glob("*.snbt")):
            capitulos[f.stem] = snbt.parse(f.read_text(encoding="utf-8"))
    return capitulos


def capitulos_visibles(capitulos: dict, completas: set) -> list[str]:
    misiones = {}
    for capitulo in capitulos.values():
        for m in capitulo.get("quests", []):
            misiones[m["id"]] = m
    memoria = {}

    def visible(id_):
        if id_ in memoria:
            return memoria[id_]
        memoria[id_] = False  # corta los ciclos
        m = misiones.get(id_)
        if m is None:
            return False
        deps = m.get("dependencies", [])
        if m.get("invisible") == "true" and id_ not in completas:
            r = False
        elif not deps:
            r = True
        elif m.get("hide") == "true":
            r = all(d in completas for d in deps)
        else:
            r = any(visible(d) for d in deps)
        memoria[id_] = r
        return r

    return sorted(nombre for nombre, capitulo in capitulos.items()
                  if any(visible(m["id"]) for m in capitulo.get("quests", [])))

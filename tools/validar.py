"""Revisión de los archivos del overlay sin abrir el juego. Sale con 0 si todo está bien."""
import hashlib
import json
import sys
from pathlib import Path


def comprobar_json(raiz: Path, instancia: Path) -> list[str]:
    errores = []
    for f in sorted((raiz / "overlay").rglob("*.json")):
        try:
            json.loads(f.read_text(encoding="utf-8"))
        except (ValueError, UnicodeDecodeError) as e:
            errores.append(f"JSON mal formado: {f.relative_to(raiz)}: {e}")
    return errores


def _necesita_crlf(f: Path) -> bool:
    return f.suffix == ".snbt" or (f.suffix == ".json" and f.parent.name == "lang")


def comprobar_formato(raiz: Path, instancia: Path) -> list[str]:
    errores = []
    for f in sorted((raiz / "overlay").rglob("*")):
        if not f.is_file() or not _necesita_crlf(f):
            continue
        datos = f.read_bytes()
        if datos.replace(b"\r\n", b"").count(b"\n"):
            errores.append(f"Faltan saltos CRLF: {f.relative_to(raiz)}")
        if f.suffix == ".snbt" and any(l.startswith(b" ") for l in datos.split(b"\r\n")):
            errores.append(f"Sangría con espacios en vez de tabuladores: {f.relative_to(raiz)}")
    return errores


def comprobar_originales(raiz: Path, instancia: Path) -> list[str]:
    errores = []
    originales = json.loads((raiz / "tools/originales.json").read_text())
    for rel, sha in sorted(originales.items()):
        f = instancia / rel
        if not f.is_file():
            errores.append(f"Falta en el pack el archivo original: {rel}")
        elif hashlib.sha256(f.read_bytes()).hexdigest() != sha:
            errores.append(f"El original del pack ha cambiado (¿nueva versión?): {rel}")
    return errores


COMPROBACIONES = [comprobar_json, comprobar_formato, comprobar_originales]


def validar(raiz: Path, instancia: Path | None = None) -> list[str]:
    if instancia is None:
        from rutas import INSTANCIA as instancia
    errores = []
    for comprobar in COMPROBACIONES:
        errores += comprobar(raiz, instancia)
    return errores


if __name__ == "__main__":
    from rutas import REPO
    errores = validar(REPO)
    for e in errores:
        print("ERROR:", e)
    print(f"validar: {len(errores)} errores")
    sys.exit(1 if errores else 0)

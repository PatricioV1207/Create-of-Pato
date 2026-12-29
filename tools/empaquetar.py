"""Crea el zip que descargan los jugadores: el contenido de overlay/, el jar de cada mod nuestro (mod_*/) e INSTALAR.md.

De cada mod va la versión que dice su fabric.mod.json, ya compilada en overlay/mods/ o en dist/pruebas/; si falta, se para.
No incluye dev/ (la autoprueba solo va en la copia de pruebas) ni los mods de otras personas.
Uso: python3 tools/empaquetar.py <versión>   →   dist/create-astral-plus-<versión>.zip
Para publicarlo se deja en descargas/ y se enlaza en README.md.
"""
import json
import sys
import zipfile
from pathlib import Path

from rutas import REPO


def contenido(raiz: Path) -> dict[str, Path]:
    """{ruta dentro del perfil: archivo}"""
    overlay = raiz / "overlay"
    d = {f.relative_to(overlay).as_posix(): f for f in sorted(overlay.rglob("*")) if f.is_file() and f.name != ".DS_Store"}
    for m in sorted(raiz.glob("mod_*/recursos/fabric.mod.json")):
        version = json.loads(m.read_text(encoding="utf-8"))["version"]
        jar = f"astralplus-{m.parent.parent.name.removeprefix('mod_')}-{version}.jar"
        hay = [p for p in (overlay / "mods" / jar, raiz / "dist/pruebas" / jar) if p.exists()]
        if not hay:
            raise SystemExit(f"falta compilar {jar}")
        d[f"mods/{jar}"] = hay[0]
    return d


def empaquetar(raiz: Path, version: str, destino: Path | None = None) -> Path:
    archivos = contenido(raiz)
    destino = destino or raiz / "dist"
    destino.mkdir(parents=True, exist_ok=True)
    zip_ = destino / f"create-astral-plus-{version}.zip"
    with zipfile.ZipFile(zip_, "w", zipfile.ZIP_DEFLATED) as z:
        for nombre, f in sorted(archivos.items()):
            z.write(f, nombre)
        z.write(raiz / "INSTALAR.md", "INSTALAR.md")
    return zip_


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("uso: python3 tools/empaquetar.py <versión>")
    print(empaquetar(REPO, sys.argv[1]))

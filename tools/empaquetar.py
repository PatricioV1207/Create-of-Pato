"""Crea el zip que se instala en el servidor y en cada cliente: el contenido de overlay/ más INSTALAR.md.

No incluye dev/ (la autoprueba solo va en la copia de pruebas).
Uso: python3 tools/empaquetar.py <versión>   →   dist/create-astral-plus-cap7-<versión>.zip
"""
import sys
import zipfile
from pathlib import Path

from rutas import REPO


def empaquetar(raiz: Path, version: str, destino: Path | None = None) -> Path:
    destino = destino or raiz / "dist"
    destino.mkdir(parents=True, exist_ok=True)
    zip_ = destino / f"create-astral-plus-cap7-{version}.zip"
    overlay = raiz / "overlay"
    with zipfile.ZipFile(zip_, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(overlay.rglob("*")):
            if f.is_file() and f.name != ".DS_Store":
                z.write(f, f.relative_to(overlay).as_posix())
        z.write(raiz / "INSTALAR.md", "INSTALAR.md")
    return zip_


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("uso: python3 tools/empaquetar.py <versión>")
    print(empaquetar(REPO, sys.argv[1]))

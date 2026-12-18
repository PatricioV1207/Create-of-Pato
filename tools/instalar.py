"""Copia el overlay (y las autopruebas de dev/) sobre una instancia o servidor."""
import argparse
import shutil
from pathlib import Path


def _copiar_arbol(origen: Path, destino: Path) -> list[Path]:
    escritos = []
    if not origen.is_dir():
        return escritos
    for f in sorted(origen.rglob("*")):
        if f.is_file() and f.name != ".DS_Store":
            d = destino / f.relative_to(origen)
            d.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(f, d)
            escritos.append(d)
    return escritos


def instalar(origen: Path, destino: Path, dev: bool, overlay: bool = True) -> list[Path]:
    escritos = []
    if overlay:
        escritos += _copiar_arbol(origen / "overlay", destino)
    if dev:
        escritos += _copiar_arbol(origen / "dev", destino)
    return escritos


if __name__ == "__main__":
    from rutas import REPO
    p = argparse.ArgumentParser(description="Instala el overlay del capítulo 7")
    p.add_argument("--destino", required=True, type=Path)
    p.add_argument("--dev", action="store_true", help="instalar también las autopruebas")
    a = p.parse_args()
    n = instalar(REPO, a.destino, a.dev)
    print(f"{len(n)} archivos copiados en {a.destino}")

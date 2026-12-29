"""Compila el mod del Vibranium Suit (mod_traje/) igual que el del guardián (tools/jefe/compilar.py).

Está en pruebas: el jar sale en dist/pruebas/, a propósito fuera de overlay/.
Uso: py tools/traje/compilar.py   →   dist/pruebas/astralplus-traje-<versión>.jar"""
import importlib.util
import json
import os
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import rutas  # noqa: E402

# Se carga con otro nombre: los dos archivos se llaman igual
_f = importlib.util.spec_from_file_location("compilar_jefe", Path(__file__).resolve().parent.parent / "jefe/compilar.py")
jefe = importlib.util.module_from_spec(_f)
_f.loader.exec_module(jefe)

FUENTE = rutas.REPO / "mod_traje"
CACHE = rutas.REPO / "dist/cache-traje"
PRUEBAS = rutas.CURSEFORGE / "Instances/Create Astral PRUEBAS/mods"
_legible = jefe.legible


def legible() -> Path:
    """Lo mismo que usa el guardián, más Ad Astra, Per Aspera y su biblioteca de energía, todo con nombres legibles.
    Va en un solo jar porque el traje hereda del Jet Suit y el traductor necesita ver a toda la familia."""
    f = CACHE / "legible.jar"
    if not f.exists():
        base = _legible()
        CACHE.mkdir(parents=True, exist_ok=True)
        suyos = [next(PRUEBAS.glob(n)) for n in ("ad_astra-fabric-*.jar", "per_aspera-*.jar")]
        energia = CACHE / "energia.jar"
        with zipfile.ZipFile(suyos[0]) as z:
            energia.write_bytes(z.read(next(n for n in z.namelist() if n.startswith("META-INF/jars/energy-"))))
        interno = next(p for p in jefe.mod_rei.classpath() if p.name == "client-intermediary.jar")
        jefe.traducir("intermediary", "named", CACHE / "astra.jar", interno, *suyos, energia)
        tmp, hay = CACHE / "legible.tmp", set()
        with zipfile.ZipFile(tmp, "w", zipfile.ZIP_STORED) as w:
            for j in (CACHE / "astra.jar", base):
                with zipfile.ZipFile(j) as z:
                    for n in z.namelist():
                        if n.endswith(".class") and n not in hay:
                            hay.add(n)
                            w.writestr(n, z.read(n))
        os.replace(tmp, f)
    return f


def version() -> str:
    return json.loads((FUENTE / "recursos/fabric.mod.json").read_text(encoding="utf-8"))["version"]


def compilar(destino: Path = None, fuente: Path = FUENTE) -> Path:
    jefe.FUENTE, jefe.legible = fuente, legible
    destino = destino or rutas.REPO / f"dist/pruebas/astralplus-traje-{version()}.jar"
    destino.parent.mkdir(parents=True, exist_ok=True)
    return jefe.compilar(destino)


if __name__ == "__main__":
    print(compilar())

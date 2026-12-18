"""Revisa (solo lectura) una copia de un mundo antes de instalar el capítulo 7.

Venus pasa de −270 °C a 464 °C: nadie debe estar allí al actualizar.
Uso: python3 tools/revisar_mundo.py <carpeta_del_mundo>
"""
import gzip
import sys
from pathlib import Path


def revisar(carpeta_mundo: Path) -> dict:
    region = carpeta_mundo / "dimensions/ad_astra/venus/region"
    regiones = sorted(p.name for p in region.glob("*.mca")) if region.is_dir() else []
    jugadores = []
    datos = carpeta_mundo / "playerdata"
    for f in sorted(datos.glob("*.dat")) if datos.is_dir() else []:
        try:
            contenido = gzip.decompress(f.read_bytes())
        except (OSError, EOFError):
            continue
        i = contenido.find(b"\x08\x00\x09Dimension")
        if i < 0:
            continue
        i += 12
        largo = int.from_bytes(contenido[i:i + 2], "big")
        if contenido[i + 2:i + 2 + largo] == b"ad_astra:venus":
            jugadores.append(f.stem)
    return {"regiones_venus": regiones, "jugadores_en_venus": jugadores}


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    r = revisar(Path(sys.argv[1]))
    print(f"Zonas de Venus ya generadas: {len(r['regiones_venus'])} archivos de región")
    for j in r["jugadores_en_venus"]:
        print(f"ATENCIÓN: el jugador {j} está en Venus; que salga antes de actualizar")
    if not r["jugadores_en_venus"]:
        print("Nadie está en Venus.")

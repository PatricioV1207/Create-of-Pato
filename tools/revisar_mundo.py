"""Revisa (solo lectura) una copia de un mundo antes de instalar el capítulo 7.

Con el capítulo 7, Venus pasa de −270 °C a 464 °C y su órbita deja de ser la «órbita» del Viejo Mundo.
Antes de actualizar:
- nadie debe estar en Venus ni en la órbita de Venus;
- nadie debe tener la cama (punto de reaparición) en Venus o en su órbita;
- quien tenga construcciones en la órbita de Venus debe sacar sus cosas, porque ya no se podrá volver.

Uso: python3 tools/revisar_mundo.py <carpeta_del_mundo>
"""
import gzip
import sys
from pathlib import Path

VENUS = "ad_astra:venus"
ORBITA = "ad_astra:venus_orbit"


class NBTRoto(ValueError):
    pass


def textos_de_la_raiz(datos: bytes) -> dict[str, str]:
    """Lee un archivo NBT ya descomprimido y devuelve las etiquetas de texto de su compuesto raíz."""
    pos = 0

    def leer(n: int) -> bytes:
        nonlocal pos
        if n < 0 or pos + n > len(datos):
            raise NBTRoto("archivo NBT cortado")
        trozo = datos[pos:pos + n]
        pos += n
        return trozo

    def numero(n: int) -> int:
        return int.from_bytes(leer(n), "big", signed=True)

    def cadena() -> str:
        return leer(numero(2) & 0xFFFF).decode("utf-8", "replace")

    def saltar(tipo: int) -> None:
        fijos = {1: 1, 2: 2, 3: 4, 4: 8, 5: 4, 6: 8}
        if tipo in fijos:
            leer(fijos[tipo])
        elif tipo == 7:
            leer(numero(4))
        elif tipo == 8:
            cadena()
        elif tipo == 9:
            interno, n = leer(1)[0], numero(4)
            for _ in range(n):
                saltar(interno)
        elif tipo == 10:
            while (t := leer(1)[0]) != 0:
                cadena()
                saltar(t)
        elif tipo == 11:
            leer(4 * numero(4))
        elif tipo == 12:
            leer(8 * numero(4))
        else:
            raise NBTRoto(f"tipo de etiqueta desconocido: {tipo}")

    if leer(1)[0] != 10:
        raise NBTRoto("la raíz no es un compuesto")
    cadena()
    textos = {}
    while (t := leer(1)[0]) != 0:
        clave = cadena()
        if t == 8:
            textos[clave] = cadena()
        else:
            saltar(t)
    return textos


def _regiones(carpeta_mundo: Path, dimension: str) -> list[str]:
    espacio, nombre = dimension.split(":")
    region = carpeta_mundo / "dimensions" / espacio / nombre / "region"
    return sorted(p.name for p in region.glob("*.mca")) if region.is_dir() else []


def revisar(carpeta_mundo: Path) -> dict:
    resultado = {
        "regiones_venus": _regiones(carpeta_mundo, VENUS),
        "regiones_orbita": _regiones(carpeta_mundo, ORBITA),
        "jugadores_en_venus": [],
        "jugadores_en_orbita": [],
        "camas_en_venus": [],
    }
    datos = carpeta_mundo / "playerdata"
    for f in sorted(datos.glob("*.dat")) if datos.is_dir() else []:
        try:
            etiquetas = textos_de_la_raiz(gzip.decompress(f.read_bytes()))
        except (OSError, EOFError, NBTRoto):
            continue
        dimension = etiquetas.get("Dimension")
        if dimension == VENUS:
            resultado["jugadores_en_venus"].append(f.stem)
        elif dimension == ORBITA:
            resultado["jugadores_en_orbita"].append(f.stem)
        if etiquetas.get("SpawnDimension") in (VENUS, ORBITA):
            resultado["camas_en_venus"].append(f.stem)
    return resultado


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    r = revisar(Path(sys.argv[1]))
    print(f"Zonas de Venus ya generadas: {len(r['regiones_venus'])} archivos de región "
          "(ahí no saldrá mena de Calvar; hay que explorar terreno nuevo)")
    if r["regiones_orbita"]:
        print(f"AVISO: la órbita de Venus tiene {len(r['regiones_orbita'])} archivos de región. Si alguien construyó "
              "allí (estación, cofres), que saque sus cosas antes de actualizar: después no se podrá volver.")
    for j in r["jugadores_en_venus"]:
        print(f"ATENCIÓN: el jugador {j} está en Venus; que salga antes de actualizar")
    for j in r["jugadores_en_orbita"]:
        print(f"ATENCIÓN: el jugador {j} está en la órbita de Venus; que salga antes de actualizar")
    for j in r["camas_en_venus"]:
        print(f"ATENCIÓN: el jugador {j} tiene la cama en Venus o en su órbita; que la cambie antes de actualizar")
    if not (r["jugadores_en_venus"] or r["jugadores_en_orbita"] or r["camas_en_venus"]):
        print("Nadie está en Venus ni en su órbita, y nadie tiene la cama allí.")
    sys.exit(1 if (r["jugadores_en_venus"] or r["jugadores_en_orbita"] or r["camas_en_venus"]) else 0)

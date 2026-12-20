"""Torre pygro de Venus con guardias y botín propios de Venus.

Lee la torre del mod (data/ad_astra/structures/venus_tower.nbt, dentro del jar de Ad Astra) y escribe una copia en
overlay/kubejs/data/ad_astra/structures/venus_tower.nbt. KubeJS carga sus datos por encima de los del mod, así que
el juego usa la copia. No se sustituye ningún archivo del pack.

Cambios (Patricio, 19-12-2026: «salen los mismos enemigos que en Marte» y «los cofres dan cosas de la Luna»):
- Los 5 cofres usaban «minecraft:loot», la tabla de los meteoritos de la Luna. Ahora usan astralplus:chests/venus_tower.
- Los 7 pygros sin arma pasan a ser pygros brutos con hacha de oro. El bruto de Ad Astra no sale en ningún otro sitio.
- Los 4 moglers (también viven en Marte) pasan a ser moglers zombificados.
A los guardias cambiados se les quitan la vida y los atributos guardados del pygro o del mogler, para que usen los
suyos (si no, un bruto tendría 16 de vida y 5 de daño, los de un pygro).

Uso: python3 tools/torres.py
"""
import sys
import zipfile
from pathlib import Path

import nbt
from rutas import INSTANCIA, REPO

ORIGEN = "data/ad_astra/structures/venus_tower.nbt"
DESTINO = "overlay/kubejs/data/ad_astra/structures/venus_tower.nbt"
BOTIN = "astralplus:chests/venus_tower"


def _sin_arma(guardia: dict) -> bool:
    manos = guardia.get("HandItems", (nbt.LISTA, (nbt.COMPUESTO, [])))[1][1]
    return not manos or "id" not in manos[0]


def _cambiar(guardia: dict, nuevo_id: str) -> None:
    guardia["id"] = nbt.texto(nuevo_id)
    guardia.pop("Health", None)
    guardia.pop("Attributes", None)


def transformar(raiz: dict) -> dict:
    for bloque in raiz["blocks"][1][1]:
        datos = bloque.get("nbt", (nbt.COMPUESTO, {}))[1]
        if "LootTable" in datos:
            datos["LootTable"] = nbt.texto(BOTIN)
    for entidad in raiz["entities"][1][1]:
        guardia = entidad["nbt"][1]
        tipo = guardia["id"][1]
        if tipo == "ad_astra:pygro" and _sin_arma(guardia):
            _cambiar(guardia, "ad_astra:pygro_brute")
            hacha = {"id": nbt.texto("minecraft:golden_axe"), "Count": (nbt.BYTE, 1)}
            guardia["HandItems"][1][1][0] = hacha
        elif tipo == "ad_astra:mogler":
            _cambiar(guardia, "ad_astra:zombified_mogler")
    return raiz


def generar(instancia: Path = INSTANCIA, salida: Path = REPO) -> Path:
    jar = next((instancia / "mods").glob("ad_astra-fabric-*.jar"))
    raiz = transformar(nbt.leer(zipfile.ZipFile(jar).read(ORIGEN)))
    destino = salida / DESTINO
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_bytes(nbt.escribir(raiz))
    return destino


if __name__ == "__main__":
    escrito = generar()
    print(f"torres: {escrito.relative_to(REPO).as_posix()}")
    sys.exit(0)

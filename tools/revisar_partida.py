"""Lee los registros de una partida de un jugador y resume la autoprueba del capítulo 7.

Uso: python3 tools/revisar_partida.py [carpeta_de_la_instancia]
"""
import sys
from pathlib import Path

from servidor import MARCA, errores_astralplus, resumenes


def _leer(p: Path) -> str:
    return p.read_text(encoding="utf-8", errors="replace") if p.is_file() else ""


def revisar(instancia: Path) -> dict:
    server = _leer(instancia / "logs/kubejs/server.txt")
    errores = []
    for nombre in ("logs/kubejs/startup.txt", "logs/kubejs/server.txt",
                   "logs/kubejs/client.txt", "logs/latest.log"):
        errores += [f"{nombre}: {l.strip()}" for l in errores_astralplus(_leer(instancia / nombre))]
    r = {
        "resumenes": resumenes(server),
        "fallos": [l.strip() for l in server.splitlines() if MARCA + " FAIL" in l],
        "errores": errores,
    }
    r["ok"] = bool(r["resumenes"]) and all(f == 0 for _, f in r["resumenes"]) and not errores
    return r


if __name__ == "__main__":
    from rutas import PRUEBAS_INSTANCIA
    inst = Path(sys.argv[1]) if len(sys.argv) > 1 else PRUEBAS_INSTANCIA
    r = revisar(inst)
    for l in r["fallos"]:
        print("FALLO:", l)
    for l in r["errores"]:
        print("ERROR:", l)
    print(f"Resúmenes de la autoprueba: {r['resumenes'] or 'ninguno (¿se abrió el mundo?)'}")
    print("PARTIDA:", "OK" if r["ok"] else "REVISAR")
    sys.exit(0 if r["ok"] else 1)

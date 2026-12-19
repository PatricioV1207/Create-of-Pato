"""Rutas del proyecto, en Mac y en Windows. Se pueden cambiar con variables de entorno:

- ASTRALPLUS_CURSEFORGE: carpeta «minecraft» de CurseForge (la que tiene Instances/ e Install/).
- ASTRALPLUS_INSTANCIA, ASTRALPLUS_PRUEBAS_INSTANCIA: el perfil original y su copia de pruebas.
- ASTRALPLUS_PRUEBAS: carpeta del servidor de pruebas (ya no se usa).
- ASTRALPLUS_JAVA17: el programa java que se usa para revisar los scripts.
"""
import os
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent


def calcular(sistema: str, home, env, existe=lambda p: Path(p).exists()) -> dict:
    """sistema es os.name ("nt" en Windows, "posix" en Mac); home, la carpeta del usuario."""
    ruta = type(home)
    if "ASTRALPLUS_CURSEFORGE" in env:
        curseforge = ruta(env["ASTRALPLUS_CURSEFORGE"])
    elif sistema == "nt":
        curseforge = home / "curseforge" / "minecraft"           # lo que pone CurseForge en Windows
    else:
        curseforge = home / "Documents" / "curseforge" / "minecraft"
    if sistema == "nt":
        candidatos = [curseforge / "Install" / "java" / "java-runtime-gamma" / "bin" / "java.exe"]
    else:
        # En Mac con chip Apple, el Java de CurseForge es arm64; este es el Java 17 del sistema
        candidatos = [ruta("/Library/Java/JavaVirtualMachines/temurin-17.jdk/Contents/Home/bin/java")]
    java = env.get("ASTRALPLUS_JAVA17") or next((str(c) for c in candidatos if existe(c)), "java")
    pruebas = ruta(env.get("ASTRALPLUS_PRUEBAS", curseforge / "pruebas"))
    return {
        "CURSEFORGE": curseforge,
        "INSTANCIA": ruta(env.get("ASTRALPLUS_INSTANCIA", curseforge / "Instances" / "Create_ Astral")),
        "PRUEBAS_INSTANCIA": ruta(env.get("ASTRALPLUS_PRUEBAS_INSTANCIA",
                                          curseforge / "Instances" / "Create Astral PRUEBAS")),
        "PRUEBAS": pruebas,
        "SERVIDOR": pruebas / "servidor",
        "MINECRAFT_JAR": curseforge / "Install" / "versions" / "1.18.2" / "1.18.2.jar",
        "JAVA17": java,
    }


_r = calcular(os.name, Path.home(), os.environ)
CURSEFORGE = _r["CURSEFORGE"]
INSTANCIA = _r["INSTANCIA"]
PRUEBAS_INSTANCIA = _r["PRUEBAS_INSTANCIA"]
PRUEBAS = _r["PRUEBAS"]
SERVIDOR = _r["SERVIDOR"]
MINECRAFT_JAR = _r["MINECRAFT_JAR"]
JAVA17 = _r["JAVA17"]

"""Rutas del proyecto, en Mac y en Windows. Se pueden cambiar con variables de entorno:

- ASTRALPLUS_CURSEFORGE: carpeta «minecraft» de CurseForge (la que tiene Instances/ e Install/).
- ASTRALPLUS_INSTANCIA, ASTRALPLUS_PRUEBAS_INSTANCIA: el perfil original y su copia de pruebas.
- ASTRALPLUS_PRUEBAS: carpeta del servidor de pruebas (ya no se usa).
- ASTRALPLUS_JAVA17: el programa java que se usa para revisar los scripts. Tiene que ser un JDK 17
  (trae el compilador que hace falta para leer RevisarJs.java); el Java de CurseForge no sirve.
"""
import os
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent


def _subcarpetas(carpeta) -> list[str]:
    p = Path(carpeta)
    return [h.name for h in p.iterdir()] if p.is_dir() else []


def calcular(sistema: str, home, env, existe=lambda p: Path(p).exists(), listar=_subcarpetas) -> dict:
    """sistema es os.name ("nt" en Windows, "posix" en Mac); home, la carpeta del usuario.
    existe y listar se pueden cambiar en las pruebas para no depender de este PC."""
    ruta = type(home)
    if "ASTRALPLUS_CURSEFORGE" in env:
        curseforge = ruta(env["ASTRALPLUS_CURSEFORGE"])
    elif sistema == "nt":
        curseforge = home / "curseforge" / "minecraft"           # lo que pone CurseForge en Windows
    else:
        curseforge = home / "Documents" / "curseforge" / "minecraft"
    if sistema == "nt":
        # Un JDK 17 de Temurin, instalado solo para el usuario o para todo el PC. El Java de CurseForge
        # es un JRE: no trae el compilador y RevisarJs.java no arranca con él.
        carpetas = [home / "AppData" / "Local" / "Programs" / "Eclipse Adoptium",
                    ruta("C:/Program Files/Eclipse Adoptium")]
        candidatos = [c / n / "bin" / "java.exe" for c in carpetas
                      for n in sorted(listar(c), reverse=True) if n.startswith("jdk-17")]
    else:
        # En Mac con chip Apple, el Java de CurseForge es arm64; este es el Java 17 del sistema
        candidatos = [ruta("/Library/Java/JavaVirtualMachines/temurin-17.jdk/Contents/Home/bin/java")]
    java = env.get("ASTRALPLUS_JAVA17") or next((str(c) for c in candidatos if existe(c)), "java")
    pruebas = ruta(env.get("ASTRALPLUS_PRUEBAS", curseforge / "pruebas"))
    # CurseForge llamó al perfil «Create_ Astral» en el Mac y «Create Astral» en el Windows de Patricio
    perfiles = [curseforge / "Instances" / nombre for nombre in ("Create_ Astral", "Create Astral")]
    instancia = next((p for p in perfiles if existe(p)), perfiles[0])
    return {
        "CURSEFORGE": curseforge,
        "INSTANCIA": ruta(env.get("ASTRALPLUS_INSTANCIA", instancia)),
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

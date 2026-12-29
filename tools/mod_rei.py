"""Piezas comunes para compilar los mods del proyecto sin Gradle ni descargas (las usan tools/jefe, traje, refineria y wakanda).

javac compila contra lo que ya está en el PC: el Minecraft que Fabric deja con sus nombres intermedios
(«.fabric/remappedJars» del perfil), las bibliotecas de Minecraft que instaló CurseForge y los mods del perfil.
Los mods de Fabric usan esos mismos nombres intermedios, así que el jar funciona en el juego tal cual.

Los jar salen siempre iguales (fechas fijas y orden fijo), así una prueba comprueba que están al día con la fuente.
El nombre del archivo viene del mod de REI del capítulo 7 antiguo, que ya no existe.
"""
import json
import shutil
import zipfile
from pathlib import Path

from rutas import CURSEFORGE, INSTANCIA, JAVA17

FECHA = (2026, 12, 19, 0, 0, 0)


def javac() -> Path | None:
    """El compilador del JDK 17 de rutas.py, o None si no hay."""
    java = Path(JAVA17)
    if not java.is_absolute():
        encontrado = shutil.which(JAVA17)
        java = Path(encontrado) if encontrado else java
    candidato = java.with_name("javac.exe" if java.suffix == ".exe" else "javac")
    return candidato if candidato.is_file() else None


def classpath(instancia: Path = INSTANCIA, curseforge: Path = CURSEFORGE) -> list[Path]:
    """Minecraft con nombres intermedios, sus bibliotecas y los mods del perfil (solo se leen)."""
    minecraft = sorted((instancia / ".fabric" / "remappedJars").glob("minecraft-1.18.2-*/client-intermediary.jar"))
    if not minecraft:
        return []
    version = json.loads((curseforge / "Install/versions/1.18.2/1.18.2.json").read_text(encoding="utf-8"))
    bibliotecas = []
    for b in version["libraries"]:
        ruta = b.get("downloads", {}).get("artifact", {}).get("path")
        if ruta and (curseforge / "Install/libraries" / ruta).is_file():
            bibliotecas.append(curseforge / "Install/libraries" / ruta)
    # processedMods: las bibliotecas que los mods llevan dentro (p. ej. la geometría de REI), ya sacadas por Fabric
    metidas = sorted((instancia / ".fabric" / "processedMods").glob("*.jar"))
    return [minecraft[-1], *bibliotecas, *sorted((instancia / "mods").glob("*.jar")), *metidas]


def se_puede_compilar() -> bool:
    return javac() is not None and bool(classpath())


def _escribir_jar(destino: Path, archivos: dict[str, bytes]) -> None:
    destino.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(destino, "w", zipfile.ZIP_DEFLATED) as z:
        for nombre in sorted(archivos):
            info = zipfile.ZipInfo(nombre, FECHA)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            z.writestr(info, archivos[nombre])

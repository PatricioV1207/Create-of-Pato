"""Compila el mod de REI del capítulo 7 (carpeta mod/) sin Gradle ni descargas.

javac compila contra lo que ya está en el PC: el Minecraft que Fabric deja con sus nombres intermedios
(«.fabric/remappedJars» del perfil), las bibliotecas de Minecraft que instaló CurseForge y los mods del
perfil (REI, Custom Machinery, TechReborn…). Los mods de Fabric usan esos mismos nombres intermedios, así
que el jar funciona en el juego tal cual.

El jar sale siempre igual (fechas fijas y orden fijo), así una prueba comprueba que está al día con la fuente.
Uso: py tools/mod_rei.py   →   overlay/mods/astralplus-rei-<versión>.jar
"""
import json
import shutil
import subprocess
import tempfile
import zipfile
from pathlib import Path

from rutas import CURSEFORGE, INSTANCIA, JAVA17, REPO

VERSION = "1.0.0"
FUENTE = REPO / "mod"
JAR = REPO / "overlay" / "mods" / f"astralplus-rei-{VERSION}.jar"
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


def compilar(destino: Path = JAR) -> Path:
    compilador = javac()
    cp = classpath()
    if not compilador or not cp:
        raise SystemExit("Hace falta un JDK 17 (ver rutas.py) y el perfil del pack abierto al menos una vez.")
    fuentes = sorted((FUENTE / "src").rglob("*.java"))
    with tempfile.TemporaryDirectory() as tmp:
        clases = Path(tmp) / "clases"
        # Un archivo de argumentos: en Windows la línea de órdenes no admite un classpath tan largo
        argumentos = Path(tmp) / "javac.txt"
        lineas = ["-encoding", "UTF-8", "--release", "17", "-nowarn", "-proc:none", "-d", str(clases),
                  "-cp", ";".join(map(str, cp)) if compilador.suffix == ".exe" else ":".join(map(str, cp)),
                  *map(str, fuentes)]
        argumentos.write_text("\n".join(f'"{l}"'.replace("\\", "/") for l in lineas), encoding="utf-8")
        hecho = subprocess.run([str(compilador), f"@{argumentos}"], capture_output=True, text=True, encoding="utf-8")
        if hecho.returncode != 0:
            raise SystemExit("javac falló:\n" + hecho.stdout + hecho.stderr)
        archivos = {f.relative_to(clases).as_posix(): f.read_bytes() for f in clases.rglob("*.class")}
    recursos = FUENTE / "recursos"
    for f in recursos.rglob("*"):
        if f.is_file():
            archivos[f.relative_to(recursos).as_posix()] = f.read_bytes()
    _escribir_jar(destino, archivos)
    return destino


if __name__ == "__main__":
    print(compilar())

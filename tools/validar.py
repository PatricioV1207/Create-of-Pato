"""Revisión de los archivos del overlay sin abrir el juego. Sale con 0 si todo está bien."""
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path


def comprobar_json(raiz: Path, instancia: Path) -> list[str]:
    errores = []
    for f in sorted((raiz / "overlay").rglob("*.json")):
        try:
            json.loads(f.read_text(encoding="utf-8"))
        except (ValueError, UnicodeDecodeError) as e:
            errores.append(f"JSON mal formado: {f.relative_to(raiz)}: {e}")
    return errores


def _necesita_crlf(f: Path) -> bool:
    return f.suffix == ".snbt" or (f.suffix == ".json" and f.parent.name == "lang")


def comprobar_formato(raiz: Path, instancia: Path) -> list[str]:
    errores = []
    for f in sorted((raiz / "overlay").rglob("*")):
        if not f.is_file() or not _necesita_crlf(f):
            continue
        datos = f.read_bytes()
        if datos.replace(b"\r\n", b"").count(b"\n"):
            errores.append(f"Faltan saltos CRLF: {f.relative_to(raiz)}")
        if f.suffix == ".snbt" and any(l.startswith(b" ") for l in datos.split(b"\r\n")):
            errores.append(f"Sangría con espacios en vez de tabuladores: {f.relative_to(raiz)}")
    return errores


def comprobar_originales(raiz: Path, instancia: Path) -> list[str]:
    errores = []
    originales = json.loads((raiz / "tools/originales.json").read_text())
    for rel, sha in sorted(originales.items()):
        f = instancia / rel
        if not f.is_file():
            errores.append(f"Falta en el pack el archivo original: {rel}")
        elif hashlib.sha256(f.read_bytes()).hexdigest() != sha:
            errores.append(f"El original del pack ha cambiado (¿nueva versión?): {rel}")
    return errores


def comprobar_registro(raiz: Path, instancia: Path) -> list[str]:
    """Cada objeto o bloque astralplus registrado tiene nombre en en_us y es_es, y textura."""
    errores = []
    reg = raiz / "overlay/kubejs/startup_scripts/registry/astralplus"
    assets = raiz / "overlay/kubejs/assets/astralplus"
    idiomas = {}
    for idioma in ("en_us", "es_es"):
        f = assets / "lang" / f"{idioma}.json"
        try:
            idiomas[idioma] = json.loads(f.read_text(encoding="utf-8")) if f.is_file() else {}
        except ValueError:
            idiomas[idioma] = {}
    for script in sorted(reg.glob("*.js")) if reg.is_dir() else []:
        tipo = "block" if script.stem.startswith("block") else "item"
        for nombre in re.findall(r'create\(\s*"astralplus:([a-z0-9_]+)"', script.read_text(encoding="utf-8")):
            clave = f"{tipo}.astralplus.{nombre}"
            for idioma, claves in idiomas.items():
                if clave not in claves:
                    errores.append(f"Falta el nombre {clave} en {idioma}.json")
            textura = f"textures/{tipo}/{nombre}.png"
            if not (assets / textura).is_file():
                errores.append(f"Falta la textura assets/astralplus/{textura}")
    return errores


def _rhino() -> Path | None:
    from rutas import INSTANCIA
    jars = sorted((INSTANCIA / "mods").glob("rhino-*.jar"))
    return jars[0] if jars else None


def rhino_disponible() -> bool:
    from rutas import JAVA17
    return Path(JAVA17).is_file() and _rhino() is not None


def revisar_sintaxis_js(archivos: list[Path]) -> list[str]:
    """Analiza cada script con el Rhino del pack (sin ejecutarlo). Devuelve las líneas de error."""
    from rutas import JAVA17
    if not archivos:
        return []
    java = Path(__file__).with_name("RevisarJs.java")
    r = subprocess.run([JAVA17, "-cp", str(_rhino()), str(java)] + [str(a) for a in archivos],
                       capture_output=True, text=True)
    errores = [l for l in r.stdout.splitlines() if l.startswith("ERROR")]
    if r.returncode != 0 and not errores:
        errores.append("RevisarJs falló: " + (r.stderr.strip().splitlines() or ["sin salida"])[-1])
    return errores


def comprobar_sintaxis_js(raiz: Path, instancia: Path) -> list[str]:
    if not rhino_disponible():
        return []
    archivos = sorted((raiz / "overlay").rglob("*.js")) + sorted((raiz / "dev").rglob("*.js"))
    return [f"Sintaxis JS: {e}" for e in revisar_sintaxis_js(archivos)]


CAMPOS_PORTAL = ("block", "dim", "ignitionType", "ignitionSource", "returnDim", "r", "g", "b")


def comprobar_portales(raiz: Path, instancia: Path) -> list[str]:
    """Los portales nuevos tienen todos los campos, un marco propio y el conduit se desgasta en él."""
    errores = []
    nuevos = sorted((raiz / "overlay/kubejs/data/astralportals/portals").glob("*.json"))
    if not nuevos:
        return errores
    del_pack = {}
    for f in sorted((instancia / "kubejs/data/astralportals/portals").glob("*.json")):
        try:
            del_pack[f.name] = json.loads(f.read_text(encoding="utf-8")).get("block")
        except ValueError:
            pass
    interaccion = raiz / "overlay/kubejs/server_scripts/misc/interaction.js"
    texto_interaccion = interaccion.read_text(encoding="utf-8") if interaccion.is_file() else ""
    for f in nuevos:
        try:
            portal = json.loads(f.read_text(encoding="utf-8"))
        except ValueError:
            continue  # ya lo informa comprobar_json
        for campo in CAMPOS_PORTAL:
            if campo not in portal:
                errores.append(f"Portal {f.name}: falta el campo {campo}")
        bloque = portal.get("block")
        for otro, su_bloque in del_pack.items():
            if otro != f.name and su_bloque == bloque:
                errores.append(f"Portal {f.name}: el marco {bloque} ya lo usa {otro}")
        if bloque and f'"{bloque}"' not in texto_interaccion:
            errores.append(f"Portal {f.name}: {bloque} no está en conduitBlocks de interaction.js")
    return errores


def comprobar_maquinas(raiz: Path, instancia: Path) -> list[str]:
    """Las máquinas de Custom Machinery tienen nombre y componentes, y no repiten depósito."""
    errores = []
    for f in sorted((raiz / "overlay/kubejs/data/astralplus/machines").glob("*.json")):
        try:
            maquina = json.loads(f.read_text(encoding="utf-8"))
        except ValueError:
            continue  # ya lo informa comprobar_json
        for campo in ("name", "components"):
            if campo not in maquina:
                errores.append(f"Máquina {f.name}: falta el campo {campo}")
        vistos = set()
        for c in maquina.get("components", []):
            if c.get("type") == "custommachinery:fluid":
                if c.get("id") in vistos:
                    errores.append(f"Máquina {f.name}: el depósito {c.get('id')!r} está repetido")
                vistos.add(c.get("id"))
    return errores


COMPROBACIONES = [comprobar_json, comprobar_formato, comprobar_originales, comprobar_registro,
                  comprobar_sintaxis_js, comprobar_portales, comprobar_maquinas]


def validar(raiz: Path, instancia: Path | None = None) -> list[str]:
    if instancia is None:
        from rutas import INSTANCIA as instancia
    errores = []
    for comprobar in COMPROBACIONES:
        errores += comprobar(raiz, instancia)
    return errores


if __name__ == "__main__":
    from rutas import REPO
    errores = validar(REPO)
    for e in errores:
        print("ERROR:", e)
    print(f"validar: {len(errores)} errores")
    sys.exit(1 if errores else 0)

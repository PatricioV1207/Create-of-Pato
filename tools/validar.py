"""Revisión de los archivos del overlay sin abrir el juego. Sale con 0 si todo está bien."""
import hashlib
import json
import re
import shutil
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
    return shutil.which(JAVA17) is not None and _rhino() is not None   # vale una ruta completa o solo «java»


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


PATRON_ERROR_RHINO = re.compile(r"\bcatch\s*\(|\bnew\s+[A-Za-z]*Error\s*\(")


def comprobar_errores_rhino(raiz: Path, instancia: Path) -> list[str]:
    """El Rhino de KubeJS 1802 falla al crear un objeto Error (IllegalArgumentException: fileName).

    Visto en la partida de prueba del 2026-12-18: un try/catch tapó el error real y cortó la autoprueba
    sin escribir nada. Por eso los scripts no usan try/catch ni new Error(): para avisar, console.error
    y throw de un texto.
    """
    errores = []
    for archivo in sorted((raiz / "overlay").rglob("*.js")) + sorted((raiz / "dev").rglob("*.js")):
        for n, linea in enumerate(archivo.read_text(encoding="utf-8").splitlines(), 1):
            codigo = linea.split("//", 1)[0]
            if PATRON_ERROR_RHINO.search(codigo):
                errores.append(f"{archivo.relative_to(raiz)}:{n}: try/catch o new Error() rompen el Rhino de KubeJS")
    return errores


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


# Cuántas veces sale cada pieza en el patrón de 9×9 del Núcleo de Salto (el diseño lo fija)
CUENTA_NUCLEO = {"S": 1, "T": 6, "H": 12, "E": 8, "P": 4, "B": 16, "C": 20, " ": 14}


def comprobar_patron_nucleo(raiz: Path, instancia: Path) -> list[str]:
    """El patrón del Núcleo de Salto en cierre.js es de 9×9, con las piezas que pide el diseño."""
    f = raiz / "overlay/kubejs/server_scripts/astralplus/recipes/cierre.js"
    if not f.exists():
        return []
    texto = f.read_text(encoding="utf-8")
    inicio, fin = texto.find("// PATRON-NUCLEO-INICIO"), texto.find("// PATRON-NUCLEO-FIN")
    if inicio < 0 or fin < inicio:
        return ["cierre.js: faltan las marcas // PATRON-NUCLEO-INICIO y // PATRON-NUCLEO-FIN"]
    filas = re.findall(r'"([^"]*)"', texto[inicio:fin])
    if len(filas) != 9 or any(len(fila) != 9 for fila in filas):
        return [f"cierre.js: el patrón del Núcleo debe ser de 9 filas de 9 casillas ({[len(x) for x in filas]})"]
    errores = []
    todo = "".join(filas)
    for pieza, cuantas in CUENTA_NUCLEO.items():
        if todo.count(pieza) != cuantas:
            errores.append(f"cierre.js: el patrón del Núcleo tiene {todo.count(pieza)} «{pieza}» y deben ser {cuantas}")
    sobran = set(todo) - set(CUENTA_NUCLEO)
    if sobran:
        errores.append(f"cierre.js: el patrón del Núcleo usa letras que no son del diseño: {sorted(sobran)}")
    if filas[4][4] != "S":
        errores.append("cierre.js: la singularidad (S) debe ir en el centro del patrón del Núcleo")
    return errores


COMPROBACIONES = [comprobar_json, comprobar_formato, comprobar_originales, comprobar_registro,
                  comprobar_sintaxis_js, comprobar_errores_rhino, comprobar_portales, comprobar_maquinas,
                  comprobar_patron_nucleo]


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

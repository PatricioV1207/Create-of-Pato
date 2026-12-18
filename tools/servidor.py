"""Arranca, controla y para el servidor de pruebas, y ejecuta la autoprueba.

Uso: python3 tools/servidor.py {arrancar,parar,cmd "<comando>",prueba,linea-base}
"""
import os
import re
import signal
import socket
import struct
import subprocess
import sys
import time
from pathlib import Path

MARCA = "[ASTRALPLUS-TEST]"
RCON_PUERTO = 25599

# ---------- Funciones puras (con pruebas en test_servidor.py) ----------


def resumenes(texto: str) -> list[tuple[int, int]]:
    return [(int(a), int(b)) for a, b in re.findall(
        re.escape(MARCA) + r" RESUMEN pass=(\d+) fail=(\d+)", texto)]


def _normalizar(linea: str) -> str:
    linea = re.sub(r"^\[\d\d:\d\d:\d\d\]\s*", "", linea.strip())
    return re.sub(r"@[0-9a-f]{4,}", "@X", linea)


def lineas_error(texto: str) -> set[str]:
    return {_normalizar(l) for l in texto.splitlines()
            if "[ERR" in l or "ERROR" in l or "Exception" in l}


def errores_nuevos(actuales: set[str], base: set[str]) -> list[str]:
    return sorted(actuales - base)


def errores_astralplus(texto: str) -> list[str]:
    return [l for l in texto.splitlines()
            if "astralplus" in l and ("ERROR" in l or "Error" in l or "Exception" in l)]


def paquete_rcon(ident: int, tipo: int, texto: str) -> bytes:
    cuerpo = struct.pack("<ii", ident, tipo) + texto.encode("utf-8") + b"\x00\x00"
    return struct.pack("<i", len(cuerpo)) + cuerpo


# ---------- Servidor ----------


def _rutas():
    from rutas import JAVA17, PRUEBAS, REPO, SERVIDOR
    return JAVA17, PRUEBAS, REPO, SERVIDOR


def _jar_servidor(servidor: Path) -> Path:
    for nombre in ("fabric-server-launch.jar", "fabric-server-launcher.jar", "server.jar"):
        if (servidor / nombre).is_file():
            return servidor / nombre
    candidatos = sorted(servidor.glob("*fabric*server*.jar"))
    if not candidatos:
        sys.exit(f"No encuentro el jar del servidor Fabric en {servidor}")
    return candidatos[0]


def _leer(p: Path) -> str:
    return p.read_text(encoding="utf-8", errors="replace") if p.is_file() else ""


def arrancar() -> subprocess.Popen:
    java, _, _, servidor = _rutas()
    consola = open(servidor / "consola.log", "w")
    proceso = subprocess.Popen(
        [java, "-Xms2G", "-Xmx6G", "-jar", str(_jar_servidor(servidor)), "nogui"],
        cwd=servidor, stdin=subprocess.DEVNULL, stdout=consola, stderr=subprocess.STDOUT,
        start_new_session=True)
    (servidor / "servidor.pid").write_text(str(proceso.pid))
    print(f"Servidor arrancado (pid {proceso.pid})")
    return proceso


def cmd(comando: str) -> str:
    _, _, _, servidor = _rutas()
    clave = (servidor / ".rcon").read_text().strip()
    with socket.create_connection(("127.0.0.1", RCON_PUERTO), timeout=60) as s:
        def enviar(ident, tipo, texto):
            s.sendall(paquete_rcon(ident, tipo, texto))
            longitud = struct.unpack("<i", s.recv(4))[0]
            datos = b""
            while len(datos) < longitud:
                datos += s.recv(longitud - len(datos))
            rid, _ = struct.unpack("<ii", datos[:8])
            return rid, datos[8:-2].decode("utf-8", errors="replace")
        rid, _ = enviar(1, 3, clave)
        if rid == -1:
            sys.exit("RCON: contraseña rechazada")
        return enviar(2, 2, comando)[1]


def _esperar_resumenes(n: int, limite: float, proceso: subprocess.Popen | None) -> list:
    _, _, _, servidor = _rutas()
    registro = servidor / "logs/kubejs/server.txt"
    fin = time.time() + limite
    while time.time() < fin:
        r = resumenes(_leer(registro))
        if len(r) >= n:
            return r
        if proceso is not None and proceso.poll() is not None:
            sys.exit(f"El servidor se cerró solo (código {proceso.returncode}); ver consola.log")
        time.sleep(5)
    sys.exit(f"Tiempo agotado esperando el resumen n.º {n} de la autoprueba")


def parar(proceso: subprocess.Popen | None = None) -> None:
    _, _, _, servidor = _rutas()
    try:
        cmd("stop")
    except OSError:
        pass
    pid = int((servidor / "servidor.pid").read_text()) if (servidor / "servidor.pid").is_file() else None
    fin = time.time() + 180
    while time.time() < fin:
        vivo = proceso.poll() is None if proceso is not None else (pid and _vivo(pid))
        if not vivo:
            print("Servidor parado")
            return
        time.sleep(3)
    if pid:
        os.killpg(pid, signal.SIGKILL)
        print("Servidor forzado a parar")


def _vivo(pid: int) -> bool:
    try:
        os.kill(pid, 0)
        return True
    except OSError:
        return False


def _errores_kubejs(servidor: Path) -> set[str]:
    total = set()
    for nombre in ("startup.txt", "server.txt"):
        total |= lineas_error(_leer(servidor / "logs/kubejs" / nombre))
    return total


def linea_base() -> int:
    from instalar import instalar
    _, pruebas, repo, servidor = _rutas()
    instalar(repo, servidor, dev=True, overlay=False)
    proceso = arrancar()
    _esperar_resumenes(1, 1200, proceso)
    parar(proceso)
    base = sorted(_errores_kubejs(servidor))
    (pruebas / "linea_base_errores.txt").write_text("\n".join(base) + "\n", encoding="utf-8")
    print(f"Línea base guardada: {len(base)} líneas de error del pack original")
    return 0


def prueba() -> int:
    from instalar import instalar
    _, pruebas, repo, servidor = _rutas()
    base_txt = pruebas / "linea_base_errores.txt"
    if not base_txt.is_file():
        sys.exit("Falta la línea base: ejecutar antes `servidor.py linea-base`")
    instalar(repo, servidor, dev=True)
    proceso = arrancar()
    try:
        _esperar_resumenes(1, 1200, proceso)
        cmd("reload")
        r = _esperar_resumenes(2, 600, proceso)
    finally:
        parar(proceso)
    texto = _leer(servidor / "logs/kubejs/server.txt")
    for l in texto.splitlines():
        if MARCA + " FAIL" in l:
            print(l.strip())
    nuevos = errores_nuevos(_errores_kubejs(servidor),
                            set(base_txt.read_text(encoding="utf-8").splitlines()))
    astral = errores_astralplus(_leer(servidor / "logs/latest.log"))
    for l in nuevos:
        print("ERROR NUEVO de KubeJS:", l)
    for l in astral:
        print("ERROR en latest.log:", l.strip())
    print(f"Resúmenes: {r[:2]}  errores nuevos: {len(nuevos)}  errores astralplus: {len(astral)}")
    ok = all(f == 0 for _, f in r[:2]) and not nuevos and not astral
    print("PRUEBA:", "OK" if ok else "FALLA")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).parent))
    orden = sys.argv[1] if len(sys.argv) > 1 else ""
    if orden == "arrancar":
        arrancar()
    elif orden == "parar":
        parar()
    elif orden == "cmd":
        print(cmd(" ".join(sys.argv[2:])))
    elif orden == "prueba":
        sys.exit(prueba())
    elif orden == "linea-base":
        sys.exit(linea_base())
    else:
        sys.exit(__doc__)

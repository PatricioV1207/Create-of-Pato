"""Prueba el Vibranium Suit sin abrir el juego. Son dos bancos, y los dos acaban antes de que Minecraft abra una ventana o cree un mundo:

- Banco.java (modo cliente) viste a un jugador de mentira y anota lo que dibujaría el juego.
- BancoPoderes.java (modo servidor) prueba el vuelo, la energía y los poderes en un mundo falso, con Ad Astra y Per Aspera de verdad.
- BancoDespertar.java va con las recetas: despierta el Vibranium con las recetas, el depósito y la cinta de Create.

Todo va en una carpeta temporal.   py tools/traje/banco.py            los dos, solo con el traje y los mods que necesita
                                   py tools/traje/banco.py --recetas  Create y Tinkers leen los crafteos
                                   py tools/traje/banco.py --pack     el primero, con todos los mods de «Create Astral PRUEBAS» (minuto y medio)"""
import importlib.util
import json
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Lock

_f = importlib.util.spec_from_file_location("compilar_traje", Path(__file__).with_name("compilar.py"))
compilar = importlib.util.module_from_spec(_f)
_f.loader.exec_module(compilar)
jefe, rutas, FUENTE = compilar.jefe, compilar.rutas, compilar.FUENTE
PERFIL = rutas.CURSEFORGE / "Instances/Create Astral PRUEBAS"
NECESITA = ("geckolib-fabric", "fabric-api-0", "ad_astra-fabric", "per_aspera", "ForgeConfigAPIPort", "cloth-config-6.5")
TURNO = Lock()  # el compilador guarda en una variable suya la carpeta que toca: de uno en uno
RECETAS = ("create-fabric", "Hephaestus", "astralplus-refineria")


def arranca(t: Path, banco: str, entrada: str, clase: str, lado: str, pack: bool, *java, mas=()) -> str:
    """Compila el mod con el banco dentro y arranca Fabric. Devuelve lo que escribe; el juego queda en t/juego."""
    bib, v = rutas.CURSEFORGE / "Install/libraries", rutas.CURSEFORGE / "Install/versions/1.18.2"
    baja = [b.get("downloads", {}) for b in json.loads((v / "1.18.2.json").read_text(encoding="utf-8"))["libraries"]]
    libs = [bib / b["artifact"]["path"] for b in baja if b.get("artifact")]
    libs += [bib / c["path"] for b in baja for n, c in b.get("classifiers", {}).items() if n.startswith("natives")]  # la parte de LWJGL para este sistema
    asm = [sorted((bib / "org/ow2/asm" / n).glob("*/*.jar"))[-1] for n in ("asm", "asm-commons", "asm-tree", "asm-util", "asm-analysis")]
    cp = [jefe.LOADER, next(jefe.LIB.glob("intermediary/1.18.2/*.jar")), next(jefe.LIB.glob("sponge-mixin/0.17.0*/*.jar")), *asm,
          *(p for p in libs if p.exists() and "ow2" not in p.parts), v / "1.18.2.jar"]
    shutil.copytree(FUENTE, t / "mod")
    for b in (banco, *(["BancoDespertar.java"] if banco == "BancoPoderes.java" else [])):
        shutil.copy(Path(__file__).with_name(b), t / "mod/src" / (clase.rpartition(".")[0].replace(".", "/")) / b)
    f = t / "mod/recursos/fabric.mod.json"
    m = json.loads(f.read_text(encoding="utf-8"))
    m["entrypoints"][entrada] = [clase]
    if pack and entrada == "preLaunch":  # los demás mods también preparan cosas en «preLaunch»; el banco va el último
        m["entrypoints"] = {entrada: [clase]}
    f.write_text(json.dumps(m), encoding="utf-8")
    mods = t / "juego/mods"
    mods.mkdir(parents=True)
    with TURNO:
        compilar.compilar(mods / "zz-traje.jar", t / "mod")
    for p in (PERFIL / "mods").glob("*.jar"):
        if not p.name.startswith("astralplus-traje") and (pack or p.name.startswith((*NECESITA, *mas))):
            shutil.copy(p, mods)
    if (PERFIL / "config/ad_astra.toml").exists():  # las cifras del Jet Suit
        (t / "juego/config").mkdir()
        shutil.copy(PERFIL / "config/ad_astra.toml", t / "juego/config")
    (t / "cp.txt").write_text('-cp "' + (";" if jefe.programa("java").suffix else ":").join(map(str, cp)).replace("\\", "/") + '"', encoding="utf-8")
    resto = ["--accessToken", "0", "--version", "banco", "--gameDir", str(t / "juego")] if lado == "Client" else ["nogui"]
    r = subprocess.run([str(jefe.programa("java")), "-Xmx3G" if pack else "-Xmx1500M", "-Dfile.encoding=UTF-8", *java, f"@{t}/cp.txt", f"net.fabricmc.loader.impl.launch.knot.Knot{lado}", *resto],
                       cwd=t / "juego", capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=240 if pack else 100)
    return r.stdout + r.stderr


def corre(pack: bool = False) -> dict:
    """Lo que dibuja el traje."""
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
        t = Path(t)
        s = arranca(t, "Banco.java", "preLaunch", "astralplus.traje.cliente.Banco", "Client", pack, "-Dmixin.debug.export=true")
        if "BANCO listo" not in s:
            raise SystemExit(s[-6000:])
        d = json.loads((t / "juego/banco.json").read_text(encoding="utf-8"))
        # Quién va antes al dibujar el brazo en primera persona: se lee en la clase ya cambiada por los mods
        c = next((t / "juego/.mixin.out").rglob("class_1007.class"))
        r = subprocess.run([str(jefe.programa("javap")), "-p", "-c", str(c)], capture_output=True, text=True, encoding="utf-8", errors="replace").stdout
        d["orden_brazos"] = [re.findall(r"invoke\w+ .*?Method (\S*(?:astralplus|adastra)\S*?):", r.split(f" {m}(", 1)[1].split("\n\n", 1)[0]) for m in ("method_4220", "method_4221")]
        return d


def poderes(recetas: bool = False) -> dict:
    """{prueba: (si va bien, detalles)}. Con recetas, Create y Tinkers leen los crafteos."""
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
        base = FUENTE / "recursos/data/astralplus_traje/recipes"
        mas = ["-Drecetas=" + ",".join(sorted(f.relative_to(base).with_suffix("").as_posix() for f in base.rglob("*.json")))] if recetas else []
        s = arranca(Path(t), "BancoPoderes.java", "server", "astralplus.traje.BancoPoderes", "Server", False, *mas, mas=RECETAS if recetas else ())
        if "BANCO RESUMEN" not in s:
            raise SystemExit(s[-6000:])
        if "FALLO sin_errores" in s:
            print(s[:s.index("BANCO FALLO sin_errores")][-3000:])
        return {m[2]: (m[1] == "bien", m[3].strip()) for m in re.finditer(r"BANCO (bien|FALLO) (\S+)(.*)", s)}


if __name__ == "__main__":
    pack = "--pack" in sys.argv
    with ThreadPoolExecutor(2) as hilos:
        a, b = hilos.submit(corre, pack), None if pack else hilos.submit(poderes, "--recetas" in sys.argv)
        for n, (ok, mas) in (b.result() if b else {}).items():
            print("bien " if ok else "FALLO", n, mas)
        d = a.result()
    for n, o in d["objetos"].items():
        print(n, o)
    print("posturas:", *(p["nombre"] for p in d["posturas"]))
    print("brazos:", d["orden_brazos"])

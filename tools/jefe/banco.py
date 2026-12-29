"""Prueba las peleas de los mobs en un mundo falso, sin abrir el juego ni un servidor.   py tools/jefe/banco.py

Arranca Fabric con el mod, Fabric API y GeckoLib, y Banco.java hace pelear a cada mob contra un jugador de mentira.
Acaba antes de que Minecraft llegue a crear un mundo. Todo va en una carpeta temporal."""
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import compilar  # noqa: E402
from compilar import LIB, LOADER, mod_rei, programa, rutas  # noqa: E402


def corre() -> str:
    bib = rutas.CURSEFORGE / "Install/libraries"
    v = rutas.CURSEFORGE / "Install/versions/1.18.2"
    libs = [bib / b["downloads"]["artifact"]["path"] for b in json.loads((v / "1.18.2.json").read_text(encoding="utf-8"))["libraries"] if b.get("downloads", {}).get("artifact")]
    asm = [sorted((bib / "org/ow2/asm" / n).glob("*/*.jar"))[-1] for n in ("asm", "asm-commons", "asm-tree", "asm-util", "asm-analysis")]
    cp = [LOADER, next(LIB.glob("intermediary/1.18.2/*.jar")), next(LIB.glob("sponge-mixin/0.17.0*/*.jar")), *asm, *(p for p in libs if p.exists() and "ow2" not in p.parts), v / "1.18.2.jar"]
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
        t = Path(t)
        shutil.copytree(compilar.FUENTE, t / "mod")
        shutil.copy(Path(__file__).with_name("Banco.java"), t / "mod/src/astralplus/jefe/mobs/Banco.java")
        f = t / "mod/recursos/fabric.mod.json"
        m = json.loads(f.read_text(encoding="utf-8"))
        m["entrypoints"]["server"] = ["astralplus.jefe.mobs.Banco"]
        f.write_text(json.dumps(m), encoding="utf-8")
        (t / "juego/mods").mkdir(parents=True)
        antes, compilar.FUENTE = compilar.FUENTE, t / "mod"
        try:
            compilar.compilar(t / "juego/mods/jefe.jar")
        finally:
            compilar.FUENTE = antes
        for p in mod_rei.classpath():
            if p.name.startswith(("geckolib-fabric", "fabric-api-0")) and p.parent.name == "mods":
                shutil.copy(p, t / "juego/mods")
        (t / "cp.txt").write_text('-cp "' + (";" if programa("java").suffix else ":").join(map(str, cp)).replace("\\", "/") + '"', encoding="utf-8")
        r = subprocess.run([str(programa("java")), "-Xmx2G", "-Dfile.encoding=UTF-8", f"@{t}/cp.txt", "net.fabricmc.loader.impl.launch.knot.KnotServer", "nogui"],
                           cwd=t / "juego", capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=300)
        return r.stdout + r.stderr


if __name__ == "__main__":
    s = corre()
    print(s if "RESUMEN" not in s or "-v" in sys.argv else "\n".join(q for q in s.splitlines() if "BANCO" in q or "Exception" in q or "\tat astral" in q))

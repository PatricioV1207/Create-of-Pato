"""Compila el mod del guardián (mod_jefe/) → overlay/mods/astralplus-jefe-<versión>.jar

El código usa los nombres legibles de Minecraft (Entity, ServerLevel…), pero en el juego solo existen los internos
(class_1297…). Antes de compilar se traduce una vez Minecraft, GeckoLib y Fabric API a los legibles, y después de compilar
se traduce el resultado de vuelta. Los nombres salen de WorldEdit y el traductor, de Fabric Loader: no se descarga nada.
Uso: py tools/jefe/compilar.py"""
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import mod_rei  # noqa: E402
import rutas  # noqa: E402

VERSION = "1.0.0"
FUENTE = rutas.REPO / "mod_jefe"
JAR = rutas.REPO / f"overlay/mods/astralplus-jefe-{VERSION}.jar"
CACHE = rutas.REPO / "dist/cache-jefe"
LIB = rutas.CURSEFORGE / "Install/libraries/net/fabricmc"
LOADER = LIB / "fabric-loader/0.18.4/fabric-loader-0.18.4.jar"


def corre(*orden) -> None:
    r = subprocess.run([str(x) for x in orden], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        raise SystemExit(f"{Path(str(orden[0])).name} falló:\n" + (r.stdout + r.stderr)[:9000])


def programa(nombre: str) -> Path:
    c = mod_rei.javac()
    return c.with_name(nombre + c.suffix)


def nombres() -> Path:
    f = CACHE / "nombres.tiny"
    if not f.exists():
        CACHE.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(next((rutas.INSTANCIA / "mods").glob("worldedit-mod-*.jar"))) as z:
            f.write_bytes(z.read("mappings/mappings.tiny"))
    return f


def traducir(de: str, a: str, salida: Path, biblioteca, *entradas) -> None:
    asm = [sorted((rutas.CURSEFORGE / f"Install/libraries/org/ow2/asm/{n}").glob("*/*.jar"))[-1] for n in ("asm", "asm-commons", "asm-tree", "asm-util", "asm-analysis")]
    corre(programa("java"), "-cp", (";" if programa("java").suffix else ":").join(map(str, (LOADER, *asm))), Path(__file__).with_name("Traducir.java"), nombres(), de, a, salida, biblioteca, *entradas)


def legible() -> Path:
    """Minecraft, GeckoLib y Fabric API con nombres legibles. Solo se hace la primera vez (medio minuto)."""
    f = CACHE / "legible.jar"
    if not f.exists():
        nombres()
        cp = mod_rei.classpath()
        mios = [p for p in cp if p.name == "client-intermediary.jar" or p.name.startswith(("geckolib-fabric", "fabric-"))
                and not p.name.startswith(("fabric-language", "fabric-loader", "fabric-permissions"))]
        # Esta clase de GeckoLib tiene un método que, traducido, se llamaría igual que otro. No se usa.
        gecko = next(p for p in mios if p.name.startswith("geckolib"))
        recortado = CACHE / "geckolib-recortado.jar"
        with zipfile.ZipFile(gecko) as z, zipfile.ZipFile(recortado, "w") as w:
            for n in z.namelist():
                if n.endswith(".class") and "GeoProjectilesRenderer" not in n and "/example/" not in n:
                    w.writestr(n, z.read(n))
        traducir("intermediary", "named", f, "-", recortado, *(p for p in mios if p != gecko))
    return f


def compilar(destino: Path = JAR, mas=()) -> Path:
    """mas: otros jar con nombres legibles que use el código."""
    base = legible()
    cp = [base, *mas, LOADER, next(LIB.glob("sponge-mixin/0.17.0*/*.jar")), *(p for p in mod_rei.classpath() if "libraries" in p.parts)]
    with tempfile.TemporaryDirectory() as tmp:
        clases, args, vuelta = Path(tmp) / "clases", Path(tmp) / "javac.txt", Path(tmp) / "vuelta.jar"
        lineas = ["-encoding", "UTF-8", "--release", "17", "-nowarn", "-proc:none", "-d", str(clases), "-cp",
                  (";" if programa("java").suffix else ":").join(map(str, cp)), *map(str, sorted((FUENTE / "src").rglob("*.java")))]
        args.write_text("\n".join(f'"{x}"'.replace("\\", "/") for x in lineas), encoding="utf-8")
        corre(programa("javac"), f"@{args}")
        traducir("named", "intermediary", vuelta, base, clases)
        with zipfile.ZipFile(vuelta) as z:
            archivos = {n: z.read(n) for n in z.namelist() if n.endswith(".class")}
    recursos = FUENTE / "recursos"
    archivos |= {f.relative_to(recursos).as_posix(): f.read_bytes() for f in recursos.rglob("*") if f.is_file()}
    mod_rei._escribir_jar(destino, archivos)
    return destino


if __name__ == "__main__":
    print(compilar())

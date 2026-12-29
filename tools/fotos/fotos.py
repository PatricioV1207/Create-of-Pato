"""Hace fotos dentro de Minecraft sin molestar: abre otro juego, con los mods de «Create Astral PRUEBAS», en una pantalla invisible de Windows.

  py tools/fotos/fotos.py crafteo:vibranium_boots rei:vibranium_plate mob:simbi traje

  crafteo:<objeto>  monta el crafteo en ensambladores, lo fotografía, lo pone en marcha y dice si ha salido el objeto
  rei:<objeto>      la receta en REI                    icono:<objeto>  el icono, sobre negro y sobre blanco
  mano:<objeto>     en la mano, en primera y en tercera persona
  mob:<mob>[@alto]  el mob quieto; alto son los bloques que caben en la foto (si no, se calcula)
  traje             el Vibranium Suit puesto, por los cuatro lados
  despertar         el Vibranium con desplegador, prensa y surtidor de verdad: comprueba la cuenta atrás, el agua, la placa y la explosión

De nuestros mods basta el nombre corto y va siempre el último jar compilado; de otros, con su mod delante (create:cogwheel).
Las fotos quedan en dist/fotos/<fecha>/ o donde diga --salida. El perfil solo se lee: todo pasa en una carpeta temporal que se
borra al acabar. Solo funciona en Windows (necesita pywin32) y pide 8 GB de memoria libre."""
import argparse
import itertools
import json
import re
import shutil
import sys
import tempfile
import time
import zipfile
from collections import deque
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "jefe"))
import compilar  # noqa: E402
from compilar import LIB, LOADER, mod_rei, programa, rutas  # noqa: E402

LLEVA = (".fabric", "config", "configureddefaults", "datapacks", "defaultconfigs", "fancymenustuff", "global_packs", "kubejs", "local", "mods",
         "modernfix", "ModTranslations", "quests_structures", "resourcepacks", "resources")
NO_LLEVA = ("astralplus-*", "SimpleRPC-*")  # los nuestros van aparte; SimpleRPC enseñaría esta partida en Discord
OPCIONES = ("version:2975", "pauseOnLostFocus:false", "soundCategory_master:0.0", "tutorialStep:none", "renderDistance:7", "maxFps:30", "enableVsync:false", "narrator:0", "lang:es_es", "guiScale:4")
LADOS = {"right": (1, 0), "left": (-1, 0), "up": (0, -1), "down": (0, 1)}
MEMORIA, LIMITE = 8, 540  # GB libres para empezar y segundos como mucho


# --- lo que se pide ---

def recetas() -> list[Path]:
    return sorted(rutas.REPO.glob("mod_*/recursos/data/*/recipes/**/*.json"))


def completo(nombre: str, clases=("item", "block")) -> str:
    """vibranium_ingot → astralplus_traje:vibranium_ingot, buscando en los textos de nuestros mods."""
    if ":" in nombre:
        return nombre
    claves = {k for f in rutas.REPO.glob("mod_*/recursos/assets/*/lang/es_es.json") for k in json.loads(f.read_text(encoding="utf-8"))}
    hay = sorted({":".join(k.split(".")[1:]) for k in claves if k.count(".") == 2 and k.split(".")[0] in clases and k.split(".")[2] == nombre})
    if len(hay) != 1:
        raise SystemExit(f"«{nombre}»: " + ("está en varios mods: " + ", ".join(hay) if hay else "no es de nuestros mods; si es de otro, escribe mod:nombre"))
    return hay[0]


def encadena(con: set, ancho: int, alto: int) -> dict:
    """{casilla: hacia dónde empuja}. Las casillas vacías que hacen falta para unir a las demás también salen."""
    mejor = None
    for raiz in itertools.product(range(ancho), range(alto)):
        padre, falta = {raiz: None}, con - {raiz}
        while falta:
            cola, de = deque(padre), dict.fromkeys(padre)
            while (a := cola.popleft()) not in falta:
                for x, y in LADOS.values():
                    b = (a[0] + x, a[1] + y)
                    if 0 <= b[0] < ancho and 0 <= b[1] < alto and b not in de:
                        de[b] = a
                        cola.append(b)
            while a not in padre:
                padre[a] = a = de[a]
            falta -= set(padre)
        libres = [n for n, (x, y) in LADOS.items() if (raiz[0] + x, raiz[1] + y) not in padre]
        if not libres:
            continue
        nota = (len(padre), list(LADOS).index(libres[0]), -raiz[0], abs(raiz[1] - alto / 2))  # pocos bloques y, si se puede, salida de lado
        if mejor is None or nota < mejor[0]:
            mejor = nota, padre, libres[0]
    _, padre, sale = mejor
    return {a: sale if b is None else next(n for n, (x, y) in LADOS.items() if (a[0] + x, a[1] + y) == b) for a, b in padre.items()}


def material(k) -> tuple[str, str | None]:
    k = k[0] if isinstance(k, list) else k
    n = k.get("nbt")
    return k.get("item") or "#" + k["tag"], n if n is None or isinstance(n, str) else json.dumps(n)


def crafteo(objeto: str) -> dict:
    mias = [r for r in (json.loads(f.read_text(encoding="utf-8")) for f in recetas()) if isinstance(r.get("result"), dict) and r["result"].get("item") == objeto and "pattern" in r]
    if not mias:
        raise SystemExit(f"«{objeto}» no tiene un crafteo con dibujo en nuestros mods; para ver otra receta, usa rei:{objeto}")
    p = mias[0]["pattern"]
    alto, ancho = len(p), max(map(len, p))
    m = {(x, y): material(mias[0]["key"][k]) for y, fila in enumerate(p) for x, k in enumerate(fila) if k != " "}
    return {"ancho": ancho, "alto": alto, "casillas": [[x, y, hacia, *m.get((x, y), (None, None))] for (x, y), hacia in sorted(encadena(set(m), ancho, alto).items(), key=lambda c: c[0][::-1])]}


def lee(pedido: str) -> dict:
    tipo, _, resto = pedido.partition(":")
    if tipo not in ("crafteo", "rei", "icono", "mano", "mob", "traje", "despertar") or (tipo in ("traje", "despertar")) == bool(resto):
        raise SystemExit(f"no entiendo «{pedido}»\n\n{__doc__}")
    if tipo == "traje":
        return {"tipo": tipo, "fotos": ["traje_frente", "traje_lado", "traje_espalda", "traje_espalda_lado"]}
    if tipo == "despertar":
        return {"tipo": tipo, "fotos": ["despertar_cadena", "despertar_final", "despertar_placa", "despertar_explosion", "despertar_crater"]}
    resto, _, alto = resto.partition("@")
    if alto and (tipo != "mob" or not re.fullmatch(r"\d+(\.\d+)?", alto)):
        raise SystemExit(f"no entiendo «@{alto}» en «{pedido}»: detrás va el alto en bloques, y solo en los mobs")
    objeto = completo(resto, ("entity",) if tipo == "mob" else ("item", "block"))
    corto = f"{tipo}_{re.sub(r'[^a-z0-9_]', '_', objeto.partition(':')[2])}"
    p = {"tipo": tipo, "objeto": objeto, "fotos": [corto]}
    if tipo == "mob":
        p["alto"] = float(alto or 0)
    if tipo == "crafteo":
        p |= crafteo(objeto)
        p["fotos"].append(corto + "_lista")
    if tipo == "mano":
        p["fotos"].append(corto + "_de_frente")
    return p


# --- el juego aparte ---

def nuestros(carpetas) -> list[Path]:
    """El jar más nuevo de cada mod nuestro."""
    mejor = {}
    for p in (p for c in carpetas for p in c.glob("astralplus-*.jar")):
        nombre, _, version = p.stem.rpartition("-")
        v = tuple(map(int, re.findall(r"\d+", version)))
        if nombre not in mejor or v > mejor[nombre][0]:
            mejor[nombre] = v, p
    return [p for _, p in mejor.values()]


def copia(perfil: Path, juego: Path) -> None:
    """Lo que el juego necesita del perfil, sin mundos, servidores ni fotos."""
    juego.mkdir(parents=True, exist_ok=True)
    for n in LLEVA:
        if (perfil / n).is_dir():
            shutil.copytree(perfil / n, juego / n, ignore=shutil.ignore_patterns(*NO_LLEVA) if n == "mods" else None)
    (juego / "options.txt").write_text("\n".join(OPCIONES) + "\n", encoding="utf-8", newline="\n")


def compila(destino: Path) -> Path:
    base = compilar.legible()
    cp = [base, LOADER, *(p for p in mod_rei.classpath() if "libraries" in p.parts)]
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        lineas = ["-encoding", "UTF-8", "--release", "17", "-nowarn", "-proc:none", "-d", t / "clases", "-cp", (";" if programa("java").suffix else ":").join(map(str, cp)), Path(__file__).with_name("Fotos.java")]
        (t / "javac.txt").write_text("\n".join(f'"{x}"'.replace("\\", "/") for x in lineas), encoding="utf-8")
        compilar.corre(programa("javac"), f"@{t / 'javac.txt'}")
        compilar.traducir("named", "intermediary", t / "vuelta.jar", base, t / "clases")
        with zipfile.ZipFile(t / "vuelta.jar") as z:
            archivos = {n: z.read(n) for n in z.namelist() if n.startswith("fotos/")}
    archivos["fabric.mod.json"] = json.dumps({"schemaVersion": 1, "id": "fotografo", "version": "1", "name": "Fotógrafo", "environment": "client", "entrypoints": {"client": ["fotos.Fotos"]}}).encode()
    mod_rei._escribir_jar(destino, archivos)
    return destino


def abre(juego: Path, salida: Path, pasos: Path) -> bool:
    """Abre el juego en un escritorio que no se ve, con prioridad baja, y espera a que se cierre. False si no acaba a tiempo.
    Si este programa se corta, Windows cierra también el juego (para eso es el «job»)."""
    import win32con
    import win32event
    import win32job
    import win32process
    import win32service
    inst = rutas.CURSEFORGE / "Install"
    lib = inst / "libraries"
    natives = next((inst / "natives").glob("fabric-*-1.18.2"))
    cp = [*(p for p in mod_rei.classpath() if "libraries" in p.parts and "org/ow2/asm" not in p.as_posix()),
          *(sorted((lib / "org/ow2/asm" / n).glob("*/*.jar"))[-1] for n in ("asm", "asm-commons", "asm-tree", "asm-util", "asm-analysis")),
          next(LIB.glob("sponge-mixin/0.17.0*/*.jar")), next(LIB.glob("intermediary/1.18.2/*.jar")), LOADER, rutas.MINECRAFT_JAR]
    lineas = ["-Xmx5G", "-XX:ActiveProcessorCount=8", "-Dfile.encoding=UTF-8", f"-Dorg.lwjgl.librarypath={natives}", f"-Djava.library.path={natives}", f"-Dfotos.salida={salida}", f"-Dfotos.pasos={pasos}",
              "-cp", ";".join(map(str, cp)), "net.fabricmc.loader.impl.launch.knot.KnotClient", "--username", "Prueba", "--version", "1.18.2", "--gameDir", juego, "--assetsDir", inst / "assets",
              "--assetIndex", "1.18", "--uuid", "0" * 32, "--accessToken", "0", "--userType", "legacy", "--width", "2560", "--height", "1440"]
    args = juego.parent / "java.txt"
    args.write_text("\n".join(f'"{x}"'.replace("\\", "/") for x in lineas), encoding="utf-8")
    escritorio = win32service.CreateDesktop("astralplus_fotos", 0, win32con.GENERIC_ALL, None)
    inicio = win32process.STARTUPINFO()
    inicio.lpDesktop = "astralplus_fotos"
    job = win32job.CreateJobObject(None, "")
    limites = win32job.QueryInformationJobObject(job, win32job.JobObjectExtendedLimitInformation)
    limites["BasicLimitInformation"]["LimitFlags"] = win32job.JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE
    win32job.SetInformationJobObject(job, win32job.JobObjectExtendedLimitInformation, limites)
    orden = f'cmd /c ""{programa("java")}" "@{args}" > "{salida / "log.txt"}" 2>&1"'
    proceso, hilo, _, _ = win32process.CreateProcess(None, orden, None, None, False, win32process.CREATE_NO_WINDOW | win32process.BELOW_NORMAL_PRIORITY_CLASS | win32process.CREATE_SUSPENDED, None, str(juego), inicio)
    win32job.AssignProcessToJobObject(job, proceso)
    win32process.ResumeThread(hilo)
    a_tiempo = win32event.WaitForSingleObject(proceso, LIMITE * 1000) == win32event.WAIT_OBJECT_0
    win32job.TerminateJobObject(job, 1)
    escritorio.CloseDesktop()
    return a_tiempo


def fallos(pasos: list[dict], salida: Path) -> list[str]:
    """Lo que ha ido mal: lo que apuntó el juego y las fotos que faltan o han salido de un solo color."""
    from PIL import Image
    f = salida / "resultado.txt"
    mal = [x[5:] for x in f.read_text(encoding="utf-8").splitlines() if x.startswith("MAL: ")] if f.exists() else [f"el juego no llegó al final; mira {salida / 'log.txt'}"]
    for n in (n for p in pasos for n in p["fotos"]):
        g = salida / f"{n}.png"
        if not g.exists():
            mal.append(f"falta la foto {n}")
        elif all(a == b for a, b in Image.open(g).convert("RGB").getextrema()):
            mal.append(f"la foto {n} es de un solo color")
    return mal


def main() -> int:
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("pedidos", nargs="+")
    a.add_argument("--salida", type=Path, default=rutas.REPO / "dist/fotos" / time.strftime("%Y-%m-%d-%H%M%S"))
    a = a.parse_args()
    pasos = sorted((lee(p) for p in dict.fromkeys(a.pedidos)), key=lambda p: p["tipo"] == "crafteo")  # los ensambladores, al final: si no, salen al fondo de las otras fotos
    if sys.platform != "win32":
        raise SystemExit("solo funciona en Windows: usa sus escritorios invisibles")
    import win32api
    libre = win32api.GlobalMemoryStatusEx()["AvailPhys"] / 2**30
    if libre < MEMORIA:
        raise SystemExit(f"solo quedan {libre:.1f} GB de memoria libres y hacen falta {MEMORIA}: cierra algo antes")
    salida = a.salida.resolve()
    salida.mkdir(parents=True, exist_ok=True)
    (salida / "resultado.txt").unlink(missing_ok=True)
    t0 = time.time()
    with tempfile.TemporaryDirectory(prefix="fotos-", ignore_cleanup_errors=True) as t:
        juego = Path(t) / "juego"
        copia(rutas.PRUEBAS_INSTANCIA, juego)
        for p in nuestros([rutas.REPO / "overlay/mods", rutas.REPO / "dist/pruebas"]):
            print("mod:", p.name)
            shutil.copy(p, juego / "mods")
        compila(juego / "mods/fotografo.jar")
        (Path(t) / "pasos.json").write_text(json.dumps(pasos), encoding="utf-8")
        if not abre(juego, salida, Path(t) / "pasos.json"):
            print(f"el juego no acabó en {LIMITE} segundos y se ha cerrado")
    if (salida / "resultado.txt").exists():
        print((salida / "resultado.txt").read_text(encoding="utf-8").strip())
    mal = fallos(pasos, salida)
    print(f"{len(list(salida.glob('*.png')))} fotos en {salida} ({time.time() - t0:.0f} s), {len(mal)} fallos", *(f"  FALLO {m}" for m in mal), sep="\n")
    return bool(mal)


if __name__ == "__main__":
    sys.exit(main())

"""Escenas de Ponder (la tecla W) de las máquinas del capítulo 7, sacadas de sus recetas.

El pack abre, para cada máquina de Custom Machinery, la escena registrada en su bloque <máquina>_dummy
(kubejs/client_scripts/ponder.js del pack). Este programa escribe, para cada una de nuestras 6 máquinas y para
el Gas Mixer del pack (que no trae escena y el capítulo usa para el tritio):
- la plantilla de la escena: overlay/kubejs/assets/astralplus/ponder/<máquina>.nbt
- el script que registra las escenas: overlay/kubejs/client_scripts/astralplus/ponder.js
- los textos en inglés y español: overlay/kubejs/assets/astralplus_ponder/lang/

Las estructuras no se copian a mano: se leen ejecutando los scripts de recetas con Node.js (un programa que
ejecuta JavaScript fuera del juego), así que una receta y su escena nunca se separan. Los textos están en
fuente/ponder_cap7.json.

Uso: py tools/ponder.py
"""
import json
import shutil
import subprocess
from pathlib import Path

import nbt
from misiones import escribir_textos
from rutas import REPO

FUENTE = REPO / "fuente/ponder_cap7.json"
RECETAS = REPO / "overlay/kubejs/server_scripts/astralplus/recipes"
MAQUINAS = REPO / "overlay/kubejs/data/astralplus/machines"
PLANTILLAS = REPO / "overlay/kubejs/assets/astralplus/ponder"
ESCENAS = REPO / "overlay/kubejs/client_scripts/astralplus/ponder.js"
IDIOMAS = REPO / "overlay/kubejs/assets/astralplus_ponder/lang"

VERSION_DE_DATOS = 2975  # Minecraft 1.18.2
SUELO = ("ad_astra:venus_stone", "ad_astra:polished_venus_stone")  # a cuadros, como los suelos de Create
# Máquinas del pack que usan nuestras recetas y no tienen escena
DEL_PACK = ["createastral:gas_mixer"]
# Las que giran con Create: Custom Machinery Create las hace girar en el eje vertical, así que el eje va debajo
CON_EJE = ["createastral:gas_mixer"]
EJE = ("create:shaft", {"axis": "y", "waterlogged": "false"})

# Ejecuta los scripts de recetas con imitaciones de KubeJS y apunta los requisitos de estructura de cada
# receta de Custom Machinery. Cualquier otra llamada (event.shaped, Item.of…) devuelve algo que lo acepta todo.
EXTRACTOR = r"""
const fs = require("fs");
const vm = require("vm");
const recetas = [];
const libre = new Proxy(function () {}, {
  get: (t, k) => (k === Symbol.toPrimitive ? () => "" : libre),
  apply: () => libre,
});
const evento = new Proxy({}, {
  get: (t, k) => (k === "custom" ? (r) => { recetas.push(r); return libre; } : libre),
});
const contexto = {
  global: { fluids: { BUCKET: 81000, mB: 81 }, astralplus: libre },
  onEvent: (nombre, fn) => { if (nombre === "recipes") fn(evento); },
  Item: libre, Fluid: libre, Ingredient: libre, console: console,
};
vm.createContext(contexto);
for (const archivo of process.argv.slice(1)) {
  vm.runInContext(fs.readFileSync(archivo, "utf8"), contexto, { filename: archivo });
}
const salida = recetas
  .filter((r) => r.type === "custommachinery:custom_machine")
  .map((r) => ({
    machine: r.machine,
    estructura: r.requirements.find((q) => q.type === "custommachinery:structure") || null,
  }));
process.stdout.write(JSON.stringify(salida));
"""


def estructuras() -> dict[str, dict | None]:
    """Máquina («astralplus:…» o del pack) → {"pattern", "keys"} de sus recetas, o None si no piden estructura."""
    node = shutil.which("node")
    if not node:
        raise SystemExit("Hace falta Node.js (https://nodejs.org) para leer las estructuras de las recetas.")
    archivos = [str(f) for f in sorted(RECETAS.glob("*.js"))]
    hecho = subprocess.run([node, "-e", EXTRACTOR, *archivos], capture_output=True, text=True, encoding="utf-8")
    if hecho.returncode != 0:
        raise SystemExit("No se pudieron leer las recetas:\n" + hecho.stderr)
    salida: dict[str, dict | None] = {}
    for receta in json.loads(hecho.stdout):
        maquina = receta["machine"]
        if not maquina.startswith("astralplus:") and maquina not in DEL_PACK:
            continue
        e = receta["estructura"]
        e = {"pattern": e["pattern"], "keys": e["keys"]} if e else None
        if maquina in salida and salida[maquina] != e:
            raise SystemExit(f"Las recetas de {maquina} piden estructuras distintas: la escena no sabría cuál enseñar.")
        salida[maquina] = e
    return salida


def _posiciones(estructura: dict | None, eje: bool = False) -> dict[tuple, str]:
    """(x, y, z) en la plantilla → letra del patrón. Girada 180° para que el frente mire al norte, como en las
    escenas del pack, con un bloque de borde alrededor y el suelo en y = 0. En Custom Machinery las capas van
    de abajo arriba y las filas de atrás a delante (donde está el controlador «m», mirando al frente).
    Con «eje», todo sube un bloque y un eje («e») queda debajo del controlador."""
    patron = estructura["pattern"] if estructura else [["m"]]
    salida = {}
    for capa, filas in enumerate(patron):
        fondo = len(filas)
        for fila, letras in enumerate(filas):
            ancho = len(letras)
            for col, letra in enumerate(letras):
                if letra != " ":
                    salida[(ancho - 1 - col + 1, capa + 1 + eje, fondo - 1 - fila + 1)] = letra
    if eje:
        for (x, y, z), letra in list(salida.items()):
            if letra == "m":
                salida[(x, y - 1, z)] = "e"
    return salida


def _tamano(estructura: dict | None, eje: bool = False) -> tuple[int, int, int]:
    patron = estructura["pattern"] if estructura else [["m"]]
    return len(patron[0][0]) + 2, len(patron) + 1 + eje, len(patron[0]) + 2


def _dummy(maquina: str) -> str:
    """El bloque que da aspecto a la máquina y en el que el pack busca su escena."""
    return f"{maquina}_dummy" if ":" in maquina else f"astralplus:{maquina}_dummy"


def plantilla(maquina: str, estructura: dict | None, eje: bool = False) -> dict:
    """La plantilla de estructura (.nbt) de la escena de una máquina («forja» se entiende «astralplus:forja»)."""
    ancho, alto, fondo = _tamano(estructura, eje)
    claves = dict(estructura["keys"]) if estructura else {}
    claves["m"] = _dummy(maquina)
    letras = _posiciones(estructura, eje)
    bloques: dict[tuple, tuple[str, dict]] = {}
    for x in range(ancho):
        for z in range(fondo):
            bloques[(x, 0, z)] = (SUELO[(x + z) % 2], {})
    for pos, letra in letras.items():
        if letra == "e":
            bloques[pos] = (EJE[0], dict(EJE[1]))
            continue
        nombre = claves[letra]
        props = {}
        if nombre == "minecraft:iron_bars":
            x, y, z = pos
            vecinos = {"north": (x, y, z - 1), "east": (x + 1, y, z), "south": (x, y, z + 1), "west": (x - 1, y, z)}
            props = {lado: "true" if v in letras else "false" for lado, v in vecinos.items()}
            props["waterlogged"] = "false"
        bloques[pos] = (nombre, props)

    paleta: list[tuple[str, dict]] = []
    lista = []
    for pos in sorted(bloques, key=lambda p: (p[1], p[2], p[0])):
        estado = bloques[pos]
        if estado not in paleta:
            paleta.append(estado)
        bloque = {"pos": (nbt.LISTA, (nbt.ENTERO, list(pos))), "state": (nbt.ENTERO, paleta.index(estado))}
        if estado[0] == EJE[0]:
            bloque["nbt"] = (nbt.COMPUESTO, {"id": nbt.texto("create:simple_kinetic")})  # para que pueda girar
        lista.append(bloque)
    paleta_nbt = []
    for nombre, props in paleta:
        estado = {"Name": nbt.texto(nombre)}
        if props:
            estado["Properties"] = (nbt.COMPUESTO, {k: nbt.texto(v) for k, v in sorted(props.items())})
        paleta_nbt.append(estado)
    return {
        "size": (nbt.LISTA, (nbt.ENTERO, [ancho, alto, fondo])),
        "entities": (nbt.LISTA, (nbt.FIN, [])),
        "blocks": (nbt.LISTA, (nbt.COMPUESTO, lista)),
        "palette": (nbt.LISTA, (nbt.COMPUESTO, paleta_nbt)),
        "DataVersion": (nbt.ENTERO, VERSION_DE_DATOS),
    }


def _escena(maquina: str, estructura: dict | None, textos: dict) -> dict:
    eje = maquina in CON_EJE
    letras = _posiciones(estructura, eje)
    ancho, alto, _ = _tamano(estructura, eje)
    escena = {
        "maquina": maquina.split(":", 1)[1],
        "bloque": _dummy(maquina),
        "titulo": textos["titulo"]["en"],
        "capas": alto - 1,
        "escala": min(1, round(8 / ancho, 2)),
        "giran": [list(p) for p, l in sorted(letras.items()) if l == "e"],
        "textos": [],
    }
    for t in textos["textos"]:
        marcar = sorted((p for p, l in letras.items() if l == t["sobre"]), key=lambda p: (p[2], -p[1], p[0]))
        if not marcar:
            raise SystemExit(f"{maquina}: la letra «{t['sobre']}» no está en la estructura")
        x, y, z = marcar[0]   # la más cercana al frente y más alta: la que mejor se ve
        escena["textos"].append({"texto": t["en"], "pos": [x + 0.5, y + 0.5, z + 0.5], "marcar": [list(p) for p in marcar]})
    return escena


SCRIPT = """// Create: Astral Plus — capítulo 7 — escenas de Ponder (tecla W) de las máquinas.
// Generado por tools/ponder.py desde fuente/ponder_cap7.json y las estructuras de las recetas: no lo edites a mano.
// El pack abre, para cada máquina, la escena registrada en su bloque <máquina>_dummy (kubejs/client_scripts/ponder.js).
(function astralPlusPonder() {
  const ESCENAS = %s;

  onEvent("ponder.registry", (event) => {
    ESCENAS.forEach((e) => {
      event
        .create(e.bloque)
        .scene(`astralplus_${e.maquina}`, e.titulo, `astralplus:${e.maquina}`, (scene, util) => {
          if (e.escala < 1) scene.scaleSceneView(e.escala);
          scene.showBasePlate();
          scene.idle(15);
          for (let y = 1; y <= e.capas; y++) {
            scene.world.showSection(util.select.layer(y), Facing.DOWN);
            scene.idle(6);
          }
          e.giran.forEach((p) => scene.world.setKineticSpeed(util.select.position(p[0], p[1], p[2]), 32));
          scene.idle(10);
          e.textos.forEach((t, i) => {
            let marca = util.select.position(t.marcar[0][0], t.marcar[0][1], t.marcar[0][2]);
            for (let k = 1; k < t.marcar.length; k++) {
              marca = marca.add(util.select.position(t.marcar[k][0], t.marcar[k][1], t.marcar[k][2]));
            }
            scene.overlay.showOutline(PonderPalette.GREEN, `texto${i}`, marca, 80);
            scene.text(80, t.texto, t.pos).placeNearTarget().attachKeyFrame();
            scene.idle(90);
          });
        });
    });
  });
})();
"""


def generar(salida: Path = REPO) -> list[Path]:
    """Escribe las plantillas, el script y los textos bajo «salida» (el repositorio, o una carpeta de prueba)."""
    textos = json.loads(FUENTE.read_text(encoding="utf-8"))
    todas = estructuras()
    maquinas = sorted([f"astralplus:{p.stem}" for p in MAQUINAS.glob("*.json")] + DEL_PACK)
    if sorted(todas) != maquinas:
        raise SystemExit(f"Máquinas sin receta o recetas sin máquina: {sorted(set(todas) ^ set(maquinas))}")
    escritos = []

    def escribir(destino: Path, datos: bytes) -> None:
        archivo = salida / destino.relative_to(REPO)
        archivo.parent.mkdir(parents=True, exist_ok=True)
        archivo.write_bytes(datos)
        escritos.append(archivo)

    escenas = []
    idiomas: dict[str, dict[str, str]] = {"en_us": {}, "es_es": {}}
    for maquina in maquinas:
        nombre = maquina.split(":", 1)[1]
        datos = plantilla(maquina, todas[maquina], maquina in CON_EJE)
        escribir(PLANTILLAS / f"{nombre}.nbt", nbt.escribir(datos))
        escenas.append(_escena(maquina, todas[maquina], textos[nombre]))
        base = f"kubejs.ponder.astralplus_{nombre}"
        for idioma, corto in (("en_us", "en"), ("es_es", "es")):
            idiomas[idioma][f"{base}.header"] = textos[nombre]["titulo"][corto]
            for n, t in enumerate(textos[nombre]["textos"], start=1):
                idiomas[idioma][f"{base}.text_{n}"] = t[corto]

    datos = json.dumps(escenas, ensure_ascii=False, indent=2).replace("\n", "\n  ")
    escribir(ESCENAS, (SCRIPT % datos).encode("utf-8"))
    for idioma, claves in idiomas.items():
        escribir(IDIOMAS / f"{idioma}.json", escribir_textos(claves))
    return escritos


if __name__ == "__main__":
    for archivo in generar():
        print(archivo.relative_to(REPO).as_posix())

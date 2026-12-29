"""La mena de minerales impuros, el Taladro Subatómico y la pepita de bedrock (mod_wakanda/).

Escribe los modelos, los textos, las recetas y las texturas, y compila el mod igual que el del guardián.
Uso: py tools/wakanda/objetos.py   →   dist/pruebas/astralplus-wakanda-<versión>.jar
Es una prueba: el jar no va en overlay/, así que no entra en el paquete de los jugadores."""
import json
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path[:0] = [str(AQUI), str(AQUI.parent), str(AQUI.parent / "jefe")]
import compilar as _jefe  # noqa: E402
import rutas  # noqa: E402
import dibujos  # noqa: E402
import taladro3d  # noqa: E402

VERSION = "0.2.1"
ID = "astralplus_wakanda"
FUENTE = rutas.REPO / "mod_wakanda"
JAR = rutas.REPO / f"dist/pruebas/astralplus-wakanda-{VERSION}.jar"
MATERIALES = {"C": "ad_astra:calorite_block", "Y": "yttr:yttrium_block", "B": "yttr:bedrock_shard", "H": "create:brass_hand",
              "I": "techreborn:industrial_circuit", "S": "astraladditions:fragile_item_2", "U": "createastral:subatomic_ingot"}
FILAS = ("C YBY  ", "HCISUUU", "C YBY  ")  # la tabla del documento
MONTAJE, VUELTAS = ("yttr:bedrock_shard", "minecraft:nether_star", "yttr:yttrium_ingot"), 3
T = f"tooltip.{ID}."
TEXTOS = {
    f"block.{ID}.impure_ore": ("Mena de minerales impuros", "Impure Mineral Ore"),
    f"item.{ID}.subatomic_drill": ("Taladro Subatómico", "Subatomic Drill"),
    f"item.{ID}.incomplete_subatomic_drill": ("Taladro Subatómico incompleto", "Incomplete Subatomic Drill"),
    f"item.{ID}.subatomic_drill_in_process": ("Taladro Subatómico incompleto", "Incomplete Subatomic Drill"),
    f"item.{ID}.bedrock_nugget": ("Pepita de bedrock", "Bedrock Nugget"),
    T + "ore": ("Solo suelta el mineral con el Taladro Subatómico", "Only drops its mineral to the Subatomic Drill"),
    T + "drill.uses": ("Quedan %s de %s usos: %s menas o %s bloques", "%s of %s uses left: %s ores or %s blocks"),
    T + "drill.any": ("Rompe cualquier bloque de un golpe. La mena tarda 20 segundos", "Breaks any block in one hit. The ore takes 20 seconds"),
    T + "drill.bedrock": ("Si rompe bedrock se gasta entero y da %s pepitas", "Breaking bedrock uses it up and gives %s nuggets"),
    T + "drill.near": ("Zumba y tiembla si hay una mena a menos de %s bloques", "Hums and shakes when an ore is within %s blocks"),
    T + "drill.careful": ("Cuidado: también rompe portales y el suelo del mundo", "Careful: it also breaks portals and the world floor"),
    T + "incomplete.speed": ("Mina como un pico de diamante", "Mines like a diamond pickaxe"),
    T + "incomplete.ore": ("De la mena de minerales impuros no saca nada", "Gets nothing out of Impure Mineral Ore")}


def _guardar(ruta: Path, datos) -> None:
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(json.dumps(datos, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")


def _en_la_mano():
    """En la mano va el modelo 3D: -z es hacia donde apunta el brazo. Lo demás es lo normal de cualquier objeto."""
    v = lambda giro, mueve, k: {"rotation": giro, "translation": mueve, "scale": [k] * 3}
    return {"ground": v([0, 0, 0], [0, 2, 0], .5), "head": v([0, 180, 0], [0, 13, 7], 1), "fixed": v([0, 180, 0], [0, 0, 0], 1),
            "thirdperson_righthand": v([0, 0, 0], [1.5, 3.5, -4.5], .55), "firstperson_righthand": v([10, 27, 0], [0, 1.5, -8], .5)}


def recursos() -> None:
    a, d = FUENTE / f"recursos/assets/{ID}", FUENTE / "recursos/data"
    dibujos.guardar(a / "textures")
    _guardar(a / "blockstates/impure_ore.json", {"variants": {"": {"model": f"{ID}:block/impure_ore"}}})
    _guardar(a / "models/block/impure_ore.json", {"parent": "minecraft:block/cube_all", "textures": {"all": f"{ID}:block/impure_ore"}})
    _guardar(a / "models/item/impure_ore.json", {"parent": f"{ID}:block/impure_ore"})
    _guardar(a / "models/item/bedrock_nugget.json", {"parent": "minecraft:item/generated", "textures": {"layer0": f"{ID}:item/bedrock_nugget"}})
    for n, t in (("incomplete_subatomic_drill_flat", "incomplete_subatomic_drill"), ("subatomic_drill_in_process", "incomplete_subatomic_drill"), ("subatomic_drill_body",) * 2, ("subatomic_drill_tip",) * 2):
        _guardar(a / f"models/item/{n}.json", {"parent": "minecraft:item/handheld", "textures": {"layer0": f"{ID}:item/{t}"}})
    for n, t in (("subatomic_drill", "subatomic_drill_tip"), ("incomplete_subatomic_drill",) * 2):
        _guardar(a / f"models/item/{n}.json", {"parent": "minecraft:builtin/entity", "gui_light": "front", "textures": {"particle": f"{ID}:item/{t}"}, "display": _en_la_mano()})
    modelos, textura = taladro3d.todo(f"{ID}:item/subatomic_drill_3d")
    textura.save(a / "textures/item/subatomic_drill_3d.png")
    for n, m in modelos.items():
        _guardar(a / f"models/item/{n}.json", m)
    for i, idioma in enumerate(("es_es", "en_us")):
        _guardar(a / f"lang/{idioma}.json", {k: t[i] for k, t in TEXTOS.items()})
    r = d / f"{ID}/recipes"
    _guardar(r / "incomplete_subatomic_drill.json", {"type": "create:mechanical_crafting", "pattern": list(FILAS), "key": {k: {"item": v} for k, v in MATERIALES.items()},
                                                     "result": {"item": f"{ID}:incomplete_subatomic_drill", "count": 1}, "acceptMirrored": False})
    paso = {"item": f"{ID}:subatomic_drill_in_process"}
    _guardar(r / "subatomic_drill.json", {"type": "create:sequenced_assembly", "ingredient": {"item": f"{ID}:incomplete_subatomic_drill"}, "transitionalItem": paso,
                                          "sequence": [{"type": "create:deploying", "ingredients": [paso, {"item": q}], "results": [paso]} for q in MONTAJE],
                                          "results": [{"item": f"{ID}:subatomic_drill"}], "loops": VUELTAS})
    _guardar(r / "bedrock_shard.json", {"type": "minecraft:crafting_shapeless", "ingredients": [{"item": f"{ID}:bedrock_nugget"}] * 9, "result": {"item": "yttr:bedrock_shard", "count": 1}})
    _guardar(d / f"{ID}/loot_tables/blocks/impure_ore.json", {"type": "minecraft:block"})
    _guardar(d / f"{ID}/tags/blocks/drill_immune.json", {"replace": False, "values": [{"id": f"astralplus_jefe:{n}", "required": False} for n in ("throne_seal", "sealed_bricks")]})
    _guardar(d / "minecraft/tags/blocks/mineable/pickaxe.json", {"replace": False, "values": [f"{ID}:impure_ore"]})
    _guardar(FUENTE / f"recursos/{ID}.mixins.json", {"required": True, "package": "astralplus.wakanda.mixin", "compatibilityLevel": "JAVA_17",
                                                     "mixins": ["BloqueMixin"], "client": ["RitmoMixin", "ManoMixin", "BrazoMixin", "GolpeMixin"], "injectors": {"defaultRequire": 1}})
    _guardar(FUENTE / "recursos/fabric.mod.json", {
        "schemaVersion": 1, "id": ID, "version": VERSION, "name": "Create: Astral Plus - Wakanda",
        "description": "Impure Mineral Ore and the Subatomic Drill. / La mena de minerales impuros y el Taladro Subatómico.", "authors": ["Create: Astral Plus"], "environment": "*",
        "entrypoints": {"main": ["astralplus.wakanda.WakandaMod"], "client": ["astralplus.wakanda.cliente.WakandaCliente"]}, "mixins": [f"{ID}.mixins.json"],
        "depends": {"fabricloader": ">=0.14.0", "minecraft": "1.18.2", "fabric": "*", "astralplus_refineria": "*"}})


def compilar(destino: Path = JAR) -> Path:
    antes = _jefe.FUENTE
    _jefe.FUENTE = FUENTE
    try:
        return _jefe.compilar(destino)
    finally:
        _jefe.FUENTE = antes


if __name__ == "__main__":
    recursos()
    print(compilar())

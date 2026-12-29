"""Texturas del mod del guardián: el Colmillo Dorado (dibujado, no hay ninguno parecido que recolorear), el efecto «En tierra» y la luz del trono.
Uso: py tools/jefe/texturas.py"""
import colorsys
import io
import json
import sys
import zipfile
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import rutas  # noqa: E402

A = rutas.REPO / "mod_jefe/recursos/assets/astralplus_jefe"
COLOR = {"k": "2a1406", "o": "7a3f0c", "a": "b8701a", "d": "e0a02c", "D": "f6cf5a", "b": "fff2b0", "n": "15131c", "g": "2c2838", "m": "6a2bb8", "M": "a85cff", "L": "dcb8ff"}
HUEVOS = ("guardian", "demon_spirit", "war_rhino", "anansi", "royal_guard", "white_gorilla",
          "corrupted_panther", "sobek_crocodile", "sekhmet_lioness", "simbi", "swarm", "winged_guard", "sound_elephant")
COLMILLO = """
................
...kkkkk........
..kgngngk.......
.kgMmMMgnk......
.kmMLLMMmk......
.kDmMMmMdok.....
.kDbDDddaok.....
..kDbDDdaaok....
..kaDbDddaok....
...kaDbDdaaok...
....kaDbDdaok...
.....koDbDdaok..
......kkaDbdaok.
........kkoDbdok
..........kkoabk
............kkk.
"""


def colmillo() -> Image.Image:
    im = Image.new("RGBA", (16, 16))
    for y, fila in enumerate(COLMILLO.strip().splitlines()):
        for x, c in enumerate(fila):
            if c != ".":
                im.putpixel((x, y), (*bytes.fromhex(COLOR[c]), 255))
    return im


def en_tierra() -> Image.Image:
    """El icono de «caída lenta» de Minecraft, en morado y boca abajo."""
    jar = rutas.CURSEFORGE / "Install/versions/1.18.2/1.18.2.jar"
    with zipfile.ZipFile(jar) as z:
        im = Image.open(io.BytesIO(z.read("assets/minecraft/textures/mob_effect/slow_falling.png"))).convert("RGBA").transpose(Image.FLIP_TOP_BOTTOM)
    for x in range(im.width):
        for y in range(im.height):
            r, g, b, a = im.getpixel((x, y))
            h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
            im.putpixel((x, y), (*(round(c * 255) for c in colorsys.hsv_to_rgb(.75, min(1, s + .45), v)), a))
    return im


def enredado() -> Image.Image:
    """El icono de «Enredado»: la telaraña de Minecraft, en morado."""
    with zipfile.ZipFile(rutas.CURSEFORGE / "Install/versions/1.18.2/1.18.2.jar") as z:
        t = Image.open(io.BytesIO(z.read("assets/minecraft/textures/block/cobweb.png"))).convert("RGBA")
    im = Image.new("RGBA", (18, 18))
    for x in range(16):
        for y in range(16):
            r, g, b, a = t.getpixel((x, y))
            if a:
                im.putpixel((x + 1, y + 1), (round(r * .78), round(g * .5), b, 255))
    return im


def luz() -> Image.Image:
    """La luz del trono: la linterna de mar de Minecraft (su primer fotograma), con el morado del traje."""
    with zipfile.ZipFile(rutas.CURSEFORGE / "Install/versions/1.18.2/1.18.2.jar") as z:
        im = Image.open(io.BytesIO(z.read("assets/minecraft/textures/block/sea_lantern.png"))).convert("RGB").crop((0, 0, 16, 16))
    gris = [sum(p) / 3 for p in im.getdata()]
    a, b = min(gris), max(gris)
    oscuro, claro = (132, 44, 236), (216, 160, 255)
    im.putdata([tuple(round(o + (c - o) * ((g - a) / (b - a)) ** 1.3) for o, c in zip(oscuro, claro)) for g in gris])
    return im


def sello() -> Image.Image:
    """El sello del tesoro: la piedra negra cincelada de Minecraft con el relieve en luz morada y el borde dorado."""
    with zipfile.ZipFile(rutas.CURSEFORGE / "Install/versions/1.18.2/1.18.2.jar") as z:
        im = Image.open(io.BytesIO(z.read("assets/minecraft/textures/block/chiseled_polished_blackstone.png"))).convert("RGB")
    gris = [sum(p) / 3 for p in im.getdata()]
    a, b = min(gris), max(gris)
    tramos = ((26, 14, 40), (92, 34, 170), (168, 92, 255), (226, 190, 255))
    datos = []
    for i, g in enumerate(gris):
        x, y = i % 16, i // 16
        t = (g - a) / (b - a)
        k = min(2, int(t * 3))
        q = tuple(round(u + (v - u) * (t * 3 - k)) for u, v in zip(tramos[k], tramos[k + 1]))
        datos.append(tuple(round(c * (.6 + .4 * t)) for c in (246, 207, 90)) if x in (0, 15) or y in (0, 15) else q)
    im.putdata(datos)
    return im


def main() -> None:
    for ruta, im in (("item/golden_fang", colmillo()), ("mob_effect/grounded", en_tierra()), ("mob_effect/tangled", enredado()), ("block/throne_light", luz()), ("block/throne_seal", sello())):
        f = A / f"textures/{ruta}.png"
        f.parent.mkdir(parents=True, exist_ok=True)
        im.save(f)
    for d in ("models/item", "models/block", "blockstates"):
        (A / d).mkdir(parents=True, exist_ok=True)
    for n, t in (("throne_seal", "astralplus_jefe:block/throne_seal"), ("sealed_bricks", "minecraft:block/polished_blackstone_bricks")):
        for f, m in ((f"models/block/{n}", {"parent": "minecraft:block/cube_all", "textures": {"all": t}}), (f"blockstates/{n}", {"variants": {"": {"model": f"astralplus_jefe:block/{n}"}}})):
            (A / f"{f}.json").write_text(json.dumps(m, indent=2) + "\n", encoding="utf-8", newline="\n")
    B = "astralplus_jefe:block/throne_light"
    for f, m in (("models/block/throne_light", {"parent": "minecraft:block/cube_all", "textures": {"all": B}}), ("blockstates/throne_light", {"variants": {"": {"model": B}}}),
                 ("models/item/throne_light", {"parent": B})):
        (A / f"{f}.json").write_text(json.dumps(m, indent=2) + "\n", encoding="utf-8", newline="\n")
    for n, m in (("golden_fang", {"parent": "minecraft:item/generated", "textures": {"layer0": "astralplus_jefe:item/golden_fang"}}),
                 *((f"{n}_spawn_egg", {"parent": "minecraft:item/template_spawn_egg"}) for n in HUEVOS)):
        (A / f"models/item/{n}.json").write_text(json.dumps(m, indent=2) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()

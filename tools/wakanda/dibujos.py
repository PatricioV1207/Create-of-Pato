"""Texturas de la mena, la pepita y los taladros (mod_wakanda/).

Los taladros son los dos dibujos del documento del grupo, reducidos a 128×128 y sin retocar. La mena y la pepita, que no
tienen dibujo, son las de Minecraft con otros colores."""
import sys
import zipfile
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import rutas  # noqa: E402

DIBUJOS = rutas.REPO / "docs/planes/capitulo-7-wakanda/taladro"
MINECRAFT = rutas.CURSEFORGE / "Install/versions/1.18.2/1.18.2.jar"


def rgb(t):
    return tuple(int(t[i:i + 2], 16) for i in (1, 3, 5))


ROCA = [rgb(t) for t in ("#2a2636", "#4a4460", "#6b6485", "#8a83a6", "#aaa4c4")]  # los del Mineral impuro
MOTAS = [rgb(t) for t in ("#b57bff", "#6fc0b2", "#5b93dc")]  # Vibranium, itrio y silicio
BEDROCK = [rgb(t) for t in ("#0c0c0c", "#1f1f1f", "#343434", "#575757", "#8f8f8f")]


def de_minecraft(n):
    with zipfile.ZipFile(MINECRAFT) as z, z.open(f"assets/minecraft/textures/{n}.png") as f:
        return Image.open(f).convert("RGBA")


def _rampa(im, puntos, tonos, brillo=None):
    """Cambia el color de esos puntos, de oscuro a claro, sin tocar el dibujo."""
    orden = sorted(sum(im.getpixel(p)[:3]) for p in puntos)
    for x, y in puntos:
        k = sum(q < sum(im.getpixel((x, y))[:3]) for q in orden) / len(orden)
        im.putpixel((x, y), (*(brillo(x, y) if brillo and k > .8 else tonos[min(len(tonos) - 1, int(k * len(tonos)))]), 255))
    return im


def mena(de="copper_ore"):
    im = de_minecraft(f"block/{de}")
    vetas = [(x, y) for y in range(16) for x in range(16) if max(im.getpixel((x, y))[:3]) - min(im.getpixel((x, y))[:3]) > 24]
    return _rampa(im, vetas, ROCA, lambda x, y: MOTAS[(x + 2 * y) // 4 % 3])


def pepita():
    im = de_minecraft("item/iron_nugget")
    return _rampa(im, [(x, y) for y in range(16) for x in range(16) if im.getpixel((x, y))[3]], BEDROCK)


def guardar(carpeta: Path) -> None:
    (carpeta / "block").mkdir(parents=True, exist_ok=True)
    (carpeta / "item").mkdir(parents=True, exist_ok=True)
    mena().save(carpeta / "block/impure_ore.png")
    pepita().save(carpeta / "item/bedrock_nugget.png")
    for de, a in (("incompleto", "incomplete_subatomic_drill"), ("cuerpo", "subatomic_drill_body"), ("punta", "subatomic_drill_tip")):
        (carpeta / f"item/{a}.png").write_bytes((DIBUJOS / f"taladro_{de}.png").read_bytes())

"""Texturas de la refinería, todas a 16 píxeles por bloque.

Las que eligió Patricio (docs/planes/capitulo-7-wakanda/refineria/codex/texturas) se copian sin tocar un píxel. Aquí solo se
sacan de ellas las paredes de dentro del depósito, el cristal de la cámara y el aro del ducto sin color, y se dibujan las tapas grandes con el diseño de cuerpo_tapa: esa mide
16 píxeles, y estirada sobre el tambor, que tiene más de dos bloques de alto, se veía borrosa."""
import io
import json
import math
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw

import rutas

LIQUIDOS = {"liquido_silicio": "molten_refined_silicon", "liquido_vibranium": "molten_dormant_vibranium"}
# Marco, luz, medio y sombra de cada tarjeta, y su pantalla: fondo y dibujo. Copian las tres del documento del grupo.
TARJETAS = {1: ("#0a3a5e", "#5be0f5", "#07a0d8", "#0b5f9e", "#0c4a72", "#9ff2ff"), 2: ("#3d060c", "#f2543c", "#c0141e", "#8a0a14", "#a31a12", "#ff9a6a"),
            3: ("#3c3f4b", "#f4f5f8", "#c4c7d1", "#8d91a0", "#2b2e38", "#c4c7d1")}
BOCETOS = rutas.REPO / "docs/planes/capitulo-7-wakanda/refineria/codex/texturas"
COPIAS = ("cuerpo_lado", "aro", "deposito_lado", "deposito_ventana", "placa_lado", "placa_arriba", "soporte", "columna", "pupitre_lado", "pupitre_pantalla", "nucleo",
          "camara_cristal", "ducto_itrio", "ducto_vibranium", "liquido_silicio", "liquido_vibranium")
DE_PASO = ("camara_cristal", "ducto_itrio", "ducto_vibranium", "liquido_silicio", "liquido_vibranium")  # solo sirven para sacar otras
FONDO, NEGRO, METAL, MEDIO, CLARO, BRILLO = ("#2a253b", "#1a1626", "#3f3854", "#5d557a", "#857ca6", "#c3bdd8")


def rgb(t):
    return tuple(int(t[i:i + 2], 16) for i in (1, 3, 5)) + (255,)


def tapa(lado, radio, junta=None):
    """cuerpo_tapa a su tamaño real: borde oscuro, filo claro arriba a la izquierda y negro abajo a la derecha. radio en píxeles."""
    im = Image.new("RGBA", (lado, lado), rgb(FONDO))
    m = lado / 2

    def d(x, y):
        u, v = abs(x + .5 - m), abs(y + .5 - m)
        return max(u, v, (u + v) / math.sqrt(2))

    def filo(x, y, r):
        """El píxel está dentro de r y tiene un vecino fuera: contorno de un píxel justo."""
        return d(x, y) <= r and max(d(x - 1, y), d(x + 1, y), d(x, y - 1), d(x, y + 1)) > r

    junta = lado > 32 if junta is None else junta  # la del tambor lleva además una junta y remaches
    r1, r2 = radio - 1.5, radio * .66
    for y in range(lado):
        for x in range(lado):
            u, v = x + .5 - m, y + .5 - m
            luz = -(u + v) / math.hypot(u, v)  # de 1,4 arriba a la izquierda a -1,4 abajo a la derecha
            t = METAL if d(x, y) <= r1 else FONDO
            if filo(x, y, r1):
                t = BRILLO if luz > 1.38 else CLARO if luz > .75 else MEDIO if luz > -.45 else NEGRO
            elif junta and filo(x, y, r2):
                t = FONDO
            elif junta and filo(x, y, r2 - 1) and luz > .6:
                t = MEDIO
            im.putpixel((x, y), rgb(t))
    if junta:
        for k in range(8):  # los mismos remaches de cuerpo_lado, uno por lado
            a, r = math.pi / 4 * k, radio * .8
            x, y = math.floor(m + r * math.cos(a)), math.floor(m + r * math.sin(a))
            im.putpixel((x, y), rgb(CLARO))
            im.putpixel((x, y + 1), rgb(FONDO))
    return im


def oscuro(im):
    """La misma pared vista por dentro: cada tono baja, y los huecos de la ventana coinciden."""
    baja = {rgb(a): rgb(b) for a, b in ((NEGRO, NEGRO), (FONDO, NEGRO), (METAL, NEGRO), (MEDIO, FONDO), (CLARO, FONDO), (BRILLO, METAL))}
    s = im.convert("RGBA")
    s.putdata([baja.get(p, p) if p[3] else (0, 0, 0, 0) for p in s.getdata()])
    return s


def cristal(im, dentro):
    """El vidrio de la cámara tumbado: queda la barra de cada arista, seguida de punta a punta, y los brillos."""
    s = im.convert("RGBA")
    for y in range(16):
        for x in range(16):
            if y == 0: s.putpixel((x, y), rgb(FONDO if dentro else CLARO))
            elif y == 15: s.putpixel((x, y), rgb(NEGRO if dentro else METAL))
            elif dentro or x in (0, 15): s.putpixel((x, y), (0, 0, 0, 0))
    return s


def ducto(itrio, vibranium):
    """Saca la boca con el aro de metal, para cuando no hay líquido, y el aro suelto en grises, que el juego tiñe con el líquido real."""
    a, b = itrio.convert("RGBA"), vibranium.convert("RGBA")
    metal, aro = b.copy(), Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    for y in range(16):
        for x in range(16):
            p, q = a.getpixel((x, y)), b.getpixel((x, y))
            if p != q:  # lo que cambia de un ducto a otro es el aro
                g = 255 if q[0] > 170 else 204 if q[0] > 125 else 140
                aro.putpixel((x, y), (g, g, g, 255))
                metal.putpixel((x, y), (107 * g // 204, 100 * g // 204, 136 * g // 204, 255))  # sin líquido, del color del metal
    return metal, aro


def tarjeta(n):
    """La mejora como objeto: el dibujo del documento del grupo copiado cuadro a cuadro (30×27, en 32×32)."""
    return Image.open(BOCETOS.parent.parent / f"mejoras/tarjeta_{n}.png").convert("RGBA")


def ranura(cuerpo, n):
    """El frente del pupitre con su ranura, y la tarjeta metida."""
    im = cuerpo.convert("RGBA")
    d = ImageDraw.Draw(im)
    d.rectangle((0, 11, 15, 15), fill=rgb(METAL))
    d.line((0, 11, 15, 11), fill=rgb(MEDIO))
    d.line((0, 15, 15, 15), fill=rgb(NEGRO))
    d.line((15, 11, 15, 15), fill=rgb(NEGRO))
    d.rectangle((4, 12, 11, 14), fill=rgb(NEGRO))
    if n:
        _, luz, medio, _, _, _ = map(rgb, TARJETAS[n])
        d.rectangle((5, 12, 10, 14), fill=medio)
        d.rectangle((7, 12, 9, 13), fill=luz)
        for x in (5, 7, 9):
            im.putpixel((x, 14), rgb("#ffcf4a"))
    return im


def animado(im, corre):
    """Los fotogramas de un líquido, uno debajo de otro: quieto se desliza de lado y corriendo, hacia abajo."""
    im = im.convert("RGBA")
    if corre:  # Minecraft usa aquí texturas del doble de tamaño
        doble = Image.new("RGBA", (32, 32))
        for k in range(4):
            doble.paste(im, (k % 2 * 16, k // 2 * 16))
        im = doble
    s = Image.new("RGBA", (im.width, im.height * 16))
    for k in range(16):
        s.paste(ImageChops.offset(im, 0 if corre else k, k if corre else 0), (0, im.height * k))
    return s


def tonos(im):
    """Los colores de un líquido, de oscuro a claro."""
    return sorted({p for p in im.convert("RGBA").getdata() if p[3]}, key=sum)


def cubo(lava, liquido):
    """El cubo de lava de Minecraft con el líquido de otro color."""
    im, t = lava.convert("RGBA"), tonos(liquido)
    for y in range(16):
        for x in range(16):
            r, g, b, a = im.getpixel((x, y))
            if a and r - b > 20:  # lo naranja
                im.putpixel((x, y), t[min(len(t) - 1, (r + g) * len(t) // 460)])
    return im


def mineral(hierro):
    """El hierro en bruto de Minecraft en roca oscura, con motas de los tres minerales: Vibranium, itrio y silicio."""
    im = hierro.convert("RGBA")
    luces = sorted(sum(p[:3]) for p in im.getdata() if p[3])
    rampa = [rgb(t) for t in ("#2a2636", "#4a4460", "#6b6485", "#8a83a6", "#aaa4c4")]
    motas = [rgb(t) for t in ("#b57bff", "#6fc0b2", "#5b93dc")]
    for y in range(16):
        for x in range(16):
            p = im.getpixel((x, y))
            if p[3]:
                k = sum(q < sum(p[:3]) for q in luces) / len(luces)
                im.putpixel((x, y), motas[(x + 2 * y) // 4 % 3] if k > .86 else rampa[min(4, int(k / .86 * 5))])
    return im


def menu():
    """La pantalla del pupitre. Las medidas son las de PupitreMenu.java y PupitrePantalla.java."""
    im = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    def hueco(x, y, an, al, fondo=NEGRO):
        """Un hueco hundido alrededor de una zona de an × al."""
        d.rectangle((x - 1, y - 1, x + an, y + al), fill=rgb(CLARO))
        d.line((x - 1, y - 1, x + an - 1, y - 1), fill=rgb(NEGRO))
        d.line((x - 1, y - 1, x - 1, y + al - 1), fill=rgb(NEGRO))
        d.rectangle((x, y, x + an - 1, y + al - 1), fill=rgb(fondo))

    d.rectangle((0, 0, 175, 187), fill=rgb(NEGRO))
    d.rectangle((1, 1, 174, 186), fill=rgb(METAL))
    d.line((1, 1, 173, 1), fill=rgb(CLARO))
    d.line((1, 1, 1, 185), fill=rgb(CLARO))
    d.line((2, 186, 174, 186), fill=rgb(FONDO))
    d.line((174, 2, 174, 186), fill=rgb(FONDO))
    d.line((2, 99, 173, 99), fill=rgb(NEGRO))
    d.line((2, 100, 173, 100), fill=rgb(MEDIO))
    for x, y in ((3, 3), (171, 3), (3, 184), (171, 184)):  # remaches, como en la máquina
        im.putpixel((x, y), rgb(BRILLO))
        im.putpixel((x, y + 1), rgb(NEGRO))
    hueco(9, 21, 12, 52)
    for x, y in [(34, 24), (34, 54)] + [(8 + 18 * i, 106 + 18 * j) for i in range(9) for j in range(3)] + [(8 + 18 * i, 164) for i in range(9)]:
        hueco(x, y, 16, 16, FONDO)
    hueco(58, 28, 40, 9)
    for i in range(3):
        hueco(107 + 21 * i, 21, 14, 52)
    hueco(7, 81, 162, 13)
    # sombra de la tarjeta en su ranura vacía
    silueta = tarjeta(1).getchannel("A").resize((16, 16), Image.NEAREST)
    for y in range(16):
        for x in range(16):
            if silueta.getpixel((x, y)) and (x + y) % 2 == 0:
                im.putpixel((34 + x, 54 + y), rgb(METAL))
    # Piezas sueltas: energía llena, avance con el color de cada mejora y las rayas de los depósitos
    for y in range(52):
        for x in range(12):
            im.putpixel((176 + x, y), rgb("#5b1fc0" if y % 4 == 3 else "#eadbff" if x < 2 else "#8a3ffc" if x > 8 else "#b57bff"))
    for n in range(4):
        luz, medio, sombra = ("#eadbff", "#b57bff", "#8a3ffc") if n == 0 else TARJETAS[n][1:4]
        for y in range(9):
            for x in range(40):
                im.putpixel((176 + x, 56 + 12 * n + y), rgb(luz if y < 2 else sombra if y > 6 or x % 5 == 4 else medio))
    for k in range(1, 4):
        d.line((192, 13 * k, 192 + (7 if k == 2 else 4), 13 * k), fill=rgb(BRILLO))
    return im


def guardar(carpeta: Path) -> None:
    carpeta.mkdir(parents=True, exist_ok=True)
    if BOCETOS.is_dir():  # los bocetos solo están en este PC; sin ellos valen las copias que ya tiene el mod
        for n in COPIAS:
            if n in DE_PASO:
                continue
            (carpeta / f"{n}.png").write_bytes((BOCETOS / f"{n}.png").read_bytes())
        paso = {n: Image.open(BOCETOS / f"{n}.png") for n in DE_PASO}
        cristal(paso["camara_cristal"], False).save(carpeta / "cristal.png")
        cristal(paso["camara_cristal"], True).save(carpeta / "interior_cristal.png")
        for n, im in zip(("ducto", "ducto_aro"), ducto(paso["ducto_itrio"], paso["ducto_vibranium"])):
            im.save(carpeta / f"{n}.png")
        import texturas  # solo para leer dos dibujos de Minecraft
        de_minecraft = lambda n: Image.open(io.BytesIO(texturas._leer_fuente(("minecraft",), f"assets/minecraft/textures/item/{n}.png")))
        objetos = carpeta.with_name("item")
        objetos.mkdir(exist_ok=True)
        mineral(de_minecraft("raw_iron")).save(objetos / "impure_mineral.png")
        for q, n in LIQUIDOS.items():
            for sufijo, corre, ritmo in (("still", False, 6), ("flow", True, 3)):
                animado(paso[q], corre).save(carpeta / f"{n}_{sufijo}.png")
                (carpeta / f"{n}_{sufijo}.png.mcmeta").write_text(json.dumps({"animation": {"frametime": ritmo}}) + "\n", encoding="utf-8", newline="\n")
            cubo(de_minecraft("lava_bucket"), paso[q]).save(objetos / f"{n}_bucket.png")
        for n in (1, 2, 3):  # el cristal de cada mejora, como en la lámina que vio Patricio
            (carpeta / f"nucleo_{n}.png").write_bytes((BOCETOS.parent.parent / f"mejoras/nucleo_{n}.png").read_bytes())
            tarjeta(n).save(objetos / f"upgrade_tier_{n}.png")
        for de, a in (("lado", "side"), ("arriba", "top"), ("abajo", "bottom")):
            (carpeta / f"subatomic_block_{a}.png").write_bytes((BOCETOS.parent.parent / f"bloque-subatomico/bloque_{de}.png").read_bytes())
    pantallas = carpeta.parent / "gui"
    pantallas.mkdir(exist_ok=True)
    menu().save(pantallas / "refinery.png")
    for n in range(4):
        ranura(Image.open(carpeta / "cuerpo_lado.png"), n).save(carpeta / f"pupitre_ranura_{n}.png")
    for n in ("lado", "ventana"):
        oscuro(Image.open(carpeta / f"deposito_{n}.png")).save(carpeta / f"interior_{n}.png")
    for n, lado, r in (("19", 64, 19.31), ("16", 64, 15.83), ("12", 32, 11.97), ("10", 32, 9.66), ("7", 32, 6.72)):
        tapa(lado, r, False).save(carpeta / f"tapa_{n}.png")
    tapa(64, 20.75).save(carpeta / "tapa_tambor.png")
    tapa(32, 13.17).save(carpeta / "tapa_deposito.png")

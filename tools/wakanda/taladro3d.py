"""El taladro en 3D, para la mano. En el inventario sigue saliendo el dibujo del documento.

Las medidas van en píxeles (16 son un bloque). El eje del taladro es z, por x = y = 8, y la punta mira a z pequeñas.
Cada cara tiene su propio trozo de textura, pintado a su tamaño con los colores del dibujo: 2 puntos por píxel de modelo."""
import math
import random

from PIL import Image

FINO = 2  # puntos de textura por píxel de modelo
LADO = 256  # de la textura
TONOS = {  # de oscuro a claro, sacados de los dos dibujos del documento
    "metal": ("#141416", "#26262b", "#38373c", "#4c4a50", "#6b6a71"),
    "claro": ("#26262b", "#434246", "#5c5a61", "#77757d", "#92949e"),
    "verde": ("#1a2e2f", "#2c4649", "#3f6568", "#507b7c", "#74a3a2"),
    "rojo": ("#481b32", "#761d3f", "#b33551", "#d5495f", "#ef7f74"),
    "granate": ("#2a0f1f", "#3a1428", "#481b32", "#5c2140", "#761d3f"),
    "negro": ("#0a0a0b", "#0f0f10", "#161518", "#1e1e20", "#26262b"),
    "nucleo": ("#8fe0dc", "#b5f1ed", "#d2f7f4", "#effffe", "#ffffff"),
    "blanco": ("#92949e", "#bac4cc", "#d1e6eb", "#defbfc", "#ffffff"),
    "gris": ("#7c808b", "#92949e", "#b4bcc5", "#cbd3da", "#e4ecf0"),
    "filo": ("#2e2c33", "#434650", "#596369", "#6c727c", "#83879a"),
    "morado": ("#3e3945", "#575061", "#6c6480", "#8579a0", "#a595bd"),
    "sombra": ("#1f1b24", "#2d2738", "#3a3349", "#443c55", "#575061"),
    "canto": ("#111014", "#1b191e", "#231f2a", "#2d2738", "#3a3349")}


def rgb(t):
    return tuple(int(t[i:i + 2], 16) for i in (1, 3, 5))


def caja(x0, y0, z0, x1, y1, z1, tono, giro=0, eje="z", quita=(), **otros):
    """otros: el tono de alguna cara suelta, por ejemplo south="negro"."""
    e = {"from": [x0, y0, z0], "to": [x1, y1, z1], "tonos": {c: otros.get(c, tono) for c in ("north", "south", "east", "west", "up", "down") if c not in quita}}
    if giro:
        e["rotation"] = {"origin": [8, 8, (z0 + z1) / 2], "axis": eje, "angle": giro}
    return e


def tubo(r, z0, z1, tono, **otros):
    """Cilindro de 8 lados a lo largo del taladro."""
    m, s = r * math.tan(math.pi / 8), []
    for k, (a, b, giro) in enumerate(((r, m, 0), (m, r, 0), (r, m, 45), (m, r, 45))):
        h = k * .015  # las tapas de las cuatro cajas, a distinta altura
        s.append(caja(8 - a, 8 - b, z0 + h, 8 + a, 8 + b, z1 - h, tono, giro, quita=("up", "down") if a > b else ("east", "west"), **otros))
    return s


def cuerpo():
    s = tubo(4.4, 25.2, 27.4, "claro") + tubo(3.3, 27.4, 28.4, "metal")  # tapa trasera
    s += [caja(6.6, 5.9, 28.3, 9.4, 10.1, 28.55, "negro")]  # el agujero
    s += [caja(4.6, 9.6, 27.2, 6.2, 11.2, 28.8, "claro"), caja(9.8, 4.8, 27.2, 11.4, 6.4, 28.8, "claro")]  # los dos tornillos del dibujo
    s += tubo(4.5, 18.6, 25.3, "granate")
    for i in range(4):
        s += tubo(5.3, 19 + 1.62 * i, 20 + 1.62 * i, "rojo")  # la rejilla
    s += tubo(3.1, 4.5, 18.8, "negro")  # por dentro
    s += tubo(4.6, 17.2, 18.6, "metal") + tubo(4.2, 7, 8.2, "metal") + tubo(4.2, 14.8, 15.8, "metal")
    s += [caja(3.9, 12.2, 5.2, 12.1, 13.6, 18, "verde"), caja(4.9, 13.5, 6.6, 11.1, 14.2, 16.4, "verde")]  # blindaje de arriba
    for g in (45, -45):
        s.append(caja(5.6, 12.4, 5.6, 10.4, 13.5, 17.6, "verde", g))
    s += [caja(4.4, 2.6, 4.9, 11.6, 3.7, 18, "verde")]  # y de abajo
    for x0, x1 in ((3, 4.4), (11.6, 13)):
        s += [caja(x0, 3.2, 5, x1, 5.6, 18, "verde"), caja(x0, 5.5, 5, x1, 11.4, 6.8, "verde"), caja(x0 + .2, 5.5, 16.6, x1 - .2, 10.8, 17.8, "metal")]
        s += [caja(x0 + .15, 5.4, 11.4, x1 - .15, 7, 13.6, "claro")]
    for x0, x1 in ((3.6, 4.3), (11.7, 12.4)):
        s += [caja(x0, 9.3, 12.6, x1, 10.1, 16.8, "rojo"), caja(x0, 7.6, 12.6, x1, 9.4, 13.4, "rojo")]  # el cable
    s += tubo(5.5, 2.4, 5, "metal") + tubo(4.9, 1.4, 2.5, "claro")  # collar
    s += [caja(2, 6.2, 2.7, 14, 9.8, 4.7, "claro"), caja(6.2, 2, 2.7, 9.8, 14, 4.7, "claro")]
    s += [caja(6.7, -2.2, 15.2, 9.3, 2.8, 18, "metal"), caja(6.5, -2.9, 15, 9.5, -2.1, 18.2, "claro"), caja(7.2, .8, 12.6, 8.8, 2.8, 13.6, "claro")]  # empuñadura y gatillo
    return s


def nucleo():
    return tubo(3.75, 8.4, 14.6, "nucleo")


def punta(claro, oscuro, filo):
    """Rodajas cuadradas, cada una girada un poco más que la anterior: hacen la espiral. Son los tres escalones del dibujo."""
    s, z, k = [], 1.5, 0
    for r0, r1, n in ((4.7, 3.2, 6), (3.7, 2.2, 6), (2.6, .5, 5)):
        for i in range(n):
            r, borde = r0 + (r1 - r0) * i / (n - 1), i == 0
            a, b = (filo, filo) if borde else (claro, oscuro)
            s.append(caja(8 - r, 8 - r, z - 1, 8 + r, 8 + r, z + .02, a, (0, 22.5, 45, -22.5)[k % 4], east=b, west=b, north=filo if borde else oscuro, south=filo))
            z, k = z - 1, k + 1
    return s


def _pinta(im, x, y, w, h, tono, azar):
    t = [rgb(c) for c in TONOS[tono]]
    for j in range(h):
        for i in range(w):
            k = 2
            if azar.random() < .1: k += azar.choice((-1, 1))
            if min(w, h) >= 12 and (i + 2 * j) % 34 in (9, 10, 11, 12, 13, 14): k = 3  # un reflejo en diagonal
            if w > 3 and i in (0, w - 1): k = 1
            if h > 2 and j == h - 1: k = 1
            if h > 2 and j == 0: k = 4 if h > 4 else 3
            im.putpixel((x + i, y + j), (*t[k], 255))
    if tono == "verde" and min(w, h) >= 9:  # los remaches cuadrados
        for i, j in ((2, h - 5), (w - 5, 3)):
            for a in range(3):
                for b in range(3): im.putpixel((x + i + a, y + j + b), (*t[0], 255))


def hacer(textura, grupos):
    """grupos: {modelo: cajas}. Devuelve los modelos de Minecraft y la textura."""
    caras = {"north": (0, 1), "south": (0, 1), "east": (2, 1), "west": (2, 1), "up": (0, 2), "down": (0, 2)}
    trozos = {}
    for cajas in grupos.values():
        for e in cajas:
            for c, tono in e["tonos"].items():
                w, h = (max(1, round((e["to"][q] - e["from"][q]) * FINO)) for q in caras[c])
                trozos[tono, w, h] = None
    im, azar, x, y, alto = Image.new("RGBA", (LADO, LADO), (0, 0, 0, 0)), random.Random(7), 0, 0, 0
    for tono, w, h in sorted(trozos, key=lambda q: (-q[2], -q[1], q[0])):
        if x + w > LADO: x, y, alto = 0, y + alto, 0
        if y + h > LADO: raise SystemExit("la textura del taladro se queda pequeña")
        trozos[tono, w, h] = (x, y)
        _pinta(im, x, y, w, h, tono, azar)
        x, alto = x + w, max(alto, h)
    k, modelos = 16 / LADO, {}
    for n, cajas in grupos.items():
        elementos = []
        for e in cajas:
            f = {}
            for c, tono in e["tonos"].items():
                w, h = (max(1, round((e["to"][q] - e["from"][q]) * FINO)) for q in caras[c])
                x, y = trozos[tono, w, h]
                f[c] = {"uv": [x * k, y * k, (x + w) * k, (y + h) * k], "texture": "#t"}
            r = {q: [round(v, 3) for v in e[q]] for q in ("from", "to")}
            if "rotation" in e: r["rotation"] = {**e["rotation"], "origin": [round(v, 3) for v in e["rotation"]["origin"]]}
            elementos.append({**r, "faces": f})
        modelos[n] = {"ambientocclusion": False, "textures": {"t": textura, "particle": textura}, "elements": elementos}
    return modelos, im


def todo(textura):
    return hacer(textura, {"subatomic_drill_3d_body": cuerpo(), "subatomic_drill_3d_core": nucleo(), "subatomic_drill_3d_tip": punta("blanco", "gris", "filo"),
                           "incomplete_subatomic_drill_3d_tip": punta("morado", "sombra", "canto")})

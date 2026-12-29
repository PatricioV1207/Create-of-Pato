"""El palacio del guardián: genera la dungeon del jefe como estructuras de Minecraft.   py tools/jefe/sala.py

Escribe en mod_jefe/recursos/: data/astralplus_jefe/structures/palace/<n>.nbt (piezas de 48 bloques como mucho) y
astralplus_jefe_sala.json (dónde va cada pieza). Después hay que recompilar el mod. En el juego se coloca con /guardian sala.

Origen: centro del salón, x a la derecha del que entra, z hacia la entrada (sur) y el trono al norte (z negativa).
El suelo son los bloques de y = 0; se pisa en y = 1. Casi todo es simétrico: `pon` escribe también el lado contrario.
"""
import json
import math
import sys
import zlib
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import nbt  # noqa: E402
from rutas import REPO  # noqa: E402

RECURSOS = REPO / "mod_jefe/recursos"
CARPETA = RECURSOS / "data/astralplus_jefe/structures/palace"
INDICE = RECURSOS / "astralplus_jefe_sala.json"
PIEZA = 48

M = "minecraft:"
AIRE, ORO, LUZ, NEON = M + "air", M + "gold_block", "astralplus_jefe:throne_light", M + "purple_stained_glass"
LADRILLO, LISO, TEJA, PIZARRA = (M + n for n in ("polished_blackstone_bricks", "polished_blackstone", "deepslate_tiles", "polished_deepslate"))
NEGRO, AMATISTA, OBSIDIANA, LLANTO = (M + n for n in ("black_concrete", "amethyst_block", "obsidian", "crying_obsidian"))
CLARO = M + "magenta_stained_glass"
SELLO, SELLADA = "astralplus_jefe:throne_seal", "astralplus_jefe:sealed_bricks"   # irrompibles: los quita el guardián al morir (Sala.abre)

# Medidas del salón
SALON = (-38, 26)            # z del interior
ANCHO, NAVE = 27, 18         # medio ancho interior y x de las columnas
COLUMNAS = (20, 10, 0, -10, -20, -30)
VENTANAS = (15, 5, -5, -15, -25)
TRONO = (0, 4, -34)          # donde pisa el guardián sentado
GUARDIAS = ((-4, 1, 60), (4, 1, 60), (-4, 1, 33), (4, 1, 33))   # a los lados de la alfombra de la galería, mirando a la entrada
AEREAS = ((-12, 12, 96), (12, 12, 96))   # vuelan sobre la plaza, delante de la fachada
EMBLEMA = -4                 # z del centro del emblema del suelo
FRENTE = 76                  # z donde acaba la terraza y empieza la escalera
BASE = -7                    # y de la base
PLAZA = 116                  # z donde acaba la plaza de la entrada


ESC = M + "polished_blackstone_brick_stairs[facing=%s,half=%s]"
MORADO = M + "purple_concrete"
CUPULA, RADIO = -4, 8        # z del centro de la cúpula, encima del emblema


def azar(x, y, z) -> float:
    return zlib.crc32(b"%d,%d,%d" % (x, y, z)) / 0xFFFFFFFF


def mezcla(*partes):
    """Un material hecho de varios bloques: mezcla((bloque, parte), …)."""
    total = sum(p for _, p in partes)

    def elige(x, y, z):
        r = azar(x, y, z) * total
        for b, p in partes:
            r -= p
            if r <= 0:
                return b
        return partes[0][0]
    return elige


MURO = mezcla((LADRILLO, 70), (M + "cracked_polished_blackstone_bricks", 10), (TEJA, 20))
PIEDRA = mezcla((M + "blackstone", 45), (TEJA, 30), (M + "cobbled_deepslate", 25))
TECHO = mezcla((TEJA, 75), (M + "cracked_deepslate_tiles", 10), (M + "deepslate_bricks", 15))
PELAJE = mezcla((NEGRO, 50), (LISO, 25), (M + "coal_block", 25))
BASALTO = mezcla((M + "smooth_basalt", 55), (PIZARRA, 30), (M + "polished_andesite", 15))
MURO_CLARO = mezcla((PIZARRA, 30), (M + "smooth_basalt", 35), (M + "deepslate_bricks", 20), (M + "andesite", 15))
CRISTAL = mezcla((NEON, 50), (AMATISTA, 35), (CLARO, 15))


def espejo(s: str) -> str:
    if "facing=east" in s:
        return s.replace("facing=east", "facing=west")
    return s.replace("facing=west", "facing=east")


class Obra(dict):
    def uno(self, x, y, z, s):
        self[x, y, z] = s(x, y, z) if callable(s) else s

    def pon(self, x, y, z, s):
        self.uno(x, y, z, s)
        if x:
            self.uno(-x, y, z, s if callable(s) else espejo(s))

    def caja(self, x1, y1, z1, x2, y2, z2, s):
        for y in range(y1, y2 + 1):
            for z in range(min(z1, z2), max(z1, z2) + 1):
                for x in range(x1, x2 + 1):
                    self.pon(x, y, z, s)

    def neon(self, x, y, z, dx=0, dy=0, dz=0):
        """Una luz con el material liso detrás, en la dirección dada."""
        self.pon(x, y, z, LUZ)
        self.pon(x + dx, y + dy, z + dz, LISO)


# ------------------------------------------------------------------ formas redondas

def capsula(p, a, b, r1, r2):
    ab = [b[i] - a[i] for i in range(3)]
    t = sum((p[i] - a[i]) * ab[i] for i in range(3)) / (sum(v * v for v in ab) or 1)
    t = min(1, max(0, t))
    return math.dist(p, [a[i] + ab[i] * t for i in range(3)]) - (r1 + (r2 - r1) * t)


def elipse(p, c, r):
    k = math.sqrt(sum(((p[i] - c[i]) / r[i]) ** 2 for i in range(3)))
    return (k - 1) * min(r)


def cabeza(o: Obra, cy, cz, e, boca=False, fondo=-99, piel=None):
    """Cabeza de pantera que mira a +z. e = escala (1 = 30 bloques de ancho). fondo = z por detrás de la que no se pone nada."""
    def dentro(x, y, z):
        p = (x, y, z)
        d = min(elipse(p, (0, 0, -3), (14.5, 13, 12)), elipse(p, (0, -5.5, 8), (8.5, 6.2, 8)), elipse(p, (9, -5, 2), (6.5, 6.5, 7)),
                capsula(p, (0, 3, 8), (0, -2.5, 14.5), 2.6, 2.3),
                capsula(p, (9.5, 9, -2), (12.2, 18.5, -3), 4.4, .9), capsula(p, (0, 11, 2), (0, 8, 8), 2.4, 1.6),
                *([capsula(p, (0, -13, 0), (0, -13, 9), 7, 4.5), capsula(p, (2.5, 3.6, 9.5), (11.5, 7.6, 4.5), 1.9, 2.1)] if boca else [elipse(p, (0, -9, 7), (4.5, 2.6, 6))]))
        return d <= 0
    n = math.ceil(20 * e)
    frente = {}
    for x in range(0, n + 1):
        for y in range(-n, n + 1):
            for z in range(math.ceil(18 * e), -math.ceil(16 * e), -1):
                if cz + z >= fondo and dentro(x / e, y / e, z / e):
                    if (x, y) not in frente:
                        frente[x, y] = z
                    o.pon(x, cy + y, cz + z, piel or PELAJE)
    for (x, y), z in frente.items():
        u, v = x / e, y / e
        # ojos rasgados
        if 3 <= u <= 10.4:
            medio = .2 + (u - 3) * .42
            grueso = 1.55 * math.sqrt(max(0, 1 - ((u - 6.6) / 4) ** 2))
            if abs(v - medio) <= grueso:
                o.pon(x, cy + y, cz + z, LUZ)
                continue
        # marcas doradas: la uve de la frente, las mejillas y el interior de las orejas
        if 6.5 < v < 13 and abs(u - (v - 6.5) * .75) < .75:
            o.pon(x, cy + y, cz + z, ORO)
        elif 9.5 < u < 15 and abs(v + 1.2 + (u - 9.5) * .55) < .62 or 9 < u < 14.5 and abs(v + 4.8 + (u - 9) * .4) < .6:
            o.pon(x, cy + y, cz + z, ORO)
        elif 12.2 < v < 17.5 and abs(u - 10.6 - (v - 12) * .22) < 1.5 - (v - 12) * .2:
            o.pon(x, cy + y, cz + z, ORO)
        elif u <= 2.6 and -4 <= v <= -1.4 and u <= (v + 5) * .8:
            o.pon(x, cy + y, cz + z, ORO)
    if not boca:
        # boca cerrada: una línea y los colmillos
        for (x, y), z in frente.items():
            u, v = x / e, y / e
            if u < 6 and abs(v + 7.2 + (0 if u < 1 else -u * .12)) < .55:
                o.pon(x, cy + y, cz + z, OBSIDIANA)
        colmillo(o, round(3.4 * e), cy - round(7.4 * e), cz + round(14 * e), round(4.5 * e), 1)
    return frente


def colmillo(o, x, y, z, largo, grueso, arriba=False, s=M + "quartz_block"):
    for i in range(largo):
        r = max(0, round(grueso * (1 - i / largo) - .2))
        for dx in range(-r, r + 1):
            for dz in range(-r, r + 1):
                if abs(dx) + abs(dz) <= r + (r > 1):
                    if x + dx >= 0:
                        o.pon(x + dx, y + (i if arriba else -i), z + dz, ORO if i < largo * .3 else s)


def pantera(o: Obra, cx, y0, cz, e, giro="z", piel=None):
    """Pantera sentada con collar de oro. Mira a +z, o hacia el centro si giro = 'x'."""
    def d(p):
        x, y, z = abs(p[0]), p[1], p[2]
        q = (x, y, z)
        return min(capsula(q, (0, 1.8, -1.8), (0, 5.6, .4), 2.1, 1.75), elipse(q, (1.7, 1.5, -1.3), (1.3, 1.7, 2.3)), capsula(q, (1.05, .4, 2), (1, 4.8, 1.1), .72, .95),
                   capsula(q, (1.05, .35, 2), (1.05, .35, 2.9), .6, .6), capsula(q, (1.9, .35, .2), (1.9, .35, 1.4), .55, .55), elipse(q, (0, 8.3, 1.5), (1.75, 1.6, 1.8)),
                   elipse(q, (0, 7.7, 3), (1, .8, 1.2)), capsula(q, (0, 6, .5), (0, 7.4, 1), 1.4, 1.3), capsula(q, (1.15, 9.2, 1.1), (1.4, 10.6, .9), .62, .2),
                   capsula((p[0], y, z), (0, .5, -3.4), (2.6, .5, -2.6), .5, .4))
    n, h = math.ceil(4.4 * e), math.ceil(11 * e)
    for i in range(-n, n + 1):
        for k in range(-n, n + 1):
            for j in range(h + 1):
                p = (i / e, (j + .3) / e, k / e)
                if d(p) > .12 / e:
                    continue
                s = piel or PELAJE
                if 5.7 < p[1] < 6.5 and math.hypot(p[0], p[2] - .5) < 2.6:
                    s = ORO
                if abs(p[1] - 8.6) < .55 / min(e, 1.4) and .35 < abs(p[0]) < 1.3 and d((p[0], p[1], p[2] + 1 / e)) > .12 / e and p[2] > 1.5:
                    s = LUZ
                if giro == "z":
                    o.pon(cx + i, y0 + j, cz + k, s)
                else:
                    o.pon(cx - k, y0 + j, cz + i, s)


def cristales(o: Obra, x, y, z, hacia, largo, r, luz=True):
    """Un cristal afilado que sale del suelo inclinado."""
    m = math.sqrt(sum(v * v for v in hacia))
    a = (x, y, z)
    b = tuple(a[i] + hacia[i] / m * largo for i in range(3))
    n = math.ceil(largo + r)
    for i in range(-n, n + 1):
        for j in range(-2, n + 1):
            for k in range(-n, n + 1):
                p = (x + i, y + j, z + k)
                t = max(0, min(1, sum((p[q] - a[q]) * (b[q] - a[q]) for q in range(3)) / largo ** 2))
                radio = r * (1 if t < .55 else (1 - t) / .45)
                dist = math.dist(p, [a[q] + (b[q] - a[q]) * t for q in range(3)])
                if dist <= radio + .15 and p[0] >= 0:
                    o.pon(*p, LUZ if luz and dist < .55 and t < .7 and (i + j + k) % 2 == 0 and r > 1.2 else CRISTAL)


# ------------------------------------------------------------------ el palacio

def boveda(x) -> int:
    """Altura libre del salón en cada x."""
    x = abs(x)
    return round(21 + 13 * (1 - (x / 17.5) ** 1.9)) if x < 17 else 17


def base(o: Obra):
    for y in range(BASE, 1):
        s = (-y) // 2
        for z in range(-58 - s, FRENTE + 1 + s):
            borde = z <= -57 - s or z >= FRENTE + s
            for x in range(0, 37 + s + 1):
                fuera = x >= 36 + s or borde
                o.pon(x, y, z, (MURO if y > BASE + 1 else PIEDRA) if fuera else PIEDRA if y < 0 else LISO)
        if y in (-1, -5):
            for z in range(-58 - s, FRENTE + 1 + s):
                o.pon(37 + s, y, z, ORO if y == -1 else M + "gilded_blackstone")
            for x in range(0, 38 + s):
                o.pon(x, y, -58 - s, ORO if y == -1 else M + "gilded_blackstone")
                o.pon(x, y, FRENTE + s, ORO if y == -1 else M + "gilded_blackstone")
    # pretil de la terraza, con remates
    for z in range(-58, FRENTE + 1):
        o.pon(37, 1, z, M + "polished_blackstone_brick_wall")
        if z % 6 == 0:
            o.pon(37, 1, z, LADRILLO)
            o.pon(37, 2, z, ORO)
            o.pon(37, 3, z, M + "lantern")
    for x in range(0, 37):
        o.pon(x, 1, -58, M + "polished_blackstone_brick_wall")
        if x > 10:
            o.pon(x, 1, FRENTE, M + "polished_blackstone_brick_wall")


def salon(o: Obra):
    z1, z2 = SALON
    for x in range(0, 31):
        dentro = boveda(x)
        fuera = dentro + 2 if x < 17 else 20 + round((30 - x) * .3) if x > 18 else 25
        for z in range(z1 - 3, z2 + 4):
            for y in range(1, fuera + 1):
                hueco = x <= ANCHO and z1 <= z <= z2 and y <= dentro
                o.pon(x, y, z, AIRE if hueco else TECHO if y >= fuera - 1 else MURO)
    # muro calado sobre las columnas, con arcos
    for z in range(z1, z2 + 1):
        d = min(abs(z - c) for c in COLUMNAS)
        alto = {5: 14, 4: 13, 3: 12, 2: 10}.get(d, 0) if z <= 25 else 14
        for x in (17, 18, 19):
            for y in range(alto + 1, 26):
                o.pon(x, y, z, MURO)
        o.pon(16, 19, z, ORO)
        o.pon(16, 18, z, M + "polished_blackstone_brick_stairs[facing=east,half=top]")
        if d >= 4 and z <= 25:       # ventanucos altos entre arcos
            for y in (20, 21, 22):
                o.pon(17, y, z, NEON)
                o.pon(18, y, z, LUZ if y == 21 else NEON)
    for c in COLUMNAS:
        columna(o, c)
        nervio(o, c)
    # lucernario en la cumbrera
    for z in range(z1, z2 + 1):
        if min(abs(z - c) for c in COLUMNAS) > 1:
            for x in (0, 1):
                for y in range(boveda(x) + 1, boveda(x) + 3):
                    o.pon(x, y, z, NEON)
    ventanas(o)
    suelo(o)
    estrado(o)
    lampara(o, 17)


def columna(o: Obra, c):
    X = NAVE
    for y in range(1, 26):
        r = 2 if y <= 2 or 15 <= y <= 17 else 1
        for dx in range(-r, r + 1):
            for dz in range(-r, r + 1):
                if r == 2 and abs(dx) == 2 and abs(dz) == 2:
                    continue
                o.pon(X + dx, y, c + dz, ORO if y in (3, 14) else LISO if r == 2 else M + "polished_basalt[axis=y]" if abs(dx) + abs(dz) == 2 else NEGRO)
    for y in range(5, 13):           # franja de luz, hacia la nave y hacia los lados
        o.pon(X, y, c, LUZ)
        for dx in (-1, 1):
            o.pon(X + dx, y, c, LUZ)
    for dz in (-2, 2):
        o.pon(X, 3, c + dz, M + "polished_blackstone_brick_stairs[facing=%s,half=bottom]" % ("south" if dz < 0 else "north"))
    o.pon(X - 2, 3, c, M + "polished_blackstone_brick_stairs[facing=east,half=bottom]")
    o.pon(X + 2, 3, c, M + "polished_blackstone_brick_stairs[facing=west,half=bottom]")


def nervio(o: Obra, c):
    """Arco de la bóveda sobre cada par de columnas, con una línea de luz."""
    for x in range(0, 17):
        a, b = boveda(x), boveda(x + 1) if x < 16 else boveda(x) - 3
        for y in range(min(a, b), a + 1):
            for dz in (-1, 0, 1):
                o.pon(x, y, c + dz, LADRILLO if dz else LUZ)
        if x % 5 == 0:
            o.pon(x, a, c - 1, ORO)
            o.pon(x, a, c + 1, ORO)
    for x in range(20, ANCHO + 1):   # en las naves laterales, una viga
        for dz in (-1, 0, 1):
            o.pon(x, 17, c + dz, LADRILLO)
        o.pon(x, 17, c, ORO if x % 3 == 0 else LISO)


def ventanas(o: Obra):
    for c in VENTANAS:
        for dz in range(-2, 3):
            alto = 14 - abs(dz) * (1 if abs(dz) < 2 else 1.5)
            for y in range(5, int(alto) + 2):
                marco = abs(dz) == 2 or y > alto or y == 5
                for x in (28, 29, 30):
                    o.pon(x, y, c + dz, ORO if marco and x != 29 else LISO if marco else (NEON if (y + dz) % 4 else CLARO) if x == 29 else AIRE)
        pantera(o, 25, 2, c, .62, "x", BASALTO)
        o.caja(23, 1, c - 2, 27, 1, c + 2, LISO)
        for dz in range(-2, 3):
            o.pon(23, 1, c + dz, M + "polished_blackstone_stairs[facing=east,half=bottom]")
        for y in (16, 15, 14):
            o.pon(22, y, c, M + "chain[axis=y]")
        o.pon(22, 13, c, M + "lantern[hanging=true]")
    for c in COLUMNAS:               # tapices en el muro
        for dz in (-1, 0, 1):
            for y in range(5, 14):
                rombo = abs(dz) + abs(y - 9.5) < 1.6
                o.pon(27, y, c + dz, ORO if y == 13 or rombo else M + ("purple_wool" if dz == 0 or y in (9, 10) else "black_wool"))
        o.pon(27, 4, c, M + "purple_wool")


# Emblema del suelo: mitad derecha de la cara, columna 0 = eje.  # negro, g oro, o luz, w cuarzo
EMBLEMA_DIBUJO = ("......##..", ".....###..", ".....#g##.", "###.##gg##", "########g#", "g#########", "#g########", "##g####ooo", "###g#oooo#", "####oooo##",
                  "####oo###g", "#######gg#", "gg###gg###", "gg######g.", "g#####gg#.", "#.######..", "#.w.####..", "##w####...", "#####.....")


def suelo(o: Obra):
    z1, z2 = SALON
    for z in range(z1, z2 + 1):
        for x in range(0, ANCHO + 1):
            cuadro = ((x + 2) // 4 + (z + 40) // 4) % 2
            s = TEJA if cuadro else PIZARRA
            if x == 15 or x == 21 or z == z2 - 1 and x < 15:
                s = LISO
            if x == 14 and z > -26:
                s = ORO if z % 4 == 0 else M + "gilded_blackstone"
            o.pon(x, 0, z, s)
    # líneas de luz como las del traje: del trono a cada columna, con quiebros
    linea = set()
    for c in COLUMNAS[:-1]:
        linea |= {(x, c) for x in range(13, 16)} | {(12, c - 1), (11, c - 2)}
    linea |= {(11, z) for z in range(-26, 24) if z % 10 not in (0, 9)} | {(10, 24), (9, 25)} | {(8, 26)}
    for x, z in linea:
        if math.hypot(x, z - EMBLEMA) > 14:
            o.neon(x, 0, z, 0, -1, 0)
    for z in range(16, 26):          # del portal al emblema
        o.neon(4, 0, z, 0, -1, 0)
    for z in range(-26, -17):
        o.neon(4, 0, z, 0, -1, 0)
    # emblema
    for x in range(0, 15):
        for z in range(EMBLEMA - 15, EMBLEMA + 16):
            r = math.hypot(x, z - EMBLEMA)
            if r <= 14.4:
                o.pon(x, 0, z, ORO if 13.4 < r else LISO if r > 11.7 else AMATISTA)
                if 11.7 < r <= 12.7:
                    o.neon(x, 0, z, 0, -1, 0)
    for i, fila in enumerate(EMBLEMA_DIBUJO):
        z = EMBLEMA - 9 + i
        for x, k in enumerate(fila):
            if k == "." or math.hypot(x, z - EMBLEMA) > 11.6:
                continue
            if k == "o":
                o.neon(x, 0, z, 0, -1, 0)
            else:
                o.pon(x, 0, z, {"#": NEGRO, "g": ORO, "w": M + "quartz_block"}[k])
    # alfombra
    for z in range(z1 + 12, z2 + 4):
        if abs(z - EMBLEMA) > 14:
            for x in range(0, 4):
                o.pon(x, 1, z, M + ("purple_carpet" if x < 2 else "black_carpet" if x == 3 else "magenta_carpet"))


def estrado(o: Obra):
    z1 = SALON[0]
    for h, (ancho, z2) in enumerate(((15, -26), (12, -28), (9, -30)), 1):
        for z in range(z1, z2 + 1):
            for x in range(0, ancho + 1):
                o.pon(x, h, z, LISO if h < 3 else (TEJA if (x + z) % 2 else PIZARRA))
        for x in range(0, ancho + 1):
            o.pon(x, h, z2, M + "polished_blackstone_brick_stairs[facing=north,half=bottom]")
        for z in range(z1, z2 + 1):
            o.pon(ancho, h, z, M + "polished_blackstone_brick_stairs[facing=west,half=bottom]")
        o.pon(ancho, h, z2, ORO)
        for z in range(z1, z2):
            if h < 3:
                o.neon(ancho - 1, h, z, 0, -1, 0)
    for z in range(-37, -30):        # las líneas suben hasta el trono
        o.neon(4, 3, z, 0, -1, 0)
    for x in range(0, 4):
        o.neon(x, 3, -31, 0, -1, 0)
    for h, z in ((1, -27), (2, -29)):
        for x in (0, 1, 2, 3):
            o.pon(x, h, z, ORO if x == 3 else AMATISTA)
    for x in range(0, 17):           # muro solar detrás de la cabeza
        for y in range(4, boveda(x) + 1):
            r, g = math.hypot(x, y - 18), math.degrees(math.atan2(y - 18, x))
            if r < 16.5 or y < 18 and x < 15:
                rayo = int((g + 90) // 9) % 2
                o.pon(x, y, z1 - 1, (ORO if r > 15.3 and y > 6 else M + "gilded_blackstone") if rayo else MORADO)
    cabeza(o, 18, z1 - 2, .78, fondo=z1 - 1, piel=mezcla((M + "smooth_basalt", 50), (PIZARRA, 30), (LISO, 20)))
    # cristales de vibranium a los lados del trono
    for x, z, h, largo, r in ((19, -37, (.1, 1, .1), 15, 2.1), (17, -37, (-.3, 1, .1), 9, 1.4),
                              (20, -34, (.1, .8, .8), 6, 1.2)):
        cristales(o, x, 1, z, h, largo, r)
    pantera(o, 13, 2, -32, 1.2, piel=BASALTO)      # dos panteras escoltan el trono


def lampara(o: Obra, c):
    y = 21
    for x in range(0, 6):
        for z in range(-5, 6):
            r = math.hypot(x, z)
            if 3.6 < r < 4.6:
                o.pon(x, y, c + z, ORO)
                if (x + z) % 2 == 0:
                    o.pon(x, y - 1, c + z, M + "end_rod[facing=down]")
            elif r < 1.5:
                for j in range(-2, 3):
                    if r + abs(j) * .6 < 1.7:
                        o.pon(x, y + j, c + z, LUZ if r + abs(j) == 0 else CRISTAL)
    for x, z in ((4, 0), (0, 4), (0, -4)):
        for j in range(y + 1, boveda(x) + 1):
            o.pon(x, j, c + z, M + "chain[axis=y]")
    for j in range(y + 3, boveda(0) + 1):
        o.pon(0, j, c, M + "chain[axis=y]")


# máscaras de los reyes: mitad derecha, columna 0 = eje.  # negro, g oro, o luz, w cuarzo, v vetas
MASCARAS = (
    ("g..", "gg.", "###", "#oo", "###", "g##", "gw.", "#..", "#.."),
    ("..g", "#.g", "###", "goo", "g##", "###", "ow.", "ggg", ".g."),
    ("ggg", "#g#", "###", "#o#", "#oo", "###", "gg#", "ww.", "g.."),
    ("o..", "og.", "#gg", "###", "#oo", "g##", "###", "gw.", "gw."),
)


def galeria(o: Obra):
    """Galería de los Reyes y las dos salas de los lados."""
    o.caja(0, 1, 30, 27, 14, 58, MURO)
    o.caja(0, 15, 30, 27, 15, 58, TECHO)
    for z in range(30, 59):          # remate de la azotea
        o.pon(27, 16, z, LADRILLO if z % 3 else ORO)
        for x in (12, 27):
            o.pon(x, 14, z, ORO)
    for z in range(27, 62):
        for x in range(0, 7):
            alto = 12 - (0 if x < 3 else 1 if x < 5 else 2 if x < 6 else 4)
            if z < 30:
                alto = 0 if x > 4 else 9 - (x > 2) - (x > 3)
            for y in range(1, alto + 1):
                o.pon(x, y, z, AIRE)
            o.pon(x, 0, z, LISO if x < 5 else TEJA)
        o.neon(5 if z >= 30 else 4, 0, z, 0, -1, 0)
        for x in range(0, 4):
            o.pon(x, 1, z, M + ("purple_carpet" if x < 2 else "black_carpet" if x == 3 else "magenta_carpet"))
    for z in (27, 29):               # marco dorado del portal al salón
        for y in range(1, 11):
            o.pon(5, y, z, ORO)
        for x in range(0, 6):
            o.pon(x, 11 if x < 3 else 10, z, ORO)
    for z in (30, 36, 40, 46, 50, 56):  # arcos
        for y in range(1, 13):
            o.pon(6, y, z, LADRILLO)
        for x, y in ((5, 10), (4, 11), (3, 11), (2, 12), (1, 12), (0, 12), (5, 11)):
            o.pon(x, y, z, LADRILLO)
        o.pon(6, 8, z, ORO)
        o.pon(0, 12, z, LUZ)
        o.pon(0, 11, z, M + "chain[axis=y]")
        o.pon(0, 10, z, M + "lantern[hanging=true]")
    for i, c in enumerate((33, 38, 48, 53)):
        for j, fila in enumerate(MASCARAS[i]):
            for q, k in enumerate(fila):
                for lado in (-1, 1):
                    z = c + q * lado
                    if k == ".":
                        o.pon(7, 9 - j, z, M + "chiseled_polished_blackstone" if j in (0, 8) else TEJA)
                    elif k == "o":
                        o.pon(7, 9 - j, z, LUZ)
                    else:
                        o.pon(7, 9 - j, z, {"#": NEGRO, "g": ORO, "w": M + "quartz_block"}[k])
    # salas laterales
    o.caja(11, 1, 34, 24, 9, 52, AIRE)
    o.caja(7, 1, 42, 10, 4, 44, AIRE)
    o.caja(11, 0, 34, 24, 0, 52, PIZARRA)
    for z in (41, 45):
        for y in range(1, 6):
            o.pon(6, y, z, ORO)
    for z in range(41, 46):
        o.pon(6, 5, z, ORO)
        o.pon(7, 5, z, LISO)
    for z in (34, 40, 46, 52):
        for x in (11, 24):
            o.caja(x, 1, z, x, 9, z, LADRILLO)
            o.pon(x, 7, z, ORO)
    for z in (37, 43, 49):
        for x in (14, 18, 22):
            o.pon(x, 9, z, M + "chain[axis=y]")
            o.pon(x, 8, z, M + "lantern[hanging=true]")
        for y in range(3, 8):        # ventanas
            o.pon(25, y, z, NEON)
            o.pon(26, y, z, NEON)
            o.pon(27, y, z, NEON)
    armeria(o)
    jardin(o)


def armeria(o: Obra):
    """Lado oeste (x negativa): se escribe sin espejo."""
    for z in range(35, 52):
        if z % 6 in (0, 1, 5):
            o.uno(-24, 1, z, M + "barrel[facing=up]")
            o.uno(-24, 2, z, M + "polished_blackstone_slab[type=bottom]")
    for x, z, s in ((-14, 34, "smithing_table"), (-15, 34, "anvil[facing=east]"), (-17, 34, "grindstone[face=floor,facing=south]"), (-18, 34, "blast_furnace[facing=south]"),
                    (-14, 52, "target"), (-18, 52, "target"), (-22, 52, "target")):
        o.uno(x, 1 if z == 34 else 2, z, M + s)
        if z == 52:
            o.uno(x, 1, z, M + "hay_block")
    for x in range(-19, -14):        # ruedo de entrenamiento
        for z in range(40, 47):
            o.uno(x, 0, z, ORO if x in (-19, -15) or z in (40, 46) else M + "gilded_blackstone")
    for z in (36, 50):
        o.uno(-23, 1, z, M + "chest[facing=east]")


def jardin(o: Obra):
    """Lado este: el jardín de la hierba con forma de corazón."""
    for x in range(12, 24):
        for z in range(35, 52):
            r = math.hypot(x - 17.5, z - 43)
            if x == 12 or z in (42, 43, 44) and x < 15:
                continue
            o.uno(x, 0, z, M + "moss_block" if r > 3.2 else M + "polished_blackstone")
            if r > 3.2:
                a = azar(x, 7, z)
                s = "allium" if a < .28 else "azalea" if a < .34 else "flowering_azalea" if a < .37 else "moss_carpet" if a < .52 else "fern" if a < .6 else None
                if s:
                    o.uno(x, 1, z, M + s)
            elif r > 2.2:
                o.uno(x, 0, z, ORO)
    for x in (17, 18):
        for z in (42, 43, 44):
            o.uno(x, 0, z, LUZ)
            o.uno(x, 1, z, AMATISTA)
            o.uno(x, 2, z, M + "amethyst_cluster[facing=up]" if z != 43 else AMATISTA)
    o.uno(17, 3, 43, M + "potted_allium")
    o.uno(18, 3, 43, M + "potted_allium")
    for z in (36, 50):
        o.uno(23, 1, z, M + "chest[facing=west]")


def tesoro(o: Obra):
    """Cámara detrás del trono; se llega por los dos extremos de las naves laterales."""
    for x in range(0, 31):
        for z in range(-56, -41):
            for y in range(1, 13):
                if (x <= 28 or z > -54) and not (x > 12 and y > 8):
                    o.pon(x, y, z, MURO if y < (11 if x <= 12 else 7) else TECHO)
    o.caja(23, 1, -42, 25, 4, -39, AIRE)
    o.caja(9, 1, -45, 25, 4, -43, AIRE)
    o.caja(0, 1, -53, 9, 8, -44, AIRE)
    o.caja(0, 0, -53, 25, 0, -39, LISO)
    for x in (22, 26):
        for y in range(1, 7):
            o.pon(x, y, -38, ORO)
    for x in range(22, 27):
        o.pon(x, 6, -38, ORO)
    for x in range(10, 25, 3):
        o.neon(x, 0, -44, 0, -1, 0)
    o.neon(24, 0, -40, 0, -1, 0)
    for z in range(-53, -43):
        o.neon(7, 0, z, 0, -1, 0)
    for x in (4, 9):
        for z in (-53, -48):
            o.caja(x, 1, z, x, 8, z, LADRILLO)
            o.pon(x, 5, z, ORO)
    cristales(o, 0, 1, -51, (0, 1, 0), 7, 1.7)
    for x, z in ((2, -52), (6, -52), (8, -50), (6, -50), (5, -51), (7, -51)):
        o.pon(x, 1, z, ORO)
    for x, z in ((6, -52), (7, -52), (7, -51)):
        o.pon(x, 2, z, M + "raw_gold_block" if x == 7 else ORO)
    o.pon(5, 1, -49, M + "chest[facing=west]")
    o.uno(0, 1, -48, M + "chest[facing=south]")


def torre(o: Obra, cx, cz, alto, r0):
    for y in range(1, alto):
        r = r0 - y // 9
        for dx in range(-r, r + 1):
            for dz in range(-r, r + 1):
                esquina = abs(dx) == r and abs(dz) == r
                o.pon(cx + dx, y, cz + dz, ORO if y % 9 == 0 else M + "polished_basalt[axis=y]" if esquina else MURO)
        if y % 9 == 8:               # cornisa bajo cada banda de oro
            for d in range(-r, r + 1):
                for x, z, f in ((r + 1, d, "west"), (-r - 1, d, "east"), (d, r + 1, "north"), (d, -r - 1, "south")):
                    o.pon(cx + x, y, cz + z, ESC % (f, "top"))
        elif y % 9 and y < alto - 3:
            for x, z in ((0, r), (r, 0), (-r, 0), (0, -r)):
                o.pon(cx + x, y, cz + z, LUZ)
            for x, z in ((1, r), (r, 1), (-r, 1), (1, -r), (-1, r), (r, -1), (-r, -1), (-1, -r)):
                o.pon(cx + x, y, cz + z, NEGRO)
    cristales(o, cx, alto, cz, (0, 1, 0), 9, 1.9)
    for dx, dz in ((-2, -2), (2, -2), (-2, 2), (2, 2)):
        colmillo(o, cx + dx, alto, cz + dz, 5, 1, True, ORO)


def fachada(o: Obra):
    torre(o, 25, 60, 30, 5)
    # cabeza de pantera, con la boca abierta como puerta
    cabeza(o, 17, 60, 1.05, boca=True, fondo=46)
    for z in range(58, 80):
        for x in range(0, 6):
            alto = 9 - (x > 2) - (x > 3) - (x > 4)
            for y in range(1, alto + 1):
                if (x, y, z) in o:
                    o.pon(x, y, z, AIRE)
    for z in range(58, FRENTE + 1):
        for x in range(0, 11):
            o.pon(x, 0, z, LISO if x < 4 else TEJA)
        o.neon(5, 0, z, 0, -1, 0)
        for x in range(0, 4):
            o.pon(x, 1, z, M + ("purple_carpet" if x < 2 else "black_carpet" if x == 3 else "magenta_carpet"))
    for x in range(0, 6):            # encías de oro y dientes
        for z in range(79, 60, -1):
            y = 10 - (x > 2) - (x > 3) - (x > 4)
            if (x, y, z) in o and o[x, y, z] != AIRE:
                o.pon(x, y, z, ORO)
                if x == 4:
                    colmillo(o, 4, y - 1, z, 5, 1.2)
                elif x in (0, 2):
                    o.pon(x, y - 1, z, M + "quartz_block")
                break
    for z in (60, 65, 70):
        o.pon(5, 6, z, LUZ)


def garras(o: Obra):
    """Contrafuertes en forma de garra a los lados del salón."""
    for c in COLUMNAS:
        a, m, f = (35, 0), (41, 21), (24, 37)
        for i in range(0, 121):
            t = i / 120
            x = (1 - t) ** 2 * a[0] + 2 * t * (1 - t) * m[0] + t * t * f[0]
            y = (1 - t) ** 2 * a[1] + 2 * t * (1 - t) * m[1] + t * t * f[1]
            r = 2.3 * (1 - t) ** .7 + .3
            n = math.ceil(r)
            for dx in range(-n, n + 1):
                for dy in range(-n, n + 1):
                    for dz in range(-n, n + 1):
                        if math.hypot(dx, dy) <= r and abs(dz) <= r * .62 and round(y) + dy >= 1:
                            o.pon(round(x) + dx, round(y) + dy, c + dz, ORO if t > .8 or .2 < t < .24 else PELAJE)
        for y in range(4, 16):
            o.pon(31, y, c, LADRILLO)
    # espinas doradas en la cumbrera
    for z in range(-40, 29, 4):
        o.pon(0, boveda(0) + 3, z, LADRILLO)
        o.pon(0, boveda(0) + 4, z, ORO if z % 8 == 0 else LADRILLO)
        if z % 8 == 0:
            o.pon(0, boveda(0) + 5, z, M + "end_rod[facing=up]")


def escalera(o: Obra):
    for i in range(0, 8):
        y = -i
        for z in (FRENTE + 1 + 2 * i, FRENTE + 2 + 2 * i):
            for x in range(0, 11):
                for j in range(BASE, y):
                    o.pon(x, j, z, PIEDRA)
                if y > BASE:
                    o.pon(x, y - 1, z, LISO)
                for j in range(y, 1):
                    o.pon(x, j, z, AIRE)
            if y > BASE:
                fin = z % 2 == (FRENTE + 1) % 2
                for x in range(0, 11):
                    if fin:
                        o.pon(x, y, z, M + ("purpur" if x < 3 else "polished_blackstone_brick") + "_stairs[facing=north,half=bottom]")
                    elif x < 3:
                        o.pon(x, y - 1, z, M + "purpur_block")
                if not fin:
                    o.neon(9, y - 1, z, 0, -1, 0)
    # pedestales con las dos panteras
    o.caja(12, BASE, FRENTE + 1, 23, 0, FRENTE + 14, MURO)
    for x in range(12, 24):
        for z in range(FRENTE + 1, FRENTE + 15):
            if x in (12, 23) or z == FRENTE + 14:
                o.pon(x, 0, z, ORO)
                o.pon(x, -4, z, M + "gilded_blackstone")
    pantera(o, 17, 1, FRENTE + 7, 1.55)
    for y in range(-6, 1):
        o.pon(11, y, FRENTE + 14, LADRILLO)
    for x in (11, 24):
        o.pon(x, BASE, FRENTE + 15, LISO)
        o.pon(x, BASE + 1, FRENTE + 15, ORO)
        o.pon(x, BASE + 2, FRENTE + 15, M + "campfire")


# ------------------------------------------------------------------ adornos

def greca(u, v) -> str:
    """Friso de triángulos, cuatro bloques de alto (v de 0 a 3) y ocho de largo."""
    t = min(abs(u % 8 - 4), 3)
    return ORO if v == t else MORADO if v < t else NEGRO


def exterior(x) -> int:
    """Altura del tejado del salón en cada x."""
    return boveda(x) + 2 if x < 17 else 20 + round((30 - x) * .3) if x > 18 else 25


def tejado(o: Obra):
    z1, z2 = SALON[0] - 3, SALON[1] + 3
    for z in range(z1, z2 + 1):
        for x in range(1, 32):       # escalones con peldaños, para que la curva sea más suave
            a, b = exterior(x - 1), exterior(x) if x <= 30 else 0
            if a > b and x <= 30:
                o.pon(x, b + 1, z, M + "deepslate_tile_stairs[facing=west,half=bottom]")
        o.pon(31, 20, z, ESC % ("west", "bottom"))
    for c in COLUMNAS:               # nervios: dos hiladas de piedra y una vena de luz
        for x in range(0, 31):
            y = exterior(x)
            for dz in (-1, 1):
                for j in range(y + 1, max(y, exterior(x - 1) if x else y) + 2):
                    o.pon(x, j, c + dz, ORO if x % 6 == 0 else LISO)
            for j in range(y, max(y, exterior(x - 1) if x else y) + 1):
                o.pon(x, j, c, LUZ)
            if x and exterior(x - 1) > y:
                o.pon(x, y + 1, c, LUZ)
    # frentes del tejado: escalonados, con borde de oro
    for z in (z1, z2):
        for x in range(0, 31):
            o.pon(x, exterior(x) + 1, z, ORO)
            o.pon(x, exterior(x), z, LISO)
    for x in range(0, 13):           # rosetón de la fachada trasera y de la delantera
        for y in range(17, 34):
            r = math.hypot(x, y - 24)
            for z, d in ((z1, -1), (z2, 1)):
                if r < 7.6 and y < exterior(x) - 1:
                    g = math.degrees(math.atan2(y - 24, x)) % 45
                    o.pon(x, y, z + d, ORO if r > 6.5 or g < 5 or g > 40 else CLARO if r < 2.5 else LUZ if 4 < r < 5 else NEON)


def cupula(o: Obra):
    C, R = CUPULA, RADIO
    for x in range(0, R + 5):
        for k in range(-R - 4, R + 5):
            r, g = math.hypot(x, k), math.degrees(math.atan2(k, x)) % 45
            nervio_ = g < 4.5 or g > 40.5
            z = C + k
            if r <= R:
                for y in range(boveda(x) - 1, 45):
                    o.pon(x, y, z, AIRE)
            elif r <= R + 1.7:
                for y in range(boveda(x), 45):
                    ventana = 37 <= y <= 42 and not nervio_
                    o.pon(x, y, z, ORO if y in (35, 44) else (CLARO if (y + k) % 3 == 0 else NEON) if ventana else LUZ if y == 33 else LADRILLO)
            elif r <= R + 3 and exterior(x) < 35:
                o.pon(x, 35, z, LISO)
                o.pon(x, 36, z, M + "polished_blackstone_brick_wall")
            for y in range(45, 57):  # media naranja
                h = math.hypot(r, (y - 45) * .92)
                if R + .1 <= h <= R + 1.8 or R - .9 <= h <= R + 1.8 and nervio_ and r > 1:
                    o.pon(x, y, z, ORO if nervio_ and h > R else LUZ if nervio_ else NEON if y > 49 and (y + int(g / 9)) % 2 else TEJA)
    for x, k in ((0, R + 3), (0, -R - 3), (R + 3, 0), (R + 1, R), (R + 1, -R)):
        colmillo(o, x, 36, C + k, 9, 1.6, True, ORO)
    o.caja(0, 54, C - 1, 1, 55, C + 1, ORO)
    cristales(o, 0, 56, C, (0, 1, 0), 13, 2)
    for x, z in ((3, C - 3), (3, C + 3)):
        colmillo(o, x, 54, z, 6, 1, True, ORO)
    # por dentro: un gran cristal de vibranium colgado sobre el emblema
    for y in range(25, 45):
        r = 2.6 * min(1, (y - 24) / 7) * min(1, (46 - y) / 6)
        for x in range(0, 4):
            for k in range(-3, 4):
                d = math.hypot(x, k)
                if d <= r:
                    o.pon(x, y, C + k, LUZ if d < .6 or (d < 1.5 and y % 3 == 0) else CRISTAL)
    for y in range(45, 54):
        o.pon(0, y, C, M + "chain[axis=y]")
    for x in range(0, R + 1):        # anillo de sujeción
        for k in range(-R, R + 1):
            r = math.hypot(x, k)
            if 2.4 < r < 3.7:
                o.pon(x, 36, C + k, ORO)
            elif r <= R and (x == 0 or k == 0) and r >= 3.7:
                o.pon(x, 36, C + k, M + "chain[axis=%s]" % ("z" if x == 0 else "x"))


def aureola(o: Obra):
    """Sol dorado detrás de la cabeza de la fachada."""
    for x in range(0, 34):
        for y in range(16, 50):
            r, g = math.hypot(x, y - 16), math.degrees(math.atan2(y - 16, x))
            n, f = divmod(g + 5, 10)
            largo = 31 if n % 2 == 0 else 26
            punta = abs(f - 5) * r * math.pi / 180
            if r < 15 or r > largo:
                continue
            if r <= 22:
                s = ORO if r > 21 or r < 16 or f < 1.4 or f > 8.6 else LUZ if 18 < r < 19.2 else NEGRO if n % 2 else MORADO
            elif punta < (largo - r) * .26 + .4:
                s = ORO if punta > (largo - r) * .26 - .7 else LUZ
            else:
                continue
            o.pon(x, y, 47, s)
            o.pon(x, y, 46, s)      # igual por detrás, que se ve desde el tejado


def costados(o: Obra):
    z1, z2 = SALON[0] - 3, SALON[1] + 3
    for z in range(z1, z2 + 1):
        for v in range(4):           # friso y cornisa bajo el alero
            o.pon(31, 15 + v, z, greca(z, v))
        o.pon(32, 19, z, ESC % ("west", "top"))
        o.pon(31, 19, z, LISO)
        o.pon(32, 20, z, ORO if z % 4 == 0 else M + "polished_blackstone_brick_wall")
        for y in (1, 2):
            o.pon(31, y, z, LISO if y == 1 else ESC % ("west", "bottom"))
    for c in VENTANAS:               # ventanas con frontón y jardineras de cristales
        for dz in range(-3, 4):
            o.pon(31, 4, c + dz, ESC % ("west", "top") if abs(dz) < 3 else ORO)
            if abs(dz) == 3:
                for y in range(5, 13):
                    o.pon(31, y, c + dz, M + "polished_basalt[axis=y]")
            o.pon(31, 13 + (3 - abs(dz)) // 2, c + dz, ORO)
        for z in range(c - 2, c + 3):
            for x in (33, 34, 35):
                o.pon(x, 1, z, LISO if x != 34 or abs(z - c) == 2 else M + "moss_block")
        for z, h, l in ((c, (0, 1, 0), 6), (c - 1, (.1, 1, -.5), 4), (c + 1, (-.1, 1, .5), 4)):
            cristales(o, 34, 2, z, h, l, 1 if l > 4 else .8, luz=False)
        o.pon(34, 1, c, LUZ)
    for c in COLUMNAS:               # vena de luz en cada garra
        a, m, f = (35, 0), (41, 21), (24, 37)
        for i in range(18, 92):
            t = i / 120
            x = (1 - t) ** 2 * a[0] + 2 * t * (1 - t) * m[0] + t * t * f[0]
            y = (1 - t) ** 2 * a[1] + 2 * t * (1 - t) * m[1] + t * t * f[1]
            r = 2.3 * (1 - t) ** .7 + .3
            nx, ny = (.98, .2) if t < .5 else (.75, .66)
            q = (round(x + nx * (r - .4)), round(y + ny * (r - .4)), c)
            if q in o and o[q] != AIRE:
                o.pon(*q, LUZ)
    for z in range(30, 59):          # el cuerpo delantero
        for v in range(4):
            o.pon(28, 10 + v, z, greca(z, v))
        o.pon(29, 14, z, ESC % ("west", "top"))
        o.pon(28, 14, z, LISO)
        o.pon(28, 15, z, ORO if z % 4 == 0 else M + "polished_blackstone_brick_wall")
        if z % 6 == 4:
            for y in range(1, 10):
                o.pon(28, y, z, M + "polished_basalt[axis=y]")
            o.pon(28, 1, z, ORO)
            o.pon(28, 9, z, ORO)
    for z in (37, 43, 49):
        for dz in (-1, 0, 1):
            o.pon(28, 8, z + dz, ORO)
            o.pon(28, 2, z + dz, ESC % ("west", "top"))
    for x in (30, 34):               # azotea delantera: cristales entre almenas
        for z in (34, 46, 54):
            cristales(o, x, 1, z, (.1, 1, 0), 5, 1, luz=False)
    for z in (33, 39, 45, 51):
        cristales(o, 21, 16, z, (.15, 1, 0), 5, 1.1)
        o.caja(19, 16, z - 2, 23, 16, z + 2, LISO)
    # talud de la base: rendijas de luz enmarcadas
    for y in range(-6, -1):
        s = (-y) // 2
        for z in range(-54, 75, 8):
            o.pon(37 + s, y, z, LUZ if y > -6 else ORO)
            for dz in (-1, 1):
                o.pon(37 + s, y, z + dz, NEGRO)
        for x in range(4, 36, 8):
            o.pon(x, y, -58 - s, LUZ if y > -6 else ORO)
            if x > 24:
                o.pon(x, y, FRENTE + s, LUZ if y > -6 else ORO)
    torre(o, 31, -50, 25, 4)
    # tejado de la cámara del tesoro, en pirámide escalonada
    for i in range(0, 6):
        for x in range(0, 13 - i * 2):
            for z in range(-56 + i, -41):
                o.pon(x, 12 + i, z, ORO if (x == 12 - i * 2 or z == -56 + i) and i % 2 == 0 else TECHO)
    cristales(o, 0, 18, -48, (0, 1, 0), 8, 1.6)
    for x, y, z, h, l, r in ((43, BASE, -46, (.35, 1, -.3), 17, 2.4), (46, BASE, -42, (.8, 1, 0), 10, 1.8), (42, BASE, 34, (.4, 1, .1), 13, 2), (45, BASE, 38, (.9, 1, .3), 8, 1.5),
                             (18, BASE, -64, (.2, 1, -.4), 15, 2.2), (23, BASE, -65, (.7, 1, -.5), 9, 1.6), (13, BASE, -65, (-.5, 1, -.5), 8, 1.5)):
        cristales(o, x, y, z, h, l, r)
    for x in (9, 14):                # braseros de la terraza
        o.caja(x - 1, 1, 73, x + 1, 1, 75, LISO)
        o.pon(x, 2, 74, ORO)
        o.pon(x, 3, 74, M + "campfire")


def plaza(o: Obra):
    z0 = FRENTE + 16
    for z in range(z0, PLAZA + 1):
        for x in range(0, 25):
            r = math.hypot(x, z - 104)
            if x > 11 and r > 12.5 and not 14 <= x <= 22:
                if x < 14:           # parterre entre la plaza y los obeliscos
                    o.pon(x, BASE, z, M + "moss_block")
                    a = azar(x, 5, z)
                    o.pon(x, BASE + 1, z, M + "allium" if a < .3 else M + "amethyst_cluster[facing=up]" if a < .4 else M + "fern" if a < .6 else AIRE)
                continue
            borde = x in (11, 14, 22) or 11.4 < r < 12.5
            o.pon(x, BASE, z, ORO if 11.4 < r < 12.5 else LUZ if x == 9 and r > 12.5 or 8 < r < 9 else LISO if borde or r < 3 else TEJA if (x // 2 + z // 2) % 2 else PIZARRA)
            for y in range(BASE + 1, BASE + 5):
                o.pon(x, y, z, AIRE)
            if r > 12.5 and x < 3 or 3 <= r <= 4 and False:
                o.pon(x, BASE, z, M + "purpur_block")
    for x in range(0, 11):           # umbral entre la plaza y el primer peldaño
        o.pon(x, BASE, z0 - 1, ORO if x == 10 else M + "purpur_block" if x < 3 else LISO)
    for z in (95, 104, 113):         # obeliscos
        for y in range(BASE, BASE + 14):
            r = 2 if y < BASE + 2 else 1
            for dx in range(-r, r + 1):
                for dz in range(-r, r + 1):
                    o.pon(18 + dx, y, z + dz, ORO if y in (BASE + 2, BASE + 13) else LUZ if r == 1 and (dx == 0) != (dz == 0) and y < BASE + 12 else M + "polished_basalt[axis=y]" if r == 1 else LADRILLO)
        cristales(o, 18, BASE + 14, z, (0, 1, 0), 4, 1.1)
    for x, z in ((14, 92), (22, 92), (14, 116), (22, 116)):
        o.pon(x, BASE + 1, z, ORO)
        o.pon(x, BASE + 2, z, M + "lantern")


def interior(o: Obra):
    z1, z2 = SALON
    en_cupula = lambda x, z: math.hypot(x, z - CUPULA) <= RADIO + 1.7
    for z in range(z1, z2 + 1):
        # artesonado de la bóveda
        for x in range(0, 17):
            if en_cupula(x, z) or min(abs(z - c) for c in COLUMNAS) <= 1:
                continue
            for y in range(boveda(x) + 1, (boveda(x - 1) if x else boveda(x)) + 2):
                if o.get((x, y, z)) not in (NEON, AIRE, None):
                    m = z % 10
                    o.pon(x, y, z, M + "polished_basalt[axis=z]" if x % 4 == 0 or m == 5 else ORO if x % 4 == 2 and m in (3, 7) else TEJA)
        # friso y balcón corrido
        for v in range(4):
            o.pon(17, 15 + v, z, greca(z, v))
        if z > -36:
            o.pon(16, 18, z, ESC % ("east", "top"))
            o.pon(16, 19, z, LISO)
            o.pon(15, 19, z, M + "polished_blackstone_slab[type=top]")
            o.pon(15, 20, z, ORO if z % 5 == 0 else M + "polished_blackstone_brick_wall")
        # naves laterales: alfombra, zócalo y techo
        if z > -34 and z < 25:
            o.pon(22, 1, z, M + ("purple_carpet" if z % 6 else "yellow_carpet"))
            o.pon(21, 1, z, M + "black_carpet")
        for x in range(20, 28):
            if min(abs(z - c) for c in COLUMNAS) > 1:
                o.pon(x, 18, z, M + "polished_basalt[axis=x]" if z % 5 == 0 and x % 7 else PIZARRA if (x + z) % 2 else TEJA)
    for c in COLUMNAS:               # capiteles y basas con molduras
        for d in (-1, 0, 1):
            for y, m in ((14, "top"), (3, "bottom")):
                o.pon(16, y, c + d, ESC % ("east", m))
                o.pon(20, y, c + d, ESC % ("west", m))
                o.pon(18 + d, y, c - 2, ESC % ("south", m))
                o.pon(18 + d, y, c + 2, ESC % ("north", m))
        for y in range(18, 25):      # la línea de luz sigue por el muro hasta el nervio
            o.pon(17, y, c, LUZ)
            for d in (-1, 1):
                o.pon(17, y, c + d, M + "polished_basalt[axis=y]")
    for c in VENTANAS:
        for dz in (-2, 2):           # la estatua queda iluminada por detrás
            o.pon(27, 2, c + dz, LUZ)
            o.pon(27, 3, c + dz, ORO)
        for dz in (-1, 0, 1):
            for y in (2, 3, 4):
                o.pon(28, y, c + dz, AMATISTA if (y + dz) % 2 else LUZ)
        for dz in range(-3, 4):      # arco de cada capilla
            o.pon(27, 15 + (abs(dz) < 2), c + dz, ORO)
    # muro de la entrada: gran tapiz a cada lado del portal
    for x in range(8, 14):
        for y in range(3, 17):
            d = abs(x - 10.5) + abs(y - 10) * .8
            o.pon(x, y, z2 + 1, ORO if y in (3, 16) or x in (8, 13) else LUZ if d < 1.4 else M + "magenta_wool" if d < 3 else ORO if d < 4 else M + "purple_wool")
    for x in range(0, 12):           # rosetón visto por dentro
        for y in range(17, 34):
            r = math.hypot(x, y - 24)
            if r < 7.6 and y <= boveda(x):
                g = math.degrees(math.atan2(y - 24, x)) % 45
                o.pon(x, y, z2 + 1, ORO if r > 6.5 or g < 5 or g > 40 else CLARO if r < 2.5 else LUZ if 4 < r < 5 else NEON)
    galeria_adornos(o)
    armeria_adornos(o)
    jardin_adornos(o)
    tesoro_adornos(o)
    aclara(o)
    penumbra(o)
    sella(o)


def sella(o: Obra):
    """Cierra la cámara del tesoro: una puerta en cada pasillo y, detrás de lo que se ve, una capa irrompible todo alrededor."""
    puerta = -41
    huecos = ((0, 9, 1, 8, -53, -44), (9, 25, 1, 4, -45, -43), (23, 25, 1, 4, -43, puerta))   # x, y, z de la cámara y del pasillo
    dentro = {(x, y, z) for x1, x2, y1, y2, z1, z2 in huecos for x in range(x1, x2 + 1) for y in range(y1, y2 + 1) for z in range(z1, z2 + 1)}
    dentro |= {(-x, y, z) for x, y, z in dentro}
    radio = lambda q, r: {(q[0] + i, q[1] + j, q[2] + k) for i in range(-r, r + 1) for j in range(-r, r + 1) for k in range(-r, r + 1)}
    cerca = set().union(*(radio(q, 1) for q in dentro))
    capa = set().union(*(radio(q, 2) for q in dentro)) - cerca
    marco = {q for q in cerca - dentro if q[2] == puerta}
    for q in {q for q in capa if q[2] <= puerta} | marco:
        o.uno(*q, SELLADA)
    for q in dentro:
        if q[2] == puerta:
            o.uno(*q, SELLO)


def aclara(o: Obra):
    """La piedra que se ve desde dentro, un tono más clara: con todo negro no se distinguen muros, columnas y estatuas."""
    vecinos = ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))
    cambio = {LADRILLO: MURO_CLARO, M + "cracked_polished_blackstone_bricks": MURO_CLARO, TEJA: MURO_CLARO, LISO: M + "polished_andesite"}
    cambios = {}
    for (x, y, z), b in o.items():
        if abs(x) > 28 or y < 1 or not -54 <= z <= 57 or z > 28 and y > 13 or z < -42 and y > 10:
            continue
        nuevo = cambio.get(b) or (b.replace("polished_blackstone_brick_stairs", "polished_andesite_stairs") if "brick_stairs" in b else None)
        if nuevo and any(o.get((x + i, y + j, z + k)) == AIRE for i, j, k in vecinos):
            cambios[x, y, z] = nuevo
    for q, b in cambios.items():
        o.uno(*q, b)


def penumbra(o: Obra):
    """Luz invisible de Minecraft: la piedra negra se come la de las líneas y no se verían los adornos."""
    def luz(x, y, z, n):
        for a in {x, -x}:
            if o.get((a, y, z)) == AIRE:
                o.uno(a, y, z, M + f"light[level={n}]")
    for z in range(SALON[0] + 2, SALON[1], 5):
        for x, y in ((0, 9), (9, 9), (13, 21), (0, 26), (9, 26), (21, 5), (25, 10), (22, 15)):
            luz(x, y, z, 13)
    for z in range(31, 59, 5):
        luz(0, 7, z, 11)
        luz(4, 4, z, 11)
    for x in (12, 17, 22):
        for z in (35, 39, 43, 47, 51):
            luz(x, 6, z, 12)
    for x in (0, 4, 8, 13, 18, 23):
        luz(x, 5, -47, 12)
        luz(x, 3, -45, 11)


def galeria_adornos(o: Obra):
    for z in range(30, 59):
        for x in range(0, 6):
            alto = 12 - (0 if x < 3 else 1 if x < 5 else 2)
            if o.get((x, alto + 1, z)) not in (AIRE, None) and z not in (30, 36, 40, 46, 50, 56):
                o.pon(x, alto + 1, z, ORO if x == 2 and z % 2 else MORADO if x < 2 else M + "polished_basalt[axis=z]" if x == 3 else TEJA)
        if o.get((6, 9, z)) == AIRE or o.get((6, 8, z)) == AIRE:
            o.pon(6, 8, z, ESC % ("east", "top"))
    for z in (30, 36, 40, 46, 50, 56):
        for y, f in ((1, "bottom"), (7, "top")):
            o.pon(5, y, z, ESC % ("east", f))
        o.pon(6, 4, z, LUZ)
    for c in (33, 38, 48, 53):       # peanas con cristal delante de cada máscara
        o.pon(6, 1, c, ORO)
        o.pon(6, 2, c, M + "amethyst_cluster[facing=up]")


def armeria_adornos(o: Obra):
    u = o.uno
    for z in range(34, 53):
        for x in range(-24, -10):
            borde = x in (-24, -11) or z in (34, 52)
            u(x, 0, z, LUZ if x in (-23, -12) and 35 < z < 51 and z % 3 == 0 else LISO if borde else o[x, 0, z] if -20 < x < -14 and 39 < z < 47 else TEJA if (x + z) % 2 else PIZARRA)
            if z in (37, 43, 49):
                u(x, 9, z, M + "polished_basalt[axis=x]")
    for z, w in ((33, 1), (53, -1)):  # panoplia: escudo y dos lanzas cruzadas
        for x in range(-24, -10):
            for y in range(2, 9):
                dx, dy = x + 17.5, y - 5.5
                d = abs(dx) * .8 + abs(dy)
                lanza = abs(abs(dx) - abs(dy) * 1.7) < .6
                s = LUZ if d < 1 else MORADO if d < 2.3 else ORO if d < 3.3 else (M + "quartz_block" if dy > 2 else ORO) if lanza else NEGRO if abs(dx) < 6 else MURO
                u(x, y, z, s)
    for x in (-13, -22):             # muñecos de entrenamiento
        for z in (41, 45):
            u(x, 1, z, M + "polished_blackstone_brick_wall")
            u(x, 2, z, M + "hay_block")
            u(x, 3, z, M + "carved_pumpkin[facing=%s]" % ("west" if x == -13 else "east"))
    for z in (36, 38, 48, 50):       # lanzas apoyadas
        u(-11, 1, z, M + "polished_blackstone_brick_wall")
        u(-11, 2, z, M + "end_rod[facing=up]")
        u(-11, 3, z, M + "end_rod[facing=up]")
    for z in (39, 47):
        u(-24, 1, z, ORO)
        u(-24, 2, z, M + "lantern")


def jardin_adornos(o: Obra):
    u = o.uno
    for x in range(11, 25):
        for z in range(34, 53):
            r = math.hypot(x - 17.5, z - 43)
            if 3.2 < r <= 4.4 and not (x < 15 and 42 <= z <= 44):
                u(x, 0, z, M + "water")
                u(x, 1, z, AIRE)
                u(x, -1, z, LUZ)
            if x in (11, 24) or z in (34, 52):
                for y in range(1, 9):
                    if azar(x, y, z) < .12 and o.get((x, y, z)) == AIRE:
                        u(x, y, z, M + "moss_block" if y == 1 else M + "flowering_azalea_leaves[persistent=true]")
    for x in range(15, 21):          # lucernario
        for z in range(39, 48):
            for y in range(10, 16):
                u(x, y, z, AIRE if y < 15 else CLARO if (x + z) % 3 else M + "glass")
            if x in (15, 20) or z in (39, 47):
                u(x, 10, z, ORO)
    for x in range(10, 26):          # paredes cubiertas de musgo
        for z in range(33, 54):
            if x in (10, 25) or z in (33, 53):
                for y in range(1, 9):
                    if azar(x, y, z) < .35 and o.get((x, y, z)) not in (NEON, AIRE, ORO):
                        u(x, y, z, M + "moss_block")
    for x, z in ((14, 37), (21, 37), (14, 49), (21, 49)):  # árboles
        for y in range(1, 5):
            u(x, y, z, M + "oak_log[axis=y]")
        for i in range(-2, 3):
            for k in range(-2, 3):
                for y in (4, 5, 6):
                    d = math.hypot(i, k) + (y - 4) * .7
                    if d < 2.7 and (i or k or y > 4) and 11 <= x + i <= 24 and azar(x + i, y, z + k) > .12:
                        u(x + i, y, z + k, M + ("flowering_azalea_leaves" if azar(z + k, y, x + i) < .5 else "azalea_leaves") + "[persistent=true]")
    for x, z in ((12, 40), (12, 46), (23, 40), (23, 46), (17, 35), (18, 51)):
        u(x, 9, z, M + "spore_blossom")
    for x, z, n in ((13, 42, 2), (22, 43, 3), (16, 36, 2), (19, 50, 3)):
        for j in range(n):
            u(x, 9 - j, z, M + ("cave_vines[berries=true]" if j == n - 1 else "cave_vines_plant[berries=true]"))


def tesoro_adornos(o: Obra):
    for x in range(0, 10):
        for z in range(-53, -43):
            if o.get((x, 1, z)) != AIRE:
                continue
            borde = max(0, 3 - min(9 - x, z + 53)) if x < 9 else 3
            alto = int(borde * .8 + azar(x, 3, z) * 1.6 - .6) if z < -46 and x > 1 and (x, z) != (4, -49) else 0
            for y in range(1, alto + 1):
                o.pon(x, y, z, M + "raw_gold_block" if azar(x, y, z) < .3 else ORO)
            if alto == 0 and z < -46 and azar(z, 1, x) < .18 and x > 2:
                o.pon(x, 1, z, M + "amethyst_cluster[facing=up]")
    for x in range(0, 10):
        for z in range(-53, -43):
            if o.get((x, 9, z)) not in (AIRE, None):
                o.pon(x, 9, z, LUZ if abs(math.hypot(x, z + 49) - 4) < .5 else ORO if x == 9 else MORADO if (x + z) % 4 == 0 else TEJA)
    for x in (11, 15, 19, 23):
        o.pon(x, 4, -44, M + "lantern[hanging=true]")
    for x in range(10, 25):
        o.pon(x, 2, -46, greca(x, 1) if x % 8 else ORO)
        o.pon(x, 3, -46, greca(x, 2) if x % 8 else LUZ)


def palacio() -> Obra:
    o = Obra()
    base(o)
    salon(o)
    fachada(o)
    galeria(o)
    tesoro(o)
    garras(o)
    escalera(o)
    plaza(o)
    tejado(o)
    cupula(o)
    aureola(o)
    costados(o)
    interior(o)
    return o


# ------------------------------------------------------------------ archivos

def _estado(q: str) -> dict:
    nombre, _, props = q.partition("[")
    e = {"Name": nbt.texto(nombre)}
    if props:
        e["Properties"] = (nbt.COMPUESTO, {k: nbt.texto(v) for k, v in (p.split("=") for p in props[:-1].split(","))})
    return e


def _nbt(b: dict, o, entidades) -> bytes:
    tam = [max(p[i] for p in b) - o[i] + 1 for i in range(3)]
    nombres = sorted(set(b.values()))
    n = {q: i for i, q in enumerate(nombres)}
    lista = []
    for p in sorted(b, key=lambda p: (p[1], p[2], p[0])):
        e = {"pos": (nbt.LISTA, (nbt.ENTERO, [p[i] - o[i] for i in range(3)])), "state": (nbt.ENTERO, n[b[p]])}
        if b[p].startswith(M + "chest"):
            e["nbt"] = (nbt.COMPUESTO, {"id": nbt.texto(M + "chest"), "LootTable": nbt.texto("astralplus_jefe:chests/palace")})
        elif b[p].startswith(M + "barrel"):
            e["nbt"] = (nbt.COMPUESTO, {"id": nbt.texto(M + "barrel")})
        lista.append(e)
    return nbt.escribir({
        "DataVersion": (nbt.ENTERO, 2975), "size": (nbt.LISTA, (nbt.ENTERO, tam)),
        "palette": (nbt.LISTA, (nbt.COMPUESTO, [_estado(q) for q in nombres])),
        "blocks": (nbt.LISTA, (nbt.COMPUESTO, lista)), "entities": (nbt.LISTA, (nbt.COMPUESTO, entidades))})


def _criatura(sitio, o, quien, **mas) -> dict:
    x, y, z = sitio[0] + .5 - o[0], float(sitio[1] - o[1]), sitio[2] + .5 - o[2]
    return {"pos": (nbt.LISTA, (nbt.DOBLE, [x, y, z])), "blockPos": (nbt.LISTA, (nbt.ENTERO, [int(x), int(y), int(z)])),
            "nbt": (nbt.COMPUESTO, {"id": nbt.texto("astralplus_jefe:" + quien), **mas, "Rotation": (nbt.LISTA, (nbt.DECIMAL, [0.0, 0.0]))})}


def archivos(o: Obra | None = None) -> dict[Path, bytes]:
    o = o or palacio()
    trozos: dict = {}
    m = [min(p[i] for p in o) for i in range(3)]
    for p, s in o.items():
        trozos.setdefault(tuple((p[i] - m[i]) // PIEZA for i in range(3)), {})[p] = s
    salida, indice = {}, []
    for n, (k, b) in enumerate(sorted(trozos.items())):
        e = [min(p[i] for p in b) for i in range(3)]
        salida[CARPETA / f"{n}.nbt"] = _nbt(b, e, [_criatura(TRONO, e, "guardian", Fijo=(nbt.BYTE, 1))] * (TRONO in b) + [_criatura(g, e, "royal_guard", PersistenceRequired=(nbt.BYTE, 1)) for g in GUARDIAS if g in b]
                                              + [_criatura(g, e, "winged_guard", PersistenceRequired=(nbt.BYTE, 1)) for g in AEREAS if tuple((g[i] - m[i]) // PIEZA for i in range(3)) == k])
        indice.append([f"palace/{n}", *e])
    j = {"entrada": [0, BASE + 1, PLAZA + 2], "piezas": indice}
    salida[INDICE] = (json.dumps(j, separators=(",", ":")) + "\n").encode()
    return salida


if __name__ == "__main__":
    CARPETA.mkdir(parents=True, exist_ok=True)
    nuevos = archivos()
    for f in CARPETA.glob("*.nbt"):
        if f not in nuevos:
            f.unlink()
    for f, d in nuevos.items():
        f.write_bytes(d)
    print(len(nuevos) - 1, "piezas,", sum(map(len, nuevos.values())) // 1024, "KB")

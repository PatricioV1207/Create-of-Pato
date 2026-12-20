"""Texturas del capítulo 7.

Dos orígenes:
- Recoloreadas: texturas del juego y del pack teñidas con el color de cada material (lista TEXTURAS).
- Dibujadas a mano: plantillas de texto en fuente/texturas/<item|block>/<nombre>.txt, 16 filas de 16 letras,
  una letra por píxel; los colores de cada letra están en fuente/texturas/paleta.json («.» es transparente).
  Las líneas que empiezan por # son comentarios. Hoy solo el propulsor de plasma y su versión a medio hacer.

Solo usa la biblioteca estándar (zlib), sin Pillow.
Uso: python3 tools/texturas.py   → escribe los PNG en overlay/kubejs/assets/astralplus/textures/
"""
import json
import struct
import zipfile
import zlib
from pathlib import Path

FIRMA = b"\x89PNG\r\n\x1a\n"

# ---------- Lectura y escritura de PNG ----------


def _paeth(a, b, c):
    p = a + b - c
    pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
    if pa <= pb and pa <= pc:
        return a
    return b if pb <= pc else c


def leer_png(datos: bytes) -> tuple[int, int, list[tuple[int, int, int, int]]]:
    """Devuelve (ancho, alto, píxeles RGBA). Solo PNG de 8 bits sin entrelazar."""
    if not datos.startswith(FIRMA):
        raise ValueError("no es un PNG")
    pos, idat, paleta, trns = 8, b"", None, None
    while pos < len(datos):
        largo = struct.unpack(">I", datos[pos:pos + 4])[0]
        tipo = datos[pos + 4:pos + 8]
        cuerpo = datos[pos + 8:pos + 8 + largo]
        pos += 12 + largo
        if tipo == b"IHDR":
            ancho, alto, prof, color, _, _, entrelazado = struct.unpack(">IIBBBBB", cuerpo)
            if entrelazado or not (prof == 8 or (prof in (1, 2, 4) and color in (0, 3))):
                raise ValueError(f"PNG no admitido (profundidad {prof}, entrelazado {entrelazado})")
        elif tipo == b"PLTE":
            paleta = [tuple(cuerpo[i:i + 3]) for i in range(0, len(cuerpo), 3)]
        elif tipo == b"tRNS":
            trns = cuerpo
        elif tipo == b"IDAT":
            idat += cuerpo
    canales = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[color]
    crudo = zlib.decompress(idat)
    paso = (ancho * canales * prof + 7) // 8
    canales_filtro = canales
    filas, previa, i = [], bytearray(paso), 0
    for _ in range(alto):
        filtro = crudo[i]
        fila = bytearray(crudo[i + 1:i + 1 + paso])
        i += 1 + paso
        for x in range(paso):
            a = fila[x - canales_filtro] if x >= canales_filtro else 0
            b = previa[x]
            c = previa[x - canales_filtro] if x >= canales_filtro else 0
            if filtro == 1:
                fila[x] = (fila[x] + a) & 255
            elif filtro == 2:
                fila[x] = (fila[x] + b) & 255
            elif filtro == 3:
                fila[x] = (fila[x] + (a + b) // 2) & 255
            elif filtro == 4:
                fila[x] = (fila[x] + _paeth(a, b, c)) & 255
        filas.append(fila)
        previa = fila
    if prof < 8:
        escala = 255 // ((1 << prof) - 1)
        por_byte = 8 // prof
        filas = [bytearray(((f[x // por_byte] >> (8 - prof * (x % por_byte + 1))) & ((1 << prof) - 1))
                           * (escala if color == 0 else 1) for x in range(ancho)) for f in filas]
    pixeles = []
    for fila in filas:
        for x in range(ancho):
            v = fila[x * canales:(x + 1) * canales]
            if color == 6:
                pixeles.append(tuple(v))
            elif color == 2:
                pixeles.append((v[0], v[1], v[2], 255))
            elif color == 0:
                pixeles.append((v[0], v[0], v[0], 255))
            elif color == 4:
                pixeles.append((v[0], v[0], v[0], v[1]))
            else:
                alfa = trns[v[0]] if trns is not None and v[0] < len(trns) else 255
                pixeles.append(paleta[v[0]] + (alfa,))
    return ancho, alto, pixeles


def escribir_png(ancho: int, alto: int, pixeles: list) -> bytes:
    crudo = b"".join(b"\x00" + bytes(c for p in pixeles[y * ancho:(y + 1) * ancho] for c in p)
                     for y in range(alto))

    def trozo(tipo, cuerpo):
        return struct.pack(">I", len(cuerpo)) + tipo + cuerpo + struct.pack(">I", zlib.crc32(tipo + cuerpo))

    cabecera = struct.pack(">IIBBBBB", ancho, alto, 8, 6, 0, 0, 0)
    return FIRMA + trozo(b"IHDR", cabecera) + trozo(b"IDAT", zlib.compress(crudo, 9)) + trozo(b"IEND", b"")


# ---------- Recoloreado ----------


def _luz(p) -> float:
    return 0.299 * p[0] + 0.587 * p[1] + 0.114 * p[2]


def _tenir(pixeles, color, cuales):
    luces = [_luz(p) for p, si in zip(pixeles, cuales) if si and p[3]]
    tope = max(luces) if luces else 255
    tope = tope or 255
    salida = []
    for p, si in zip(pixeles, cuales):
        if not si:
            salida.append(p)
            continue
        g = _luz(p) / tope
        salida.append(tuple(min(255, round(c * g)) for c in color) + (p[3],))
    return salida


def recolorear(base_png: bytes, color_rgb: tuple[int, int, int]) -> bytes:
    """Pasa la textura a gris (el píxel más claro queda en 1) y la multiplica por el color."""
    ancho, alto, pixeles = leer_png(base_png)
    return escribir_png(ancho, alto, _tenir(pixeles, color_rgb, [True] * len(pixeles)))


def distancia(png_a: bytes, png_b: bytes) -> float:
    """Cuánto se parecen dos texturas de 16×16 (de una animada, su primer fotograma): diferencia media de color en
    los píxeles visibles, 0-255, y 160 por cada píxel visible en una y transparente en la otra.
    Por debajo de ~25 se confunden a simple vista."""
    a, b = leer_png(png_a)[2][:256], leer_png(png_b)[2][:256]
    total, n = 0.0, 0
    for p, q in zip(a, b):
        va, vb = p[3] > 40, q[3] > 40
        if va or vb:
            n += 1
            total += 160 if va != vb else (abs(p[0] - q[0]) + abs(p[1] - q[1]) + abs(p[2] - q[2])) / 3
    return total / n if n else 999.0


def _lab(color: int) -> tuple[float, float, float]:
    """Color 0xRRGGBB en CIELAB, el espacio en el que la distancia se parece a lo que ve el ojo."""
    def lineal(c):
        c /= 255
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (lineal((color >> s) & 255) for s in (16, 8, 0))
    x = (0.4124 * r + 0.3576 * g + 0.1805 * b) / 0.95047
    y = 0.2126 * r + 0.7152 * g + 0.0722 * b
    z = (0.0193 * r + 0.1192 * g + 0.9505 * b) / 1.08883
    f = lambda t: t ** (1 / 3) if t > 0.008856 else 7.787 * t + 16 / 116
    return 116 * f(y) - 16, 500 * (f(x) - f(y)), 200 * (f(y) - f(z))


def delta_e(a: int, b: int) -> float:
    return sum((p - q) ** 2 for p, q in zip(_lab(a), _lab(b))) ** 0.5


def color_medio(png: bytes) -> int:
    """Color medio (0xRRGGBB) de los píxeles visibles del primer fotograma."""
    visibles = [p for p in leer_png(png)[2][:256] if p[3] > 40]
    r, g, b = (round(sum(p[i] for p in visibles) / len(visibles)) for i in range(3))
    return (r << 16) | (g << 8) | b


def vetas(piedra_png: bytes, mena_png: bytes, color_rgb: tuple[int, int, int]) -> bytes:
    """Lleva las vetas de una mena a otra piedra y las tiñe. Vetas: los píxeles con color (no grises) de la mena."""
    ancho, alto, piedra = leer_png(piedra_png)
    _, _, pixeles = leer_png(mena_png)
    es_veta = [max(p[:3]) - min(p[:3]) > 20 for p in pixeles]
    tenidas = _tenir(pixeles, color_rgb, es_veta)
    return escribir_png(ancho, alto, [t if v else p for p, t, v in zip(piedra, tenidas, es_veta)])


# ---------- Las texturas del capítulo ----------

CALVAR = (83, 102, 115)        # PRIMARY de CalvarColor en Astral Generators (0x536673)
CALVAR_CLARO = (135, 165, 185)  # vetas de la mena: más claras para no confundirlas con carbón
SHIMMER = (205, 125, 255)
VENUS = (217, 194, 122)
PLASMA = (120, 205, 255)
ACIDO = (196, 222, 70)
IGNEO = (235, 95, 40)
HIPERBARICO = (220, 40, 150)    # magenta: en cobre parecía ladrillo o bronce y en verde azulado, itrio (19-12-2026)
CALVAR_OSCURO = (40, 52, 60)     # piezas a medio hacer: más oscuras que la pieza terminada

# (carpeta, nombre, fuente, función, color)
# Fuente: (principio del nombre del jar en mods/, "minecraft" o "pack", ruta dentro; «vetas» lleva una segunda ruta).
# Una ruta «origen::ruta» se lee de otro origen. Si la textura original está animada, se copia su .mcmeta.
MC = "assets/minecraft/textures"
AA = "assets/ad_astra/textures"
TR = "assets/techreborn/textures/block/machines"

TEXTURAS = [
    ("item", "raw_calvar", ("minecraft", f"{MC}/item/raw_iron.png"), "recolorear", CALVAR),
    ("item", "calvar_pin", ("pack", "kubejs/assets/createastral/textures/item/calorite_pin.png"), "recolorear", CALVAR),
    ("item", "calvar_processor", ("appliedenergistics2", "assets/ae2/textures/item/engineering_processor.png"), "recolorear", CALVAR),
    ("item", "incomplete_calvar_processor", ("pack", "kubejs/assets/createastral/textures/item/incomplete_engineering_processor.png"), "recolorear", CALVAR_OSCURO),
    # 19-12-2026: estas cinco se confundían con otras del pack (polvo de azufre, celda de TechReborn, bola de fuego,
    # ladrillo y corazón del mar); ahora parten de otra forma
    ("item", "acid_catalyst", ("minecraft", f"{MC}/item/prismarine_crystals.png"), "recolorear", ACIDO),
    ("item", "helium3_cell", ("ad_astra", f"{AA}/item/calorite_tank.png"), "recolorear", PLASMA),
    ("item", "igneous_offering", ("minecraft", f"{MC}/item/totem_of_undying.png"), "recolorear", IGNEO),
    ("item", "shimmer_blaze_core", ("minecraft", f"{MC}/item/nether_star.png"), "recolorear", SHIMMER),
    ("item", "hyperbaric_ingot", ("ad_astra", f"{AA}/item/ostrum_ingot.png"), "recolorear", HIPERBARICO),
    ("item", "jump_core", ("minecraft", f"{MC}/item/end_crystal.png"), "recolorear", PLASMA),
    ("item", "incomplete_veiled_stone", ("minecraft", f"{MC}/block/chiseled_stone_bricks.png"), "recolorear", CALVAR),
    ("block", "veiled_stone", ("minecraft", f"{MC}/block/chiseled_stone_bricks.png"), "recolorear", VENUS),
    ("block", "shimmer_altar", ("minecraft", f"{MC}/block/lodestone_side.png"), "recolorear", SHIMMER),
    # Las vetas de la mena de hierro sobre piedra de Venus (con las del diamante de Venus se confundía con esa mena)
    ("block", "venus_calvar_ore", ("ad_astra", f"{AA}/block/venus_stone.png", f"minecraft::{MC}/block/iron_ore.png"),
     "vetas", CALVAR_CLARO),
    # Frente de cada máquina del capítulo, apagada y encendida (los lados están en blocks.js)
    ("block", "atmospheric_condenser_dummy", ("TechReborn", f"{TR}/tier2_machines/vacuum_freezer_front_off.png"), "recolorear", VENUS),
    ("block", "atmospheric_condenser_dummy_on", ("TechReborn", f"{TR}/tier2_machines/vacuum_freezer_front_on.png"), "recolorear", VENUS),
    ("block", "atmospheric_fractionator_dummy", ("TechReborn", f"{TR}/tier2_machines/industrial_centrifuge_front_off.png"), "recolorear", ACIDO),
    ("block", "atmospheric_fractionator_dummy_on", ("TechReborn", f"{TR}/tier2_machines/industrial_centrifuge_front_on.png"), "recolorear", ACIDO),
    ("block", "fusion_reactor_dummy", ("TechReborn", f"{TR}/tier2_machines/implosion_compressor_front_off.png"), "recolorear", PLASMA),
    ("block", "fusion_reactor_dummy_on", ("TechReborn", f"{TR}/tier2_machines/implosion_compressor_front_on.png"), "recolorear", PLASMA),
    ("block", "plasma_forge_dummy", ("TechReborn", f"{TR}/tier2_machines/industrial_blast_furnace_front_off.png"), "recolorear", SHIMMER),
    ("block", "plasma_forge_dummy_on", ("TechReborn", f"{TR}/tier2_machines/industrial_blast_furnace_front_on.png"), "recolorear", SHIMMER),
    ("block", "steam_boiler_dummy", ("ad_astra", f"{AA}/block/coal_generator_front.png"), "recolorear", IGNEO),
    ("block", "steam_boiler_dummy_on", ("ad_astra", f"{AA}/block/coal_generator_front_active.png"), "recolorear", IGNEO),
    ("block", "steam_turbine_dummy", ("TechReborn", f"{TR}/tier2_machines/industrial_grinder_front_off.png"), "recolorear", CALVAR_CLARO),
    ("block", "steam_turbine_dummy_on", ("TechReborn", f"{TR}/tier2_machines/industrial_grinder_front_on.png"), "recolorear", CALVAR_CLARO),
]


def _leer_fuente(fuente: tuple, ruta_interna: str) -> bytes:
    """Lee una textura de la fuente. Una ruta «origen::ruta» la lee de otro origen (p. ej. «minecraft::…»)."""
    from rutas import INSTANCIA, MINECRAFT_JAR
    origen = fuente[0]
    if "::" in ruta_interna:
        origen, ruta_interna = ruta_interna.split("::", 1)
    if origen == "pack":
        return (INSTANCIA / ruta_interna).read_bytes()
    if origen == "minecraft":
        jar = MINECRAFT_JAR
    else:
        jar = next(p for p in sorted((INSTANCIA / "mods").glob("*.jar")) if p.name.startswith(origen))
    with zipfile.ZipFile(jar) as z:
        return z.read(ruta_interna)


def _animacion(fuente: tuple, ruta_interna: str) -> bytes | None:
    """El .mcmeta de una textura animada (las máquinas encendidas), o None si no está animada."""
    from rutas import INSTANCIA
    if fuente[0] == "pack":
        f = INSTANCIA / f"{ruta_interna}.mcmeta"
        return f.read_bytes() if f.is_file() else None
    try:
        return _leer_fuente(fuente, f"{ruta_interna}.mcmeta")
    except KeyError:
        return None


def generar_recoloreadas(destino: Path) -> list[Path]:
    escritos = []
    for carpeta, nombre, fuente, funcion, color in TEXTURAS:
        if funcion == "vetas":
            datos = vetas(_leer_fuente(fuente, fuente[1]), _leer_fuente(fuente, fuente[2]), color)
        else:
            datos = recolorear(_leer_fuente(fuente, fuente[1]), color)
        salida = destino / carpeta / f"{nombre}.png"
        salida.parent.mkdir(parents=True, exist_ok=True)
        salida.write_bytes(datos)
        escritos.append(salida)
        animacion = _animacion(fuente, fuente[1])
        if animacion is not None:
            salida.with_name(f"{nombre}.png.mcmeta").write_bytes(animacion)
            escritos.append(salida.with_name(f"{nombre}.png.mcmeta"))
    return escritos


# ---------- Dibujadas a mano ----------

def _fuente() -> Path:
    from rutas import REPO
    return REPO / "fuente/texturas"


FUENTE = _fuente()


def paleta() -> dict[str, tuple[int, int, int, int]]:
    """Letra → color RGBA. Los colores se escriben #RRGGBB o #RRGGBBAA; las claves que empiezan por _ son notas."""
    colores = {}
    for letra, hexa in json.loads((FUENTE / "paleta.json").read_text(encoding="utf-8")).items():
        if letra.startswith("_"):
            continue
        h = hexa.lstrip("#")
        colores[letra] = tuple(int(h[i:i + 2], 16) for i in range(0, len(h), 2)) + ((255,) if len(h) == 6 else ())
    return colores


def leer_plantilla(archivo: Path) -> list[str]:
    return [l for l in archivo.read_text(encoding="utf-8").splitlines() if l.strip() and not l.startswith("#")]


def generar_plantillas(destino: Path) -> list[Path]:
    colores = paleta()
    escritos = []
    for plantilla in sorted(FUENTE.glob("*/*.txt")):
        filas = leer_plantilla(plantilla)
        if len(filas) != 16 or any(len(f) != 16 for f in filas):
            raise ValueError(f"{plantilla.name}: la plantilla debe tener 16 filas de 16 letras")
        salida = destino / plantilla.parent.name / f"{plantilla.stem}.png"
        salida.parent.mkdir(parents=True, exist_ok=True)
        salida.write_bytes(escribir_png(16, 16, [colores[c] for fila in filas for c in fila]))
        escritos.append(salida)
    return escritos


def generar(destino: Path) -> list[Path]:
    return generar_recoloreadas(destino) + generar_plantillas(destino)


if __name__ == "__main__":
    from rutas import REPO
    hechos = generar(REPO / "overlay/kubejs/assets/astralplus/textures")
    print(f"{len(hechos)} texturas escritas")

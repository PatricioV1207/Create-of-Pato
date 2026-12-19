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


def mena(piedra_png: bytes, mena_png: bytes, color_rgb: tuple[int, int, int]) -> bytes:
    """Recolorea solo las vetas: los píxeles de la mena que no coinciden con su piedra."""
    _, _, piedra = leer_png(piedra_png)
    ancho, alto, pixeles = leer_png(mena_png)
    return escribir_png(ancho, alto, _tenir(pixeles, color_rgb, [a != b for a, b in zip(pixeles, piedra)]))


# ---------- Las texturas del capítulo ----------

CALVAR = (83, 102, 115)        # PRIMARY de CalvarColor en Astral Generators (0x536673)
CALVAR_CLARO = (135, 165, 185)  # vetas de la mena: más claras para no confundirlas con carbón
SHIMMER = (205, 125, 255)
VENUS = (217, 194, 122)
PLASMA = (120, 205, 255)
ACIDO = (196, 222, 70)
IGNEO = (235, 95, 40)
HIPERBARICO = (214, 160, 72)

# (carpeta, nombre, fuente, función, argumentos)
# Fuente: (archivo dentro de mods/ o "minecraft", ruta dentro del jar)
TEXTURAS = [
    ("item", "raw_calvar", ("minecraft", "assets/minecraft/textures/item/raw_iron.png"), "recolorear", CALVAR),
    ("item", "calvar_pin", ("pack", "kubejs/assets/createastral/textures/item/calorite_pin.png"), "recolorear", CALVAR),
    ("item", "calvar_processor", ("appliedenergistics2", "assets/ae2/textures/item/engineering_processor.png"), "recolorear", CALVAR),
    ("item", "incomplete_calvar_processor", ("pack", "kubejs/assets/createastral/textures/item/incomplete_engineering_processor.png"), "recolorear", CALVAR),
    ("item", "acid_catalyst", ("minecraft", "assets/minecraft/textures/item/glowstone_dust.png"), "recolorear", ACIDO),
    ("item", "helium3_cell", ("TechReborn", "assets/techreborn/textures/item/cell_base.png"), "recolorear", PLASMA),
    ("item", "igneous_offering", ("minecraft", "assets/minecraft/textures/item/fire_charge.png"), "recolorear", IGNEO),
    ("item", "shimmer_blaze_core", ("minecraft", "assets/minecraft/textures/item/nether_star.png"), "recolorear", SHIMMER),
    ("item", "hyperbaric_ingot", ("minecraft", "assets/minecraft/textures/item/iron_ingot.png"), "recolorear", HIPERBARICO),
    ("item", "jump_core", ("minecraft", "assets/minecraft/textures/item/heart_of_the_sea.png"), "recolorear", PLASMA),
    ("item", "incomplete_veiled_stone", ("minecraft", "assets/minecraft/textures/block/chiseled_stone_bricks.png"), "recolorear", CALVAR),
    ("block", "veiled_stone", ("minecraft", "assets/minecraft/textures/block/chiseled_stone_bricks.png"), "recolorear", VENUS),
    ("block", "shimmer_altar", ("minecraft", "assets/minecraft/textures/block/lodestone_side.png"), "recolorear", SHIMMER),
    ("block", "venus_calvar_ore", (" ad_astra", "assets/ad_astra/textures/block/venus_stone.png",
                                   "assets/ad_astra/textures/block/venus_diamond_ore.png"), "mena", CALVAR_CLARO),
]


def _leer_fuente(fuente: tuple, ruta_interna: str) -> bytes:
    from rutas import INSTANCIA
    origen = fuente[0]
    if origen == "pack":
        return (INSTANCIA / ruta_interna).read_bytes()
    if origen == "minecraft":
        jar = Path("/Users/patricio/Documents/curseforge/minecraft/Install/versions/1.18.2/1.18.2.jar")
    else:
        jar = next(p for p in sorted((INSTANCIA / "mods").glob("*.jar")) if p.name.startswith(origen))
    with zipfile.ZipFile(jar) as z:
        return z.read(ruta_interna)


def generar_recoloreadas(destino: Path) -> list[Path]:
    escritos = []
    for carpeta, nombre, fuente, funcion, color in TEXTURAS:
        if funcion == "mena":
            datos = mena(_leer_fuente(fuente, fuente[1]), _leer_fuente(fuente, fuente[2]), color)
        else:
            datos = recolorear(_leer_fuente(fuente, fuente[1]), color)
        salida = destino / carpeta / f"{nombre}.png"
        salida.parent.mkdir(parents=True, exist_ok=True)
        salida.write_bytes(datos)
        escritos.append(salida)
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

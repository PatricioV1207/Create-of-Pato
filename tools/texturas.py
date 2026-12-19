"""Texturas del capítulo 7, dibujadas a mano píxel a píxel.

Cada textura es una plantilla de texto en fuente/texturas/<item|block>/<nombre>.txt: 16 filas de 16 letras,
una letra por píxel. Los colores de cada letra están en fuente/texturas/paleta.json («.» es transparente).
Las líneas que empiezan por # son comentarios.

Solo usa la biblioteca estándar (zlib), sin Pillow.
Uso: python3 tools/texturas.py   → escribe los PNG en overlay/kubejs/assets/astralplus/textures/
"""
import json
import struct
import zlib
from pathlib import Path

from rutas import REPO

FUENTE = REPO / "fuente/texturas"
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


# ---------- Plantillas ----------


def paleta() -> dict[str, tuple[int, int, int, int]]:
    """Letra → color RGBA. Los colores se escriben #RRGGBB o #RRGGBBAA."""
    colores = {}
    for letra, hexa in json.loads((FUENTE / "paleta.json").read_text(encoding="utf-8")).items():
        if letra.startswith("_"):
            continue
        h = hexa.lstrip("#")
        colores[letra] = tuple(int(h[i:i + 2], 16) for i in range(0, len(h), 2)) + ((255,) if len(h) == 6 else ())
    return colores


def leer_plantilla(archivo: Path) -> list[str]:
    return [l.rstrip("\n") for l in archivo.read_text(encoding="utf-8").splitlines()
            if l.strip() and not l.startswith("#")]


def generar(destino: Path) -> list[Path]:
    colores = paleta()
    escritos = []
    for plantilla in sorted(FUENTE.glob("*/*.txt")):
        filas = leer_plantilla(plantilla)
        if len(filas) != 16 or any(len(f) != 16 for f in filas):
            raise ValueError(f"{plantilla.name}: la plantilla debe tener 16 filas de 16 letras")
        pixeles = [colores[c] for fila in filas for c in fila]
        salida = destino / plantilla.parent.name / f"{plantilla.stem}.png"
        salida.parent.mkdir(parents=True, exist_ok=True)
        salida.write_bytes(escribir_png(16, 16, pixeles))
        escritos.append(salida)
    return escritos


if __name__ == "__main__":
    hechos = generar(REPO / "overlay/kubejs/assets/astralplus/textures")
    print(f"{len(hechos)} texturas escritas")

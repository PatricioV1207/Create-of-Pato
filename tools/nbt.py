"""Lectura y escritura del formato NBT de Minecraft (el binario de las estructuras .nbt), sin bibliotecas externas.

Cada valor se guarda con su tipo, como una tupla (tipo, valor), para que leer y volver a escribir dé los mismos bytes:
- números y textos: (tipo, número o texto)
- listas: (9, (tipo de los elementos, [valores sin tipo]))
- compuestos: (10, {nombre: (tipo, valor)}), en el mismo orden que el archivo
- listas de bytes, enteros y largos (7, 11, 12): (tipo, [números])
"""
import gzip
import io
import struct

FIN, BYTE, CORTO, ENTERO, LARGO, DECIMAL, DOBLE, BYTES, TEXTO, LISTA, COMPUESTO, ENTEROS, LARGOS = range(13)
_NUMEROS = {BYTE: ">b", CORTO: ">h", ENTERO: ">i", LARGO: ">q", DECIMAL: ">f", DOBLE: ">d"}


def _leer_valor(f, tipo):
    if tipo in _NUMEROS:
        formato = _NUMEROS[tipo]
        return struct.unpack(formato, f.read(struct.calcsize(formato)))[0]
    if tipo == TEXTO:
        n = struct.unpack(">H", f.read(2))[0]
        return f.read(n).decode("utf-8")
    if tipo == LISTA:
        tipo_elem = f.read(1)[0]
        n = struct.unpack(">i", f.read(4))[0]
        return (tipo_elem, [_leer_valor(f, tipo_elem) for _ in range(n)])
    if tipo == COMPUESTO:
        d = {}
        while True:
            t = f.read(1)[0]
            if t == FIN:
                return d
            nombre = _leer_valor(f, TEXTO)
            d[nombre] = (t, _leer_valor(f, t))
    if tipo in (BYTES, ENTEROS, LARGOS):
        n = struct.unpack(">i", f.read(4))[0]
        formato = {BYTES: ">b", ENTEROS: ">i", LARGOS: ">q"}[tipo]
        return [struct.unpack(formato, f.read(struct.calcsize(formato)))[0] for _ in range(n)]
    raise ValueError(f"tipo NBT desconocido: {tipo}")


def _escribir_valor(f, tipo, valor):
    if tipo in _NUMEROS:
        f.write(struct.pack(_NUMEROS[tipo], valor))
    elif tipo == TEXTO:
        datos = valor.encode("utf-8")
        f.write(struct.pack(">H", len(datos)) + datos)
    elif tipo == LISTA:
        tipo_elem, elementos = valor
        f.write(bytes([tipo_elem]) + struct.pack(">i", len(elementos)))
        for e in elementos:
            _escribir_valor(f, tipo_elem, e)
    elif tipo == COMPUESTO:
        for nombre, (t, v) in valor.items():
            f.write(bytes([t]))
            _escribir_valor(f, TEXTO, nombre)
            _escribir_valor(f, t, v)
        f.write(bytes([FIN]))
    elif tipo in (BYTES, ENTEROS, LARGOS):
        formato = {BYTES: ">b", ENTEROS: ">i", LARGOS: ">q"}[tipo]
        f.write(struct.pack(">i", len(valor)))
        for x in valor:
            f.write(struct.pack(formato, x))
    else:
        raise ValueError(f"tipo NBT desconocido: {tipo}")


def leer(datos: bytes) -> dict:
    """Devuelve el compuesto raíz de un .nbt (comprimido con gzip o no)."""
    if datos[:2] == b"\x1f\x8b":
        datos = gzip.decompress(datos)
    f = io.BytesIO(datos)
    tipo = f.read(1)[0]
    if tipo != COMPUESTO:
        raise ValueError("un .nbt empieza por un compuesto")
    _leer_valor(f, TEXTO)  # nombre de la raíz (vacío en las estructuras)
    return _leer_valor(f, COMPUESTO)


def escribir(raiz: dict) -> bytes:
    """El .nbt comprimido con gzip, como los guarda Minecraft. Fecha 0: mismos datos, mismos bytes."""
    f = io.BytesIO()
    f.write(bytes([COMPUESTO]))
    _escribir_valor(f, TEXTO, "")
    _escribir_valor(f, COMPUESTO, raiz)
    return gzip.compress(f.getvalue(), mtime=0)


def texto(valor: str) -> tuple:
    return (TEXTO, valor)

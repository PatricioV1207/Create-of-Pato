import json
import re
import struct
import tempfile
import unittest
import zipfile
import zlib
from pathlib import Path

from rutas import INSTANCIA, MINECRAFT_JAR, REPO
from texturas import (FUENTE, TEXTURAS, _leer_fuente, color_medio, delta_e, distancia, escribir_png, generar_plantillas,
                      generar_recoloreadas, leer_plantilla, leer_png, paleta, recolorear)

OVERLAY = REPO / "overlay/kubejs/assets/astralplus/textures"


def _png_rgba(ancho: int, alto: int, pixel: tuple) -> bytes:
    fila = b"\x00" + bytes(pixel) * ancho
    datos = zlib.compress(fila * alto)

    def trozo(tipo, cuerpo):
        return struct.pack(">I", len(cuerpo)) + tipo + cuerpo + struct.pack(">I", zlib.crc32(tipo + cuerpo))

    cabecera = struct.pack(">IIBBBBB", ancho, alto, 8, 6, 0, 0, 0)
    return b"\x89PNG\r\n\x1a\n" + trozo(b"IHDR", cabecera) + trozo(b"IDAT", datos) + trozo(b"IEND", b"")


def _plantillas() -> list[Path]:
    return sorted(FUENTE.glob("*/*.txt"))


def _nombres_plantillas() -> set[str]:
    return {f"{p.parent.name}/{p.stem}" for p in _plantillas()}


def _nombres_recoloreadas() -> set[str]:
    return {f"{carpeta}/{nombre}" for carpeta, nombre, *_ in TEXTURAS}


def _comparar(test, escritos: list[Path], raiz: str):
    for p in escritos:
        rel = p.relative_to(raiz)
        test.assertEqual((OVERLAY / rel).read_bytes(), p.read_bytes(), f"regenerar: {rel}")


class TestRecolorear(unittest.TestCase):
    def test_recolorear_tamano(self):
        salida = recolorear(_png_rgba(16, 16, (10, 20, 30, 255)), (83, 102, 115))
        ancho, alto, _ = leer_png(salida)
        self.assertEqual((ancho, alto), (16, 16))

    def test_recolorear_blanco(self):
        salida = recolorear(_png_rgba(1, 1, (255, 255, 255, 255)), (83, 102, 115))
        self.assertEqual(leer_png(salida)[2][0], (83, 102, 115, 255))

    def test_recolorear_respeta_transparencia(self):
        salida = recolorear(_png_rgba(1, 1, (255, 255, 255, 0)), (83, 102, 115))
        self.assertEqual(leer_png(salida)[2][0][3], 0)

    def test_leer_paleta_4_bits(self):
        # 2x1 píxeles con paleta de 2 colores: índice 0 rojo, índice 1 verde transparente
        cuerpo = struct.pack(">IIBBBBB", 2, 1, 4, 3, 0, 0, 0)

        def trozo(tipo, c):
            return struct.pack(">I", len(c)) + tipo + c + struct.pack(">I", zlib.crc32(tipo + c))
        png = (b"\x89PNG\r\n\x1a\n" + trozo(b"IHDR", cuerpo)
               + trozo(b"PLTE", bytes([255, 0, 0, 0, 255, 0])) + trozo(b"tRNS", bytes([255, 0]))
               + trozo(b"IDAT", zlib.compress(b"\x00\x01")) + trozo(b"IEND", b""))
        self.assertEqual(leer_png(png)[2], [(255, 0, 0, 255), (0, 255, 0, 0)])

    def test_png_ida_y_vuelta(self):
        pixeles = [(x * 16, y * 16, 128, 255 if (x + y) % 3 else 0) for y in range(16) for x in range(16)]
        self.assertEqual(leer_png(escribir_png(16, 16, pixeles)), (16, 16, pixeles))


class TestOrigenDeCadaTextura(unittest.TestCase):
    def test_solo_el_propulsor_esta_dibujado_a_mano(self):
        """Patricio eligió (18-12-2026) dejar a mano solo las dos del propulsor; el resto, como antes."""
        self.assertEqual(_nombres_plantillas(), {"item/plasma_thruster", "item/incomplete_plasma_thruster"})

    def test_cada_textura_tiene_un_solo_origen(self):
        hechas = {p.relative_to(OVERLAY).with_suffix("").as_posix() for p in OVERLAY.rglob("*.png")}
        a_mano, recoloreadas = _nombres_plantillas(), _nombres_recoloreadas()
        self.assertEqual(a_mano & recoloreadas, set())
        self.assertEqual(hechas, a_mano | recoloreadas)


class TestPlantillas(unittest.TestCase):
    def test_plantillas_16x16_con_letras_de_la_paleta(self):
        letras = set(paleta())
        for f in _plantillas():
            filas = leer_plantilla(f)
            self.assertEqual(len(filas), 16, f.name)
            for n, fila in enumerate(filas, 1):
                self.assertEqual(len(fila), 16, f"{f.name} fila {n}")
                self.assertFalse(set(fila) - letras, f"{f.name} fila {n}: letras sin color")

    def test_plantillas_al_dia(self):
        """Los PNG dibujados a mano son los que salen de sus plantillas (nadie olvidó regenerar)."""
        with tempfile.TemporaryDirectory() as t:
            _comparar(self, generar_plantillas(Path(t)), t)

    def test_incompleta_distinta_de_la_pieza(self):
        incompleta = leer_plantilla(FUENTE / "item/incomplete_plasma_thruster.txt")
        pieza = leer_plantilla(FUENTE / "item/plasma_thruster.txt")
        distintos = sum(a != b for fa, fb in zip(incompleta, pieza) for a, b in zip(fa, fb))
        self.assertGreaterEqual(distintos, 20)


@unittest.skipUnless((INSTANCIA / "mods").is_dir(), "hace falta la instancia original para leer las texturas base")
class TestRecoloreadasComoAntes(unittest.TestCase):
    def test_recoloreadas_al_dia(self):
        """Las 26 recoloreadas (y las animaciones de las máquinas encendidas) salen idénticas a las del repositorio."""
        with tempfile.TemporaryDirectory() as t:
            escritos = generar_recoloreadas(Path(t))
            self.assertEqual(len([p for p in escritos if p.suffix == ".png"]), 26)
            _comparar(self, escritos, t)


MAQUINAS = ["atmospheric_condenser", "atmospheric_fractionator", "fusion_reactor", "plasma_forge", "steam_boiler",
            "steam_turbine"]
# Texturas del pack con las que se confundían las nuestras (medido el 19-12-2026 contra las 21.303 del pack)
CONFUSIONES = {
    "item/hyperbaric_ingot": [("minecraft", "assets/minecraft/textures/item/brick.png"),
                              ("TechReborn", "assets/techreborn/textures/item/ingot/bronze_ingot.png")],
    "item/igneous_offering": [("minecraft", "assets/minecraft/textures/item/fire_charge.png")],
    "item/jump_core": [("minecraft", "assets/minecraft/textures/item/heart_of_the_sea.png")],
    "item/acid_catalyst": [("TechReborn", "assets/techreborn/textures/item/dust/sulfur_dust.png")],
    "item/helium3_cell": [("TechReborn", "assets/techreborn/textures/item/cell_base.png")],
    "block/venus_calvar_ore": [("ad_astra", "assets/ad_astra/textures/block/venus_diamond_ore.png")],
    "block/steam_turbine_dummy": [("ad_astra", "assets/ad_astra/textures/block/compressor_front.png")],
}


def _overlay(nombre: str) -> bytes:
    return (OVERLAY / f"{nombre}.png").read_bytes()


class TestAspectoPropio(unittest.TestCase):
    """Patricio (19-12-2026): «objetos diferentes tienen la misma skin», p. ej. la carcasa de Calvar y el condensador."""

    def test_maquinas_con_aspecto_propio(self):
        """Cada máquina tiene su bloque de aspecto, como las del pack (createastral:distillery_dummy), oculto en REI."""
        bloques = (REPO / "overlay/kubejs/startup_scripts/registry/astralplus/blocks.js").read_text(encoding="utf-8")
        rei = (REPO / "overlay/kubejs/client_scripts/astralplus/ocultar.js").read_text(encoding="utf-8")
        for m in MAQUINAS:
            aspecto = json.loads((REPO / f"overlay/kubejs/data/astralplus/machines/{m}.json")
                                 .read_text(encoding="utf-8"))["appearance"]
            self.assertEqual(aspecto["block"], f"astralplus:{m}_dummy")
            self.assertEqual(aspecto["running"]["block"], f"astralplus:{m}_dummy_on")
            for bloque in (aspecto["block"], aspecto["running"]["block"]):
                self.assertIn(f'"{bloque}"', bloques, "registrado")
                self.assertIn(f'"{bloque}"', rei, "oculto en REI")

    def test_helio3_no_se_llama_como_la_celda_de_techreborn(self):
        """TechReborn ya tiene «Helium3 Cell» (su celda con helio-3)."""
        en = json.loads((REPO / "overlay/kubejs/assets/astralplus/lang/en_us.json").read_text(encoding="utf-8"))
        es = json.loads((REPO / "overlay/kubejs/assets/astralplus/lang/es_es.json").read_text(encoding="utf-8"))
        self.assertNotIn("Cell", en["item.astralplus.helium3_cell"])
        self.assertNotIn("Celda", es["item.astralplus.helium3_cell"])


@unittest.skipUnless((INSTANCIA / "mods").is_dir(), "hace falta la instancia original para leer las texturas base")
class TestNadaSeConfunde(unittest.TestCase):
    def test_lejos_de_las_que_se_confundian(self):
        for nuestra, del_pack in CONFUSIONES.items():
            for fuente, ruta in del_pack:
                d = distancia(_overlay(nuestra), _leer_fuente((fuente,), ruta))
                self.assertGreaterEqual(d, 25, f"{nuestra} se parece a {ruta} ({d:.1f})")

    def test_lingotes_de_otro_color(self):
        """Un lingote se reconoce por su color más que por su forma: el hiperbárico verde azulado parecía itrio
        (Patricio, 19-12-2026), aunque píxel a píxel daba 79. Se compara el color medio con los del pack."""
        del_pack = {}
        for jar in [MINECRAFT_JAR] + sorted((INSTANCIA / "mods").glob("*.jar")):
            with zipfile.ZipFile(jar) as z:
                for n in z.namelist():
                    if re.search(r"/textures/item/.*(ingot|yttrium)[^/]*\.png$", n):
                        del_pack[n] = color_medio(z.read(n))
        for f in (INSTANCIA / "kubejs/assets").rglob("*.png"):
            if re.search(r"/textures/item/.*(ingot|yttrium)[^/]*\.png$", f.as_posix()):
                del_pack[f.as_posix()] = color_medio(f.read_bytes())
        self.assertGreater(len(del_pack), 50)
        for nuestro in OVERLAY.glob("item/*ingot*.png"):
            color = color_medio(nuestro.read_bytes())
            for nombre, suyo in del_pack.items():
                self.assertGreaterEqual(delta_e(color, suyo), 20, f"{nuestro.name} se parece a {nombre}")

    def test_lejos_de_su_textura_de_origen(self):
        """Recolorear con un color parecido al original no cambia nada (la turbina con el compresor daba 11,5)."""
        for carpeta, nombre, fuente, funcion, color in TEXTURAS:
            d = distancia(_overlay(f"{carpeta}/{nombre}"), _leer_fuente(fuente, fuente[-1]))
            self.assertGreaterEqual(d, 25, f"{nombre} ({d:.1f})")

    def test_distintas_entre_si(self):
        """Ninguna de las nuestras se confunde con otra (salvo una máquina apagada y encendida)."""
        nombres = sorted(_nombres_recoloreadas() | _nombres_plantillas())
        for i, a in enumerate(nombres):
            for b in nombres[i + 1:]:
                if b == f"{a}_on":
                    continue
                d = distancia(_overlay(a), _overlay(b))
                self.assertGreaterEqual(d, 20, f"{a} y {b} se parecen ({d:.1f})")


if __name__ == "__main__":
    unittest.main()

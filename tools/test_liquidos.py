"""Los líquidos del capítulo no se confunden con otros del pack (Patricio, 19-12-2026: «varios líquidos» iguales).

Se compara el color con ΔE (distancia CIELAB, la que se usa para decir si dos colores se ven iguales):
por debajo de 10 casi no se distinguen y por debajo de 20 se parecen mucho.
"""
import re
import unittest
import zipfile

from rutas import INSTANCIA, MINECRAFT_JAR, REPO
from texturas import delta_e

FLUIDOS = REPO / "overlay/kubejs/startup_scripts/registry/astralplus/fluids.js"
# Colores de cubo medidos en el pack (19-12-2026) con los que se confundían los nuestros, y los de siempre
DEL_PACK = {
    "compound_mixture": 0x66786F,
    "techreborn:sodium_persulfate": 0x346E6E,
    "createaddition:bioethanol": 0xDBC073,
    "haars_icey_pale_lager_fluid": 0xF0D697,
    "minecraft:water": 0x3F76E4,
    "minecraft:lava": 0xD96415,
    "molten_calorite": 0xC41A39,
    "molten_desh": 0xEC8742,
}


def _colores() -> dict[str, int]:
    js = FLUIDOS.read_text(encoding="utf-8")
    return {nombre: int(color, 16) for nombre, color in re.findall(r'create\("(\w+)"\)\s*\.\w+Texture\(0x(\w+)\)', js)}


class TestColoresDeLiquidos(unittest.TestCase):
    def test_delta_e(self):
        self.assertAlmostEqual(delta_e(0xFFFFFF, 0x000000), 100, delta=0.5)

    def test_cubo_del_mismo_color_que_el_liquido(self):
        js = FLUIDOS.read_text(encoding="utf-8")
        for liquido, color in re.findall(r'Texture\((0x\w+)\)\s*\.bucketColor\((0x\w+)\)', js):
            self.assertEqual(liquido, color)

    def test_distintos_de_los_del_pack(self):
        colores = _colores()
        self.assertEqual(set(colores), {"molten_calvar", "venusian_atmosphere"})
        for nombre, color in colores.items():
            for otro, suyo in DEL_PACK.items():
                self.assertGreaterEqual(delta_e(color, suyo), 20, f"{nombre} se parece a {otro}")
        self.assertGreaterEqual(delta_e(*colores.values()), 20)


if __name__ == "__main__":
    unittest.main()


def _cadenas() -> dict[str, str]:
    """Cada líquido de fluids.js con su cadena de llamadas, desde su create(...) hasta el siguiente."""
    js = FLUIDOS.read_text(encoding="utf-8")
    trozos = re.split(r'(?=\.create\(")', js)[1:]
    return {re.match(r'\.create\("(\w+)"\)', t).group(1): t for t in trozos}


def _existe_textura(textura: str) -> bool:
    espacio, ruta = textura.split(":", 1)
    interna = f"assets/{espacio}/textures/{ruta}.png"
    for jar in [MINECRAFT_JAR] + sorted((INSTANCIA / "mods").glob("*.jar")):
        with zipfile.ZipFile(jar) as z:
            if interna in z.namelist():
                return True
    return False


class TestTexturasDeLiquidos(unittest.TestCase):
    """Architectury dibuja los líquidos con texturas sacadas del atlas de bloques, pero no mete ninguna en él.
    Las de KubeJS (thin_fluid_*, thick_fluid_*) no las usa ningún bloque, así que salen como «textura que falta»
    (Patricio, 19-12-2026: el cubo de atmósfera venusiana «bugeado»). Por eso el pack usa las de Tinkers."""

    def test_texturas_que_el_juego_carga(self):
        cadenas = _cadenas()
        self.assertEqual(set(cadenas), {"molten_calvar", "venusian_atmosphere"})
        for nombre, cadena in cadenas.items():
            for metodo in ("stillTexture", "flowingTexture"):
                hallada = re.search(metodo + r'\("([\w:/]+)"\)', cadena)
                self.assertIsNotNone(hallada, f"{nombre}: falta {metodo}")
                self.assertFalse(hallada.group(1).startswith("kubejs:"), f"{nombre}: {hallada.group(1)}")

    @unittest.skipUnless((INSTANCIA / "mods").is_dir(), "hace falta la instancia original para leer las texturas")
    def test_las_texturas_existen(self):
        for nombre, cadena in _cadenas().items():
            for textura in re.findall(r'(?:still|flowing)Texture\("([\w:/]+)"\)', cadena):
                self.assertTrue(_existe_textura(textura), f"{nombre}: no existe {textura}")

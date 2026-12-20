"""Los tipos de requisito de Custom Machinery que usan nuestras recetas existen de verdad.

Si un tipo no existe, Custom Machinery no para la carga ni avisa en el chat: escribe
«Unknown registry key» en el registro, quita ese requisito de la receta y sigue. Así el
Gas Mixer hacía tritio sin eje («custommachinerycreate:contraption» en vez de
«custommachinery:contraption»). Esta prueba lee los nombres que registran Custom Machinery
y Custom Machinery Create directamente de sus jar.
"""
import re
import struct
import unittest
import zipfile

import rutas

SCRIPTS = rutas.REPO / "overlay/kubejs/server_scripts"
# jar (inicio del nombre) → clase que registra sus tipos. Los dos registran con el nombre
# de Custom Machinery, «custommachinery:…».
REGISTROS = {
    "CustomMachinery-fabric-": "fr/frinn/custommachinery/common/init/Registration.class",
    "CustomMachineryCreate-fabric-": "fr/frinn/custommachinerycreate/Registration.class",
}
TIPO = re.compile(r"""type\s*:\s*["'](custommachinery[a-z]*):([a-z0-9_]+)["']""")


def textos_de_clase(datos: bytes) -> set[str]:
    """Las cadenas (CONSTANT_Utf8) de la tabla de constantes de un .class."""
    total = struct.unpack(">H", datos[8:10])[0]
    i, k, salida = 10, 1, set()
    while k < total:
        etiqueta = datos[i]
        if etiqueta == 1:
            largo = struct.unpack(">H", datos[i + 1:i + 3])[0]
            salida.add(datos[i + 3:i + 3 + largo].decode("utf-8", "replace"))
            i += 3 + largo
        elif etiqueta in (5, 6):  # long y double ocupan dos huecos
            i += 9
            k += 1
        elif etiqueta in (7, 8, 16, 19, 20):
            i += 3
        elif etiqueta == 15:
            i += 4
        elif etiqueta in (3, 4, 9, 10, 11, 12, 17, 18):
            i += 5
        else:
            raise ValueError(f"etiqueta desconocida {etiqueta} en la posición {i}")
        k += 1
    return salida


def nombres_registrados(carpeta_mods) -> set[str]:
    nombres = set()
    for prefijo, clase in REGISTROS.items():
        jars = sorted(carpeta_mods.glob(prefijo + "*.jar"))
        if not jars:
            raise FileNotFoundError(prefijo)
        with zipfile.ZipFile(jars[-1]) as z:
            nombres |= textos_de_clase(z.read(clase))
    return nombres


def tipos_usados() -> dict[str, list[str]]:
    """«espacio:nombre» → archivos de script donde sale."""
    usados: dict[str, list[str]] = {}
    for js in sorted(SCRIPTS.rglob("*.js")):
        for espacio, nombre in TIPO.findall(js.read_text(encoding="utf-8")):
            usados.setdefault(f"{espacio}:{nombre}", []).append(js.relative_to(rutas.REPO).as_posix())
    return usados


MODS = rutas.INSTANCIA / "mods" if rutas.INSTANCIA else None


class TestTextosDeClase(unittest.TestCase):
    def test_lee_las_cadenas(self):
        # Una clase mínima: cabecera, 4 constantes (Utf8 «hola», Class→1, Long que ocupa 2 huecos)
        tabla = (b"\x01\x00\x04hola" + b"\x07\x00\x01" + b"\x05" + b"\x00" * 8)
        datos = b"\xca\xfe\xba\xbe\x00\x00\x00\x3d" + struct.pack(">H", 5) + tabla
        self.assertEqual(textos_de_clase(datos), {"hola"})


@unittest.skipUnless(MODS and MODS.is_dir(), "no está el perfil del pack")
class TestTiposCustomMachinery(unittest.TestCase):
    def test_los_registros_traen_los_tipos_conocidos(self):
        nombres = nombres_registrados(MODS)
        for conocido in ("fluid", "item", "energy", "structure", "contraption"):
            self.assertIn(conocido, nombres)

    def test_nuestras_recetas_usan_tipos_que_existen(self):
        nombres = nombres_registrados(MODS)
        usados = tipos_usados()
        self.assertIn("custommachinery:fluid", usados)
        malos = {
            tipo: archivos
            for tipo, archivos in usados.items()
            if not tipo.startswith("custommachinery:") or tipo.split(":", 1)[1] not in nombres
        }
        self.assertEqual(malos, {}, "tipos que Custom Machinery no conoce (los quita sin avisar)")


if __name__ == "__main__":
    unittest.main()

import json
import re
import unittest

from empaquetar import contenido
from rutas import INSTANCIA, REPO


def _lista(texto: str, nombre: str) -> list[str]:
    m = re.search(rf"<!-- {nombre}-INICIO -->(.*?)<!-- {nombre}-FIN -->", texto, re.S)
    return re.findall(r"^- `([^`]+)`", m.group(1), re.M) if m else []


class TestInstalarMd(unittest.TestCase):
    """La lista de archivos de INSTALAR.md (para deshacer la instalación) coincide con el paquete."""

    def setUp(self):
        self.texto = (REPO / "INSTALAR.md").read_text(encoding="utf-8")
        self.nuevos = _lista(self.texto, "ARCHIVOS-NUEVOS")
        self.archivos = sorted(contenido(REPO))

    def _cubierto(self, archivo: str, entradas: list[str]) -> bool:
        return any(archivo == e or (e.endswith("/") and archivo.startswith(e)) for e in entradas)

    def test_cada_archivo_esta_en_la_lista(self):
        self.assertTrue(self.nuevos)
        sueltos = [a for a in self.archivos if not self._cubierto(a, self.nuevos)]
        self.assertEqual(sueltos, [])

    def test_pasos_para_windows(self):
        """Patricio prueba en un PC con Windows: debe poder instalarlo sin Python ni rutas de Mac."""
        self.assertIn("Windows", self.texto)
        self.assertIn("Abrir carpeta", self.texto.split("## 2.")[0])

    def test_no_sobra_ninguna_entrada(self):
        for e in self.nuevos:
            self.assertTrue(any(self._cubierto(a, [e]) for a in self.archivos), e)

    def test_no_sustituye_archivos_del_pack(self):
        """INSTALAR.md dice que para deshacerlo basta con borrar: ningún archivo puede existir ya en el pack."""
        self.assertEqual(json.loads((REPO / "tools/originales.json").read_text(encoding="utf-8")), {})
        self.assertEqual([a for a in self.archivos if (INSTANCIA / a).exists()], [])


if __name__ == "__main__":
    unittest.main()

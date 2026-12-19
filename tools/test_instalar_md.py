import json
import re
import unittest

from rutas import REPO


def _lista(texto: str, nombre: str) -> list[str]:
    m = re.search(rf"<!-- {nombre}-INICIO -->(.*?)<!-- {nombre}-FIN -->", texto, re.S)
    return re.findall(r"^- `([^`]+)`", m.group(1), re.M) if m else []


class TestInstalarMd(unittest.TestCase):
    """La lista de archivos de INSTALAR.md (para deshacer la instalación) coincide con el paquete."""

    def setUp(self):
        self.texto = (REPO / "INSTALAR.md").read_text(encoding="utf-8")
        self.nuevos = _lista(self.texto, "ARCHIVOS-NUEVOS")
        self.sustituidos = _lista(self.texto, "ARCHIVOS-SUSTITUIDOS")
        overlay = REPO / "overlay"
        self.archivos = sorted(f.relative_to(overlay).as_posix() for f in overlay.rglob("*")
                               if f.is_file() and f.name != ".DS_Store")

    def _cubierto(self, archivo: str, entradas: list[str]) -> bool:
        return any(archivo == e or (e.endswith("/") and archivo.startswith(e)) for e in entradas)

    def test_cada_archivo_esta_en_la_lista(self):
        self.assertTrue(self.nuevos and self.sustituidos)
        sueltos = [a for a in self.archivos if not self._cubierto(a, self.nuevos + self.sustituidos)]
        self.assertEqual(sueltos, [])

    def test_sustituidos_son_los_originales(self):
        originales = json.loads((REPO / "tools/originales.json").read_text(encoding="utf-8"))
        self.assertEqual(sorted(self.sustituidos), sorted(originales))

    def test_numero_de_misiones(self):
        misiones = json.loads((REPO / "fuente/misiones_cap7.json").read_text(encoding="utf-8"))["misiones"]
        self.assertIn(f"{len(misiones)} misiones nuevas", self.texto)

    def test_pasos_para_windows(self):
        """Patricio prueba en un PC con Windows: debe poder instalarlo sin Python ni rutas de Mac."""
        self.assertIn("Windows", self.texto)
        self.assertIn("Abrir carpeta", self.texto.split("## 2.")[0])

    def test_no_sobra_ninguna_entrada(self):
        for e in self.nuevos + self.sustituidos:
            self.assertTrue(any(self._cubierto(a, [e]) for a in self.archivos), e)
        for s in self.sustituidos:
            self.assertFalse(self._cubierto(s, self.nuevos), f"{s} no es nuevo")


if __name__ == "__main__":
    unittest.main()

import re
import unittest

from rutas import INSTANCIA, REPO
from visibilidad import capitulos_visibles, leer_capitulos


def _capitulo(nombre, *misiones, id_=None):
    return {nombre: {"id": id_ or f"C_{nombre}", "quests": [dict(m) for m in misiones]}}


class TestRegla(unittest.TestCase):
    """La regla de FTB Quests 1802.3.15 (Quest.isVisible y Chapter.isVisible, leídas del jar del pack)."""

    def test_sin_dependencias_se_ve(self):
        self.assertEqual(capitulos_visibles(_capitulo("a", {"id": "1"}), set()), ["a"])

    def test_con_hide_se_ve_solo_con_las_dependencias_completas(self):
        caps = {**_capitulo("a", {"id": "1", "hide": "true", "dependencies": ["9"]}),
                **_capitulo("b", {"id": "9", "hide": "true", "dependencies": ["8"]})}
        self.assertEqual(capitulos_visibles(caps, set()), [])
        self.assertEqual(capitulos_visibles(caps, {"9"}), ["a"])

    def test_sin_hide_se_ve_si_alguna_dependencia_se_ve(self):
        caps = {**_capitulo("a", {"id": "1", "dependencies": ["2"]}),
                **_capitulo("b", {"id": "2", "hide": "true", "dependencies": ["3"]}),
                **_capitulo("c", {"id": "3", "hide": "true", "dependencies": ["4"]})}
        # Completar la dependencia no basta: tiene que verse
        self.assertEqual(capitulos_visibles(caps, {"2"}), [])
        self.assertEqual(capitulos_visibles(caps, {"3"}), ["a", "b"])

    def test_dependencia_desconocida_no_cuenta_como_completa(self):
        caps = _capitulo("a", {"id": "1", "hide": "true", "dependencies": ["NO_EXISTE"]})
        self.assertEqual(capitulos_visibles(caps, set()), [])


@unittest.skipUnless((INSTANCIA / "config/ftbquests/quests/chapters").is_dir(),
                     "hace falta la instancia original para leer los capítulos del pack")
class TestDesbloqueoDeInstalarMd(unittest.TestCase):
    """Los comandos de INSTALAR.md para ver el capítulo 7 sin jugar los anteriores funcionan de verdad."""

    def setUp(self):
        self.capitulos = leer_capitulos(INSTANCIA / "config/ftbquests/quests/chapters",
                                        REPO / "overlay/config/ftbquests/quests/chapters")

    def test_el_modelo_coincide_con_la_partida_del_19_12(self):
        """Visto en la partida: con solo la misión final del capítulo 6 completa, el 7 seguía oculto."""
        self.assertEqual(capitulos_visibles(self.capitulos, {"0938969824F4D4CB"}),
                         ["assorted_goals", "read_the_questbook", "the_trophy_room"])

    def test_comandos_de_instalar_md_muestran_el_capitulo_7(self):
        texto = (REPO / "INSTALAR.md").read_text(encoding="utf-8")
        ids = set(re.findall(r"/ftbquests change_progress @s complete ([0-9A-F]{16})", texto))
        self.assertTrue(ids)
        self.assertIn("7", capitulos_visibles(self.capitulos, ids))


if __name__ == "__main__":
    unittest.main()

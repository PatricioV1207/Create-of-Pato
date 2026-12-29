import unittest

from rutas import INSTANCIA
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
class TestCapitulosDelPack(unittest.TestCase):
    """La regla da lo mismo que se vio en una partida con los capítulos del pack."""

    def setUp(self):
        self.capitulos = leer_capitulos(INSTANCIA / "config/ftbquests/quests/chapters")

    def test_el_modelo_coincide_con_la_partida_del_19_12(self):
        """Visto en la partida: completar solo la misión final del capítulo 6 no hace salir más capítulos."""
        self.assertEqual(capitulos_visibles(self.capitulos, {"0938969824F4D4CB"}),
                         ["assorted_goals", "read_the_questbook", "the_trophy_room"])


if __name__ == "__main__":
    unittest.main()

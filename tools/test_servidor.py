import struct
import unittest

from servidor import errores_astralplus, errores_nuevos, lineas_error, paquete_rcon, resumenes


class TestServidor(unittest.TestCase):
    def test_resumenes(self):
        texto = ("[10:00:00] [INFO] [ASTRALPLUS-TEST] PASS x\n"
                 "[10:00:01] [INFO] [ASTRALPLUS-TEST] RESUMEN pass=6 fail=0\n"
                 "[10:05:00] [INFO] [ASTRALPLUS-TEST] RESUMEN pass=5 fail=1\n")
        self.assertEqual(resumenes(texto), [(6, 0), (5, 1)])

    def test_lineas_error_normaliza_hora_y_direcciones(self):
        texto = ("[10:00:00] [ERR  ] Error en receta Foo@1a2b3c\n"
                 "[10:00:01] [INFO] todo bien\n")
        self.assertEqual(lineas_error(texto), {"[ERR  ] Error en receta Foo@X"})

    def test_errores_nuevos_ignora_linea_base(self):
        base = {"[ERR  ] viejo"}
        actuales = {"[ERR  ] viejo", "[ERR  ] nuevo"}
        self.assertEqual(errores_nuevos(actuales, base), ["[ERR  ] nuevo"])

    def test_errores_astralplus(self):
        texto = ("[10:00:00] [Server thread/ERROR]: Fallo en astralplus:condensador\n"
                 "[10:00:01] [Server thread/INFO]: astralplus cargado\n"
                 "[10:00:02] [Server thread/ERROR]: otro mod\n")
        self.assertEqual(len(errores_astralplus(texto)), 1)

    def test_paquete_rcon(self):
        p = paquete_rcon(7, 2, "reload")
        longitud, ident, tipo = struct.unpack("<iii", p[:12])
        self.assertEqual((longitud, ident, tipo), (len(p) - 4, 7, 2))
        self.assertEqual(p[12:], b"reload\x00\x00")


class TestJarServidor(unittest.TestCase):
    def test_jar_servidor_acepta_server_jar(self):
        import tempfile
        from pathlib import Path
        from servidor import _jar_servidor
        with tempfile.TemporaryDirectory() as t:
            (Path(t) / "server.jar").write_bytes(b"")
            self.assertEqual(_jar_servidor(Path(t)).name, "server.jar")


if __name__ == "__main__":
    unittest.main()

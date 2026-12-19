import unittest
from pathlib import PurePosixPath, PureWindowsPath

from rutas import calcular


class TestRutas(unittest.TestCase):
    def test_mac_igual_que_siempre(self):
        r = calcular("posix", PurePosixPath("/Users/patricio"), {}, existe=lambda p: True)
        self.assertEqual(r["INSTANCIA"], PurePosixPath("/Users/patricio/Documents/curseforge/minecraft/Instances/Create_ Astral"))
        self.assertEqual(r["PRUEBAS_INSTANCIA"],
                         PurePosixPath("/Users/patricio/Documents/curseforge/minecraft/Instances/Create Astral PRUEBAS"))
        self.assertEqual(r["MINECRAFT_JAR"],
                         PurePosixPath("/Users/patricio/Documents/curseforge/minecraft/Install/versions/1.18.2/1.18.2.jar"))
        self.assertEqual(r["JAVA17"], "/Library/Java/JavaVirtualMachines/temurin-17.jdk/Contents/Home/bin/java")

    def test_windows_usa_la_carpeta_de_curseforge_de_windows(self):
        r = calcular("nt", PureWindowsPath("C:/Users/Pato"), {}, existe=lambda p: False)
        self.assertEqual(r["INSTANCIA"], PureWindowsPath("C:/Users/Pato/curseforge/minecraft/Instances/Create_ Astral"))
        self.assertEqual(r["PRUEBAS_INSTANCIA"],
                         PureWindowsPath("C:/Users/Pato/curseforge/minecraft/Instances/Create Astral PRUEBAS"))
        self.assertEqual(r["MINECRAFT_JAR"],
                         PureWindowsPath("C:/Users/Pato/curseforge/minecraft/Install/versions/1.18.2/1.18.2.jar"))

    def test_perfil_llamado_create_astral_sin_guion_bajo(self):
        """En el Windows de Patricio, CurseForge llamó al perfil «Create Astral», no «Create_ Astral»."""
        perfil = PureWindowsPath("C:/Users/Pato/curseforge/minecraft/Instances/Create Astral")
        r = calcular("nt", PureWindowsPath("C:/Users/Pato"), {}, existe=lambda p: p == perfil)
        self.assertEqual(r["INSTANCIA"], perfil)
        self.assertEqual(r["PRUEBAS_INSTANCIA"],
                         PureWindowsPath("C:/Users/Pato/curseforge/minecraft/Instances/Create Astral PRUEBAS"))

    def test_windows_usa_un_jdk_17_de_temurin(self):
        """El Java de CurseForge es un JRE sin compilador: no puede leer RevisarJs.java (probado el 19-12-2026)."""
        home = PureWindowsPath("C:/Users/Pato")
        adoptium = home / "AppData/Local/Programs/Eclipse Adoptium"
        jdk = adoptium / "jdk-17.0.16.8-hotspot/bin/java.exe"
        listar = lambda c: ["jdk-21.0.5.11-hotspot", "jdk-17.0.16.8-hotspot"] if c == adoptium else []
        r = calcular("nt", home, {}, existe=lambda p: True, listar=listar)
        self.assertEqual(r["JAVA17"], str(jdk))

    def test_windows_no_usa_el_jre_de_curseforge(self):
        jre = PureWindowsPath("C:/Users/Pato/curseforge/minecraft/Install/java/java-runtime-gamma/bin/java.exe")
        r = calcular("nt", PureWindowsPath("C:/Users/Pato"), {}, existe=lambda p: p == jre, listar=lambda c: [])
        self.assertEqual(r["JAVA17"], "java")

    def test_sin_java_conocido_usa_el_del_sistema(self):
        r = calcular("nt", PureWindowsPath("C:/Users/Pato"), {}, existe=lambda p: False)
        self.assertEqual(r["JAVA17"], "java")

    def test_variables_de_entorno_mandan(self):
        env = {"ASTRALPLUS_CURSEFORGE": "D:/Juegos/curseforge/minecraft", "ASTRALPLUS_JAVA17": "D:/java/bin/java.exe"}
        r = calcular("nt", PureWindowsPath("C:/Users/Pato"), env, existe=lambda p: True)
        self.assertEqual(r["INSTANCIA"], PureWindowsPath("D:/Juegos/curseforge/minecraft/Instances/Create_ Astral"))
        self.assertEqual(r["JAVA17"], "D:/java/bin/java.exe")
        env = {"ASTRALPLUS_INSTANCIA": "E:/Astral"}
        self.assertEqual(calcular("nt", PureWindowsPath("C:/Users/Pato"), env, existe=lambda p: True)["INSTANCIA"],
                         PureWindowsPath("E:/Astral"))


if __name__ == "__main__":
    unittest.main()

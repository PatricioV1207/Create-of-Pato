"""Rutas fijas del proyecto. Se pueden cambiar con variables de entorno."""
import os
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
INSTANCIA = Path(os.environ.get(
    "ASTRALPLUS_INSTANCIA",
    "/Users/patricio/Documents/curseforge/minecraft/Instances/Create_ Astral"))
PRUEBAS = Path(os.environ.get(
    "ASTRALPLUS_PRUEBAS", "/Users/patricio/Documents/curseforge/minecraft/pruebas"))
SERVIDOR = PRUEBAS / "servidor"
JAVA17 = "/Library/Java/JavaVirtualMachines/temurin-17.jdk/Contents/Home/bin/java"
PRUEBAS_INSTANCIA = Path(os.environ.get(
    "ASTRALPLUS_PRUEBAS_INSTANCIA",
    "/Users/patricio/Documents/curseforge/minecraft/Instances/Create Astral PRUEBAS"))

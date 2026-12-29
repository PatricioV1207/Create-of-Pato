# Create of Pato

Expansión **no oficial** de [Create: Astral 2.1.5b](https://www.curseforge.com/minecraft/modpacks/create-astral) (Fabric, Minecraft 1.18.2), hecha para jugar entre amigos. El pack original termina en el capítulo 6; aquí se añaden capítulos nuevos. Todo el mérito del pack original es de Laskyyy_ y el equipo de Astral.

## En qué estado está

Se está haciendo un capítulo 7 nuevo desde cero, **«Wakanda por siempre»**. **El capítulo aún no se puede jugar entero**, pero ya hay una versión de prueba con lo que está hecho:

- El **Guardián**, el jefe del capítulo, con su palacio, y otros 12 enemigos.
- La mena de minerales impuros y el **Taladro Subatómico**, la única herramienta que la aprovecha.
- La **Refinería de Vibranium**, una máquina de 38 piezas con tres mejoras.
- El **Vibranium**, que se despierta repitiendo 100 veces la misma secuencia: amatista, golpe de prensa y cubo de agua. Si no se termina a tiempo, explota.
- El **Vibranium Suit**, el nivel siguiente al Jet Suit.

Faltan, entre otras cosas, la entrada a Wakanda, que la mena salga sola en el mundo y las misiones.

> Los capítulos anteriores, «El planeta velado» (versión 0.6) y «El Varadero», se descartaron y ya no forman parte del proyecto. No instales la 0.6: no se va a continuar.

## Descargar

**[Descargar la versión 0.7.2, de prueba](https://github.com/PatricioV1207/Create-of-Pato/raw/capitulo-7/descargas/create-astral-plus-0.7.2.zip)** (unos 2 MB)

Se instala en una **copia** del perfil Create: Astral 2.1.5b, como explica [INSTALAR.md](INSTALAR.md), que también cuenta qué se puede probar. No la pongas en el servidor.

## Si algo falla

Cuéntalo en la pestaña **Issues** de este repositorio, con lo que estabas haciendo y, si puedes, el archivo `logs/latest.log` de tu perfil.

## Para quien quiera trabajar en el proyecto

- `mod_jefe/`: el mod del Guardián y los enemigos. `mod_traje/`: el del Vibranium Suit. `mod_refineria/`: el de la Refinería. `mod_wakanda/`: el de la mena y el taladro.
- `overlay/`: los archivos que se instalan. `dev/`: la autoprueba, solo para la copia de pruebas.
- `fuente/`: los datos de los que salen los crafteos del traje.
- `tools/`: las herramientas y las pruebas (`py -m unittest discover tools` en Windows, `python3 -m unittest discover tools` en Mac o Linux).
- `descargas/`: el zip para los jugadores, que se crea con `tools/empaquetar.py`.

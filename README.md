# Create: Astral Plus

Expansión **no oficial** de [Create: Astral 2.1.5b](https://www.curseforge.com/minecraft/modpacks/create-astral) (Fabric, Minecraft 1.18.2), hecha para jugar entre amigos. El pack original termina en el capítulo 6; aquí se añaden capítulos nuevos con la misma lógica y una dificultad creciente. Todo el mérito del pack original es de Laskyyy_ y el equipo de Astral.

## Qué trae la versión 0.6: capítulo 7, «El planeta velado»

- **Venus** como planeta jugable, al que se entra por un portal de Piedra Velada.
- El metal **Calvar**, su mena y sus recetas.
- Máquinas nuevas: condensador y fraccionador atmosférico, caldera y turbina de vapor, reactor de fusión y forja de plasma.
- Torres pygro con guardias y botín propios, y un jefe que se invoca con un ritual.
- **61 misiones** nuevas en español y en inglés (5 de ellas opcionales).
- Un mod pequeño, `astralplus-rei`, que enseña las recetas de las máquinas nuevas en REI (la lista de objetos y recetas: tecla R o U sobre un objeto).

## Cómo instalarlo (jugadores)

Necesitas la app de **CurseForge** con el modpack **Create: Astral 2.1.5b** ya instalado.

1. **Descarga el capítulo.** En esta página de GitHub, a la derecha, entra en **Releases** y descarga el archivo `create-astral-plus-cap7-<versión>.zip` de la última versión. No descargues «Source code»: eso es el código del proyecto, no el paquete para jugar.
2. **Haz una copia de tu perfil.** En CurseForge, clic derecho (o menú «⋯») sobre el perfil *Create Astral* → **«Clone as...»** («Copiar perfil» si tu app está en español). Ponle un nombre, por ejemplo `Create Astral Plus`. Así tu perfil normal queda intacto.
3. **Abre la carpeta de la copia.** Clic derecho sobre la copia → **«Open Folder»** («Abrir carpeta»).
4. **Descomprime el zip ahí.** En Windows: clic derecho en el zip → **«Extraer todo…»** → «Examinar…» y elige la carpeta que abrió CurseForge. Si pregunta, elige **«Reemplazar los archivos en el destino»**.
   - Las carpetas `kubejs`, `config` y `mods` del zip tienen que quedar **directamente** dentro de la carpeta del perfil, junto a las que ya hay, y no dentro de una subcarpeta con el nombre del zip.
5. **Juega con la copia.** El capítulo 7 aparece en el libro de misiones cuando terminas el capítulo 6.

### Para probarlo sin jugar los capítulos anteriores

Crea un mundo nuevo en creativo con trucos activados y escribe en el chat estos dos comandos:

```
/ftbquests change_progress @s complete 69669C2A3E16E328
/ftbquests change_progress @s complete 0938969824F4D4CB
```

El segundo completa la misión final del capítulo 6, que abre el capítulo 7. El primero hace falta para que el libro muestre el camino hasta él.

## En un servidor

El servidor y **todos** los jugadores tienen que tener la misma versión instalada; si no, el juego no deja entrar. Antes de instalarlo en un servidor que ya existe, haz una copia de seguridad del mundo y sigue los pasos de [INSTALAR.md](INSTALAR.md): explica cómo preparar el mundo (Venus cambia), cómo instalarlo y cómo deshacerlo.

## Si algo falla

Cuéntalo en la pestaña **Issues** de este repositorio, con lo que estabas haciendo y, si puedes, el archivo `logs/latest.log` de tu perfil.

## Para quien quiera trabajar en el proyecto

- `overlay/`: los archivos que se instalan (scripts de KubeJS, misiones, texturas, el mod de REI ya compilado).
- `fuente/`: las fuentes de las misiones, las texturas y las escenas de Ponder; `tools/` las convierte en los archivos de `overlay/`.
- `mod/`: el código Java del mod de REI.
- `tools/`: las herramientas y las pruebas (`py -m unittest discover tools` en Windows, `python3 -m unittest discover tools` en Mac o Linux).
- `docs/`: el diseño y las decisiones de cada capítulo.

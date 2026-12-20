# Create: Astral Plus — Capítulo 7: «El planeta velado»

Este paquete añade el capítulo 7 a Create: Astral 2.1.5b. Casi todo son scripts de KubeJS (el mod que el pack ya usa para cambiar recetas y crear objetos), datos y misiones de FTB Quests (el mod del libro de misiones). Solo añade un mod pequeño, `astralplus-rei`, que enseña en REI (la lista de objetos y recetas) las recetas de las máquinas nuevas.

Qué trae:

- Venus como planeta jugable, al que se entra por un portal de **Piedra Velada**.
- El metal **Calvar**, su mena en Venus y todas sus recetas.
- Máquinas nuevas: Condensador y Fraccionador Atmosférico, Caldera de vapor, Turbina de vapor de Calvar, Reactor de Fusión y Forja de Plasma, cada una con su aspecto.
- Sus recetas se ven en REI como las demás (tecla R o U sobre un objeto), con sus casillas, tanques y energía.
- Venus con bichos propios: las torres pygro traen pygros brutos y moglers zombificados, y sus cofres, botín de Venus. En las tierras baldías de Venus salen también moglers zombificados y cubos de magma.
- Un jefe, el **Guardián Shimmer Blaze**, que se invoca con un ritual en un altar.
- 61 misiones nuevas en inglés y en español (5 de ellas opcionales), y una caja de botín.

> **Importante:** el servidor y **todos** los jugadores tienen que tener el mismo paquete instalado. Si no, el juego no deja entrar al servidor, porque los objetos nuevos no coinciden.

> **Venus cambia.** Hasta ahora, la «órbita» del Viejo Mundo llevaba a la órbita de Venus. Con el capítulo 7, el Viejo Mundo tiene una órbita nueva, Venus pasa a **464 °C** y solo se entra por el portal. Lo que alguien haya construido o guardado en la órbita de Venus o en Venus **se queda allí y no se podrá recoger con facilidad**.

---

## 1. Probarlo en solitario (antes de tocar el servidor)

Así lo ves tú sin arriesgar nada del servidor de tus amigos.

1. **Haz una copia de tu perfil en CurseForge.** En la app de CurseForge, abre el menú «⋯» del perfil *Create: Astral* y elige **«Copiar perfil»**. Llámala `Create Astral PRUEBAS`.
   - No uses tu perfil normal: después no podrías entrar al servidor de tus amigos hasta que ellos también lo instalen.
2. **Instala el capítulo en la copia.** Hay dos formas; elige una.
   - **Solo con el zip (Windows o Mac, sin instalar nada más).** En CurseForge, menú «⋯» de la copia → **«Abrir carpeta»**. Descomprime ahí `create-astral-plus-cap7-<versión>.zip` y acepta reemplazar los archivos.
     - En **Windows**: clic derecho en el zip → **«Extraer todo…»** → «Examinar…» y elige la carpeta que abrió CurseForge (no la que propone Windows). Si pregunta, elige **«Reemplazar los archivos en el destino»**.
     - Comprueba que las carpetas `kubejs`, `config` y `mods` del zip quedaron **directamente** dentro de la carpeta del perfil, y no dentro de una subcarpeta con el nombre del zip. La carpeta `mods` del zip solo trae `astralplus-rei-1.0.0.jar`, que se junta con los mods que ya tienes.
   - **Con las herramientas del proyecto (añade la autoprueba).** Hace falta Python 3. Desde la carpeta del proyecto, en una terminal:

     ```bash
     python3 tools/instalar.py --destino "<carpeta de la copia>" --dev
     ```

     - En **Windows** el comando empieza por `py` en vez de `python3`, y la carpeta suele ser `C:\Users\<tu usuario>\curseforge\minecraft\Instances\Create Astral PRUEBAS`.
     - En **Mac** suele ser `/Users/<tu usuario>/Documents/curseforge/minecraft/Instances/Create Astral PRUEBAS`.
     - La opción `--dev` añade una **autoprueba**: unos scripts que, al abrir el mundo, comprueban solos que existen todos los objetos, recetas y misiones nuevas.
3. **Abre la copia y crea un mundo nuevo** en creativo, con trucos activados.
4. Si instalaste con `--dev`, al entrar la autoprueba escribe en el registro `logs/kubejs/server.txt` una línea `RESUMEN pass=… fail=…`. Para leerla sin buscar el archivo:

   ```bash
   python3 tools/revisar_partida.py
   ```

   Si dice `fail=0`, todo lo que se puede comprobar automáticamente está bien.
5. Escribe `/reload` en el chat (recarga los scripts sin cerrar el juego) y vuelve a ejecutar `revisar_partida.py`. Debe seguir en `fail=0`.
6. **Mira el menú del cohete.** Con un cohete de nivel 4, Venus **no** debe aparecer como destino. Míralo al entrar y otra vez después de `/reload`. No hace falta construir el cohete: `/planetgui @s 4` abre el mismo menú, como si fueras en uno de nivel 4. En «Dimension» deben salir Earth, Mars y Mercury, sin Venus. Ciérralo con Esc y no pulses los botones de viajar, porque te llevarían allí.
7. Para ver el capítulo en el libro de misiones sin jugar los 6 anteriores, usa el modo edición de FTB Quests o escribe estos dos comandos:

   ```
   /ftbquests change_progress @s complete 69669C2A3E16E328
   /ftbquests change_progress @s complete 0938969824F4D4CB
   ```

   El segundo completa la misión final del capítulo 6, la que abre el capítulo 7. El primero hace falta porque FTB Quests solo muestra un capítulo si se ve alguna misión que lleve hasta él, y la cadena empieza en «Un cohete para romper la barrera entre realidades» (capítulo «5) Subatómico»). Con solo el segundo comando, el capítulo 7 sigue oculto (visto en la partida de prueba del 19-12-2026).

8. **Si puedes, prueba también con una copia del mundo del servidor.** Pide a quien lleve el servidor la carpeta del mundo, cópiala dentro de `saves/` de la copia del perfil y ábrela en solitario. Así se ve cómo queda un mundo que ya existía antes del capítulo 7.

---

## 2. Instalar en el servidor

Hazlo con calma y en este orden.

1. **Avisa a todos unos días antes.** Que saquen sus cosas de Venus y de la órbita de Venus (la antigua «órbita» del Viejo Mundo), que salgan de allí y que no tengan la cama en ninguno de los dos sitios.
2. **Sácalos del servidor y apágalo.**
3. **Haz una copia de seguridad del mundo.** Copia la carpeta del mundo (normalmente `world/`) a otro sitio. Si algo sale mal, se vuelve a esa copia.
4. **Revisa el mundo con la herramienta del proyecto:**

   ```bash
   python3 tools/revisar_mundo.py "<ruta a la carpeta del mundo del servidor>"
   ```

   - Si dice que **alguien está en Venus o en su órbita**, esa persona tiene que salir **antes** de instalar. En Venus moriría por el calor.
   - Si dice que **alguien tiene la cama en Venus o en su órbita**, hay que cambiarla. Un operador puede usar `/spawnpoint <jugador>` en un sitio seguro del Overworld. Si no, ese jugador reaparecería a 464 °C una y otra vez.
   - Si avisa de que **la órbita de Venus tiene zonas construidas**, confirma que nadie dejó nada importante allí.
   - Si dice que hay **zonas de Venus ya generadas**, no pasa nada grave: en esas zonas no saldrá mena de Calvar, porque la mena solo aparece en terreno nuevo. Lo mismo pasa con las torres pygro: las que ya existían conservan sus guardias, y sus cofres sin abrir siguen dando el botín de antes. Basta con explorar más lejos.
   - La herramienta termina con error (código 1) mientras quede alguien en Venus, en su órbita o con la cama allí.
5. **Descomprime el zip** `create-astral-plus-cap7-<versión>.zip` **sobre la carpeta del servidor**, aceptando reemplazar los archivos. Las carpetas `kubejs/`, `config/` y `mods/` del zip caen encima de las del servidor. El mod de REI no hace nada en el servidor: es solo para los jugadores, y Fabric lo salta.
   - No copies `INSTALAR.md` si no quieres; no hace nada en el servidor.
6. **Arranca el servidor** y mira el registro `logs/kubejs/server.txt`. No debe haber líneas de error que mencionen `astralplus`. Si las hay, apágalo, vuelve a la copia de seguridad y avísame con esas líneas.

## 3. Instalar en cada jugador

Cada amigo hace lo mismo en **su** perfil de CurseForge:

1. En CurseForge, menú «⋯» del perfil → **«Abrir carpeta»**.
2. Descomprime el mismo zip encima de esa carpeta, aceptando reemplazar. En Windows, sigue la nota del apartado 1, paso 2.
3. Abre el juego y entra al servidor.

## 4. Cómo deshacerlo

El paquete hace dos cosas: **añade** archivos nuevos y **sustituye** 3 archivos del pack (los de la lista del apartado 6). Para deshacerlo hay que hacer las dos cosas al revés. **No basta con borrar lo que trajo el zip**: si borras los 3 sustituidos, el pack se rompe (sin la órbita del Viejo Mundo, sin el conducto del portal de la Luna y sin la limpieza de planetas).

**En el servidor:**

1. Apágalo.
2. Restaura la copia de seguridad del mundo.
3. Borra los archivos y carpetas **nuevos** del apartado 6.
4. Recupera los 3 archivos **sustituidos** del server pack original, `Create-Astral-Server-v2.1.5b.zip`: están en las mismas rutas dentro del zip. También vale reinstalar el server pack entero encima.

**En cada jugador:** lo más seguro es **borrar el perfil y volver a instalar el pack** desde CurseForge. «Reparar» puede no borrar los scripts nuevos, y si quedan, el juego no deja entrar al servidor restaurado. Si prefieres no reinstalar, borra los archivos nuevos y recupera los 3 sustituidos, igual que en el servidor.

> Si se desinstala después de jugar el capítulo, los objetos y bloques nuevos **desaparecen** del mundo. Por eso la copia de seguridad es obligatoria.

## 5. Avisos

- Este paquete está hecho para **Create: Astral 2.1.5b**. Si el pack sale en una versión nueva (se habla de una 2.2), hay que rehacer el paquete sobre esa versión antes de instalarlo. `python3 tools/validar.py` avisa si los 3 archivos sustituidos han cambiado en el pack.
- Los textos de las misiones van en un archivo de idioma propio (`astralplus_misiones`). Los archivos de idioma del pack no se tocan.

## 6. Lista de archivos

Rutas dentro de la carpeta del servidor o del perfil. Una ruta que acaba en `/` es una carpeta entera.

**Nuevos** (se borran para deshacer la instalación):

<!-- ARCHIVOS-NUEVOS-INICIO -->
- `config/ftbquests/quests/chapters/7.snbt`
- `config/ftbquests/quests/reward_tables/chapter_7.snbt`
- `kubejs/assets/astralplus/`
- `kubejs/assets/astralplus_misiones/`
- `kubejs/assets/astralplus_ponder/`
- `kubejs/client_scripts/astralplus/`
- `kubejs/data/ad_astra/planet_data/planets/venus.json`
- `kubejs/data/ad_astra/structures/venus_tower.nbt`
- `kubejs/data/astralplus/`
- `kubejs/data/astralportals/portals/venusportal.json`
- `kubejs/server_scripts/astralplus/`
- `kubejs/startup_scripts/astralplus/`
- `kubejs/startup_scripts/registry/astralplus/`
- `mods/astralplus-rei-1.0.0.jar`
<!-- ARCHIVOS-NUEVOS-FIN -->

**Sustituidos** (se recuperan del server pack original para deshacer la instalación):

<!-- ARCHIVOS-SUSTITUIDOS-INICIO -->
- `kubejs/data/ad_astra/planet_data/planets/the_nether.json`
- `kubejs/server_scripts/misc/interaction.js`
- `kubejs/startup_scripts/misc/planet_destroyer.js`
<!-- ARCHIVOS-SUSTITUIDOS-FIN -->

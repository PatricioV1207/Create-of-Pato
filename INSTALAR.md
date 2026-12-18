# Create: Astral Plus — Capítulo 7: «El planeta velado»

Este paquete añade el capítulo 7 a Create: Astral 2.1.5b. No añade mods: son scripts de KubeJS (el mod que el pack ya usa para cambiar recetas y crear objetos), datos y misiones de FTB Quests (el mod del libro de misiones).

Qué trae:

- Venus como planeta jugable, al que se entra por un portal de **Piedra Velada**.
- El metal **Calvar**, su mena en Venus y todas sus recetas.
- Máquinas nuevas: Condensador y Fraccionador Atmosférico, Caldera y Turbina de vapor, Reactor de Fusión y Forja de Plasma.
- Un jefe, el **Guardián Shimmer Blaze**, que se invoca con un ritual en un altar.
- 77 misiones nuevas en inglés y en español, y una caja de botín.

> **Importante:** el servidor y **todos** los jugadores tienen que tener el mismo paquete instalado. Si no, el juego no deja entrar al servidor, porque los objetos nuevos no coinciden.

---

## 1. Probarlo en solitario (antes de tocar el servidor)

Así lo ves tú sin arriesgar nada del servidor de tus amigos.

1. **Haz una copia de tu perfil en CurseForge.** En la app de CurseForge, abre el menú «⋯» del perfil *Create: Astral* y elige **«Copiar perfil»**. Llámala `Create Astral PRUEBAS`.
   - No uses tu perfil normal: después no podrías entrar al servidor de tus amigos hasta que ellos también lo instalen.
2. **Instala el capítulo en la copia.** Desde la carpeta del proyecto, en una terminal:

   ```bash
   python3 tools/instalar.py --destino "/Users/patricio/Documents/curseforge/minecraft/Instances/Create Astral PRUEBAS" --dev
   ```

   La opción `--dev` añade además una **autoprueba**: unos scripts que, al abrir el mundo, comprueban solos que existen todos los objetos, recetas y misiones nuevas.
3. **Abre la copia y crea un mundo nuevo** en creativo, con trucos activados.
4. Al entrar, la autoprueba escribe en el registro `logs/kubejs/server.txt` una línea `RESUMEN pass=… fail=…`. Para leerla sin buscar el archivo:

   ```bash
   python3 tools/revisar_partida.py
   ```

   Si dice `fail=0`, todo lo que se puede comprobar automáticamente está bien.
5. Para ver el capítulo en el libro de misiones sin jugar los 6 anteriores, usa el modo edición de FTB Quests o completa la misión final del capítulo 6 con el comando:

   ```
   /ftbquests change_progress @s complete 0938969824F4D4CB
   ```

---

## 2. Instalar en el servidor

Hazlo con calma y en este orden.

1. **Avisa a todos y sácalos del servidor.** Luego apágalo.
2. **Haz una copia de seguridad del mundo.** Copia la carpeta del mundo (normalmente `world/`) a otro sitio. Si algo sale mal, se vuelve a esa copia.
3. **Revisa el mundo con la herramienta del proyecto:**

   ```bash
   python3 tools/revisar_mundo.py "<ruta a la carpeta del mundo del servidor>"
   ```

   - Si dice que **alguien está en Venus**, esa persona tiene que salir de Venus **antes** de instalar. Con el capítulo 7, Venus pasa a estar a **464 °C** y moriría al entrar.
   - Si dice que hay **zonas de Venus ya generadas**, no pasa nada grave: en esas zonas no saldrá mena de Calvar, porque la mena solo aparece en terreno nuevo. Basta con explorar más lejos.
4. **Descomprime el zip** `create-astral-plus-cap7-<versión>.zip` **sobre la carpeta del servidor**, aceptando reemplazar los archivos. Las carpetas `kubejs/` y `config/` del zip caen encima de las del servidor.
   - No copies `INSTALAR.md` si no quieres; no hace nada en el servidor.
5. **Arranca el servidor** y mira el registro `logs/kubejs/server.txt`. No debe haber líneas de error que mencionen `astralplus`. Si las hay, apágalo, vuelve a la copia de seguridad y avísame con esas líneas.

## 3. Instalar en cada jugador

Cada amigo hace lo mismo en **su** perfil de CurseForge:

1. En CurseForge, menú «⋯» del perfil → **«Abrir carpeta»**.
2. Descomprime el mismo zip encima de esa carpeta, aceptando reemplazar.
3. Abre el juego y entra al servidor.

## 4. Cómo deshacerlo

- **Servidor:** apágalo, restaura la copia de seguridad del mundo y vuelve a instalar el server pack original (o borra los archivos que trajo el zip).
- **Jugadores:** en CurseForge, «Reparar» o reinstalar el perfil deja el pack como venía.

> Si se desinstala después de jugar el capítulo, los objetos y bloques nuevos **desaparecen** del mundo. Por eso la copia de seguridad del paso 2 es obligatoria.

## 5. Avisos

- Este paquete está hecho para **Create: Astral 2.1.5b**. Si el pack sale en una versión nueva (se habla de una 2.2), hay que rehacer el paquete sobre esa versión antes de instalarlo.
- El paquete reemplaza 5 archivos del pack original: los dos archivos de idioma de `createastral`, `planet_destroyer.js`, `interaction.js` y los datos del Nether de Ad Astra. Son copias del original con nuestros cambios.

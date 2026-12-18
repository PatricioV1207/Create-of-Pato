> Copia del diseño aprobado el 18-12-2026.

# Capítulo 7 «Bajo las nubes ácidas» — diseño detallado

Este es el diseño para construir el capítulo 7. Se basa en la propuesta general de la primera pestaña y en las decisiones del grupo del 18 de diciembre de 2026.

## Resumen

El capítulo 7 lleva al jugador a Venus por un portal desde Mercurio. Allí consigue Calvar, el metal del planeta, y monta la primera central de fusión del pack. El plasma que produce es el combustible nuevo (5000 °C) y abre una tanda de recetas por encima del Hellfire. El capítulo se cierra con el Núcleo de Salto, una receta gigante que cuesta unas 2 veces el cohete de nivel 4.

| Pieza del molde del pack | En el capítulo 7 |
|---|---|
| Mundo nuevo | Venus (`ad_astra:venus`, la dimensión ya existe) |
| Metal propio | Calvar, con fluido `kubejs:molten_calvar` que solo funde con plasma |
| Piedra automatizable | Stone Growth Chamber con piedra de Venus; al triturar el adoquín sale un 4 % de Calvar en bruto |
| Calor o energía nueva | Vapor (caldera y turbina) y después fusión, que da plasma a 5000 °C |
| Circuito nuevo | Procesador de Calvar |
| Multiestructuras nuevas | Condensador Atmosférico, Reactor de Fusión y Forja de Plasma |
| Agente que se gasta | Catalizador Ácido |
| Material estrella | Lingote Hiperbárico, hecho desde el Subatomic Ingot |
| Pieza estrella [Frágil] | Propulsor de Plasma, hecho desde el Radiant Thruster |
| Jefe | Shimmer Blaze, invocado con un ritual |
| Cierre | Núcleo de Salto, receta de 9×9 |
| Tamaño | 77 misiones, con textos en inglés y español |

## Recorrido del capítulo

[Diagrama del recorrido: 1 La señal → 2 Llegada a Venus → 3 Calvar temprano → (4 Química del cielo, 5 Vapor, 9 El guardián). 4 y 5 → 6 Fusión → 7 Fundir con plasma y 8 Circuitos. 8 y 9 → 10 Forja de Plasma (+ Subatomic Ingot) → 11 Propulsor de Plasma (+ Radiant Thruster) → 12 Núcleo de Salto (+ Astral Singularity).]

Las etapas 4 y 5 dan lo que necesita el reactor: combustible y energía para arrancar. El jefe (etapa 9) se puede hacer en cualquier momento después del Calvar, pero su botín hace falta para la Forja. Tres piezas de capítulos anteriores entran al final, como en el resto del pack.

## El mundo: Venus

Venus ya existe en el pack, pero hoy funciona como la «órbita» del Viejo Mundo: está a −270 °C, tiene gravedad baja y caer al vacío te manda al Nether. Hay que devolverle su papel de planeta antes de abrir el capítulo.

**Arreglo previo de la órbita**

- `kubejs/data/ad_astra/planet_data/planets/the_nether.json` cambia `orbit_world` de `ad_astra:venus` a una dimensión vacía nueva, `astralplus:old_world_orbit` (copia de `venus_orbit.json`).
- `kubejs/startup_scripts/misc/planet_destroyer.js` deja de borrar Venus de la lista de planetas de Ad Astra. Ad Astra saca de esa lista la temperatura y la gravedad de cada mundo; sin Venus en ella, el planeta se quedaría a 20 °C.
- Archivo nuevo `kubejs/data/ad_astra/planet_data/planets/venus.json`, con `rocket_tier: 99`. Ningún cohete llega a ese nivel, así que Venus debería seguir fuera del menú del cohete. Se comprueba en las pruebas; el plan B está en «Riesgos».
- Con eso Venus vuelve a sus datos de planeta: 464 °C, sin oxígeno y con lluvia ácida.
- También desaparece el acceso escondido que hay hoy con el cohete de nivel 4 (Proxima Centauri → «???» → Órbita).

**Cómo se llega**

- Portal desde Mercurio, archivo `kubejs/data/astralportals/portals/venusportal.json`: marco de Piedra Velada (`astralplus:veiled_stone`), se enciende con el `createastral:astral_conduit`, destino `ad_astra:venus`, vuelta a `ad_astra:mercury`.
- Cada portal del pack necesita un bloque de marco distinto; la Piedra Velada es nueva, así que no choca.
- La Piedra Velada se añade a la lista `conduitBlocks` de `kubejs/server_scripts/misc/interaction.js`, para que el conduit se desgaste como en los otros portales.

**Sobrevivir**

- A 464 °C solo aguantan el traje espacial de netherite y el Jet Suit (toleran hasta 500 °C).
- La lluvia ácida daña a quien esté al descubierto; las fábricas necesitan techo.
- Venus es `ultrawarm`: no se pueden colocar fuentes de agua. El agua llega por tuberías y tanques, y eso es parte del reto.

**Biomas, estructuras y mobs** (todo ya existe en Ad Astra)

- Biomas: `ad_astra:venus_wastelands` y `ad_astra:infernal_venus_barrens`. Ojo: el segundo también sale en Marte, y el capítulo 4 ya pide visitarlo. Por eso las misiones de bioma usan solo el primero.
- Estructuras: torres Pygro (`ad_astra:pygro_tower`). La estructura `venus_bullet` apunta a un archivo que no existe y sale vacía: no se usa.
- Mobs: mogler, sulfur creeper (suelta polvo de azufre) y zombified pygro.

**Menas**

| Mena | Estado | Dónde |
|---|---|---|
| Mena de Calvar (`astralplus:venus_calvar_ore`) | Nueva | Sobre `#ad_astra:venus_ore_replaceables`, alturas −64 a 48, unas 6 vetas por chunk de tamaño 6 (se ajusta en pruebas) |
| Calorite, diamante y carbón de Venus | Ya existen | Generación de serie de Ad Astra |
| Bloque de oro en bruto | Ya existe | El pack ya cambió el oro de Venus por bloques de oro en bruto |

- Las recetas de triturado de las menas de Venus están comentadas en `crushing.js`; se añaden de nuevo en un archivo propio.
- La mena de Calvar solo aparece en chunks nuevos. Como nadie ha estado en Venus, no es un problema.

**Piedra automatizable**

- La Stone Growth Chamber ya fabrica `ad_astra:venus_cobblestone`, pero hoy ese adoquín no sirve para nada.
- Receta nueva de triturado: adoquín de Venus → Calvar en bruto al 4 %, basalto al 20 %, arena de Venus al 20 % y polvo de azufre al 8 %.

## Objetos, bloques y fluidos

El capítulo añade 14 objetos y bloques propios en el espacio de nombres `astralplus`, y 2 fluidos. Todo se registra con KubeJS; los fluidos llevan el prefijo `kubejs:` como el resto de metales fundidos del pack.

| ID | Tipo | Nombre | Para qué sirve |
|---|---|---|---|
| `astralplus:veiled_stone` | Bloque | Piedra Velada | Marco del portal a Venus |
| `astralplus:venus_calvar_ore` | Bloque | Mena de Calvar | Fuente de Calvar en Venus |
| `astralplus:raw_calvar` | Objeto | Calvar en bruto | Se refina por dos rutas |
| `kubejs:molten_calvar` | Fluido | Calvar fundido | Ruta eficiente, solo con plasma |
| `kubejs:venusian_atmosphere` | Gas | Atmósfera venusiana | Sale del Condensador Atmosférico |
| `astralplus:calvar_pin` | Objeto | Pin de Calvar | Pieza del Procesador de Calvar |
| `astralplus:calvar_processor` | Objeto | Procesador de Calvar | Circuito nuevo |
| `astralplus:incomplete_calvar_processor` | Objeto de transición | Procesador sin terminar | Paso intermedio del ensamblado |
| `astralplus:acid_catalyst` | Objeto | Catalizador Ácido | Agente que gasta la Forja de Plasma |
| `astralplus:helium3_cell` | Objeto | Celda de Helio-3 | Pieza del Núcleo de Salto |
| `astralplus:igneous_offering` | Objeto | Ofrenda Ígnea | Activa el ritual del jefe |
| `astralplus:shimmer_altar` | Bloque | Altar de Shimmer | Donde se hace el ritual |
| `astralplus:shimmer_blaze_core` | Objeto | Núcleo de Shimmer Blaze | Botín del jefe; pieza de la Forja |
| `astralplus:hyperbaric_ingot` | Objeto | Lingote Hiperbárico | Material estrella del capítulo |
| `astralplus:plasma_thruster` | Objeto [Frágil] | Propulsor de Plasma | Pieza estrella |
| `astralplus:jump_core` | Objeto | Núcleo de Salto | Cierre del capítulo |
| `kubejs:plasma_fluid` | Fluido (ya existe) | Plasma | Combustible de 5000 °C; hoy nada lo usa |

**Lo que se reutiliza sin crear nada:**

- Calvar de Astral Generators: `calvar_ingot`, `calvar_nugget`, `calvar_dust`, `calvar_plate`, `calvar_rod`, `calvar_block` y `calvar_casing`. Hoy no tienen receta.
- Bloques de Astral Generators para las estructuras: `high_magnetic_coil`, `matrix_casing`, `boiler_casing`, `firebox_casing`, `steam_turbine_casing` y `steam_turbine_vent`.
- Fluidos de Tech Reborn: `sulfuric_acid`, `deuterium`, `tritium`, `helium3`, `lithium` y `nitrogen`.
- `techreborn:fusion_coil`, cuya receta original está quitada: se le da una receta nueva.

**El Propulsor de Plasma frágil.** Los objetos frágiles del pack están programados en Java y KubeJS no puede crear más. Este se hace con un script que, una vez por segundo, revisa el inventario de cada jugador. Si lo encuentra, lo cambia por sus piezas rotas y lanza partículas, igual que los originales. Se mueve con cintas, brazos mecánicos y tuberías.

## Máquinas

Todas las máquinas nuevas son de Custom Machinery, con archivos en `kubejs/data/astralplus/machines/`. Las de Astral Generators que hay en `kubejs/data/astralgenerators/machines/` están rotas (usan bloques que no existen) y no se tocan: se hacen versiones nuevas con bloques que sí existen.

| Máquina | Estructura | Qué pide | Qué produce |
|---|---|---|---|
| Condensador Atmosférico (`astralplus:atmospheric_condenser`) | Torre de 3×3×4 de Calvar Casing con rejillas | Estar en Venus y ver el cielo, 512 FE/t | 250 mB de atmósfera venusiana cada 100 ticks |
| Fraccionador Atmosférico (`astralplus:atmospheric_fractionator`) | Un solo bloque, con 1 depósito de entrada, 3 de salida y 1 ranura de salida | 1 B de atmósfera venusiana, 256 FE/t | 500 mB de ácido sulfúrico, 250 mB de nitrógeno, 200 mB de deuterio y 1 polvo de azufre |
| Gas Mixer (ya existe, hoy sin misión) | La del pack | 1 celda de litio de Tech Reborn + 500 mB de deuterio, con rotación | 1 B de tritio y la celda vacía |
| Caldera de vapor (`astralplus:steam_boiler`) | Boiler Casing y Firebox Casing de Astral Generators | Agua por tubería + combustible sólido o Hellfire | Vapor (`astralgenerators:steam`) |
| Turbina de vapor (`astralplus:steam_turbine`) | Steam Turbine Casing y Vent | Vapor | Energía (FE) |
| Reactor de Fusión (`astralplus:fusion_reactor`) | Anillo de 11×11 y 3 capas: Calvar Casing, High Magnetic Coil, Matrix Casing y Fusion Coil | 1 B de deuterio + 1 B de tritio + 1 000 000 FE para arrancar | 1 B de plasma + 250 mB de helio-3 + 4 000 000 FE, en 400 ticks |
| Forja de Plasma (`astralplus:plasma_forge`) | Bloque de 5×5×5 de Calvar Casing con bobinas; el controlador lleva el Núcleo de Shimmer Blaze | Plasma + energía + las piezas de cada receta | Lingote Hiperbárico |

**Escalera de energía.** El vapor es el paso intermedio: da la energía para arrancar el primer reactor. Después el reactor produce más energía de la que gasta y se alimenta solo.

**Comprobado en el código de los mods:**

- Custom Machinery 0.8.9 tiene requisito de dimensión: el Condensador solo funciona en Venus.
- La Destilería del pack tiene un solo depósito de salida y solo acepta agua, petróleo y mercurio. Por eso la atmósfera se separa en una máquina nueva, el Fraccionador, en vez de cambiar la Destilería.
- El Gas Mixer tiene un solo depósito de entrada. Por eso el litio entra en celda, por una de sus 3 ranuras de objetos.

## Cadena de recetas

Las recetas siguen el orden en que el jugador las encuentra. Las cantidades son el punto de partida; el probador las ajusta. Unidades de fluido: 1 B = 1 cubo = 1000 mB.

| Producto | Máquina | Entradas | Notas |
|---|---|---|---|
| Piedra Velada | Sequenced Assembly, 3 vueltas | `createastral:mercurian_stone`; cada vuelta: 1 Ultramatter, 111 mB de Calorite fundido, prensa | Hacen falta 10 para un marco |
| Calvar en bruto | Triturar mena o adoquín de Venus | Mena: 1 Calvar en bruto +25 %; adoquín: 4 % |  |
| Lingote de Calvar, ruta temprana | Industrial Blast Furnace de Tech Reborn | 1 Calvar en bruto + 1 polvo de azufre; 256 FE/t, 600 ticks, calor 2500 | 1 lingote por cada bruto |
| Plasma como combustible | Fundición de Tinkers | 12 mB de plasma cada 150 ticks | Temperatura 5000 °C |
| Calvar fundido, ruta eficiente | Fundición con plasma | 1 Calvar en bruto da 12 pepitas de Calvar fundido; funde a 4500 °C | Rinde un 33 % más que la ruta temprana y no gasta energía |
| Placa, varilla y bloque de Calvar | Prensa, Rolling Mill y Casting Basin | Como el resto de metales del pack |  |
| Calvar Casing | Aplicar objeto | 1 placa de Calvar sobre un `techreborn:advanced_machine_frame` | Base de todas las estructuras |
| Fusion Coil | Ensamblador mecánico 3×3 | 4 placas de Calvar, 4 High Magnetic Coil, 1 Data Storage Chip | Receta nueva; la original está quitada |
| Tritio | Gas Mixer | 1 celda de litio + 500 mB de deuterio | 1 B de tritio y la celda vacía. El litio sale del Industrial Electrolyzer, como en el capítulo 5 |
| Plasma y helio-3 | Reactor de Fusión | 1 B de deuterio + 1 B de tritio | 1 B de plasma + 250 mB de helio-3 |
| Catalizador Ácido | Mezcladora sobrecalentada, 1000 ticks | 1 Separation Agent + 1 B de ácido sulfúrico + 1 polvo de Calvar | Da 2 |
| Pin de Calvar | Rolling Mill | 1 pepita de Calvar | Da 1 |
| Procesador de Calvar | Sequenced Assembly, 12 vueltas | Data Storage Chip; cada vuelta: 2 pines de Calvar, 25 mB de helio-3, prensa | 24 pines y 300 mB de helio-3 por procesador |
| Ofrenda Ígnea | Mesa de crafteo | 4 Shimmer Blaze Rods, 4 lingotes de Calvar, 1 Ultramatter | Una por invocación |
| Altar de Shimmer | Mesa de crafteo | 4 ladrillos cincelados de Venus, 4 bloques de Calvar, 1 estrella del Nether | Se coloca en Venus |
| Núcleo de Shimmer Blaze | Botín del jefe | 1 por victoria |  |
| Controlador de la Forja de Plasma | Ensamblador mecánico 5×5 | 8 Calvar Casing, 4 Procesadores de Calvar, 4 High Magnetic Coil, 1 Núcleo de Shimmer Blaze |  |
| Lingote Hiperbárico | Forja de Plasma, 200 ticks | 2 Subatomic Ingots + 4 lingotes de Calvar + 1 Catalizador Ácido + 500 mB de plasma + 50 000 FE | La muñeca rusa: sale del material estrella del capítulo 5 |
| Propulsor de Plasma [Frágil] | Sequenced Assembly, 5 vueltas | Radiant Thruster; cada vuelta: 1 Lingote Hiperbárico, 1 Procesador de Calvar, 500 mB de plasma, 1 placa de Calvar, prensa | La muñeca rusa: sale de la pieza estrella del capítulo 5 |
| Celda de Helio-3 | Spout (llenado) | 1 celda vacía de Tech Reborn + 1 B de helio-3 |  |
| Núcleo de Salto | Ensamblador mecánico 9×9 | 1 Astral Singularity (centro), 6 Propulsores de Plasma, 12 Lingotes Hiperbáricos, 8 Celdas de Helio-3, 4 Procesadores de Calvar, 16 bloques de Calvar, 20 Calvar Casing | 67 de las 81 casillas |

**Rutas dobles, como en el pack.** El Calvar tiene una ruta temprana (alto horno) y otra mejor (fundición con plasma). La segunda es el premio por montar la fusión.

## Dificultad

El Núcleo de Salto pide unas 2 veces las piezas caras del cohete de nivel 4, como se decidió. Las piezas viejas pesan algo menos porque entran tres recursos nuevos: Calvar, plasma y helio-3.

| Pieza (contando todo su árbol) | Cohete de nivel 4 | Núcleo de Salto | Proporción |
|---|---|---|---|
| Subatomic Ingot | 55 | 108 | 2,0× |
| Data Storage Chip | 85 | 172 | 2,0× |
| Radiant Thruster | 6 | 6 | 1,0× |
| Motor de Calorite | 11 | 6 | 0,5× |
| Shimmer Amplifier | 22 | 12 | 0,5× |
| Lingote Hiperbárico | — | 42 | nuevo |
| Procesador de Calvar | — | 34 | nuevo |
| Lingotes de Calvar (aprox.) | — | 450 | nuevo |
| Plasma | — | 36 B | nuevo |
| Helio-3 | — | 18 B | nuevo |

**Lo que eso supone en fábricas:**

- Unos 340 Calvar en bruto con la ruta de plasma, es decir, unos 8 500 adoquines de Venus triturados, o minería.
- Unos 73 ciclos del Reactor de Fusión, para cubrir el plasma y el helio-3.
- Unos 110 B de deuterio, que salen de unos 550 B de atmósfera venusiana. Con un solo Condensador son unas 3 horas; con 6, unos 30 minutos. Obliga a montar varios.
- Unos 73 B de litio para el tritio, en celdas.
- Las 6 Radiant Thrusters siguen haciendo falta: el jugador vuelve a usar toda la cadena del capítulo 5.

## Misiones

El capítulo tiene 77 misiones en 12 etapas. Va en el archivo `config/ftbquests/quests/chapters/7.snbt`, con `order_index: 8`, y su primera misión depende de la final del capítulo 6 (`0938969824F4D4CB`, la Astral Singularity).

| Etapa | Misiones | Qué piden | Hito y recompensa |
|---|---|---|---|
| 1. La señal (Mercurio) | 6: La señal · Descifrar la señal · Traje para el infierno · Piedra Velada · Diez piedras · El velo se abre | Tener la Singularity, traje de netherite o Jet Suit, 10 Piedras Veladas, encender el portal | Entrada en pentágono; 500 XP |
| 2. Llegada a Venus | 8: Bajo las nubes ácidas · Viajero de Venus · Lluvia que quema · Sin agua · Torres Pygro · Fauna venusiana · Menas de Venus · Mena de Calvar | Entrar en Venus, visitar las Tierras Baldías de Venus, encontrar una torre Pygro, matar moglers y sulfur creepers, 16 Calvar en bruto | Caja de botín del capítulo 7 |
| 3. Calvar temprano | 7: Alto horno al límite · Lingote de Calvar · Placas y varillas · Calvar Casing · Piedra de Venus infinita · Triturar Venus · Bloque de Calvar | Lingotes, placas, 16 Calvar Casing, la Stone Growth Chamber de Venus | Hexágono en el Calvar Casing |
| 4. Química del cielo | 8: Condensador Atmosférico · El cielo embotellado · Fraccionar las nubes · Ácido sulfúrico · Deuterio · Gas Mixer · Tritio · Catalizador Ácido | Construir el Condensador, cubos o celdas de cada fluido, el primer Gas Mixer del pack | Hexágono en el Catalizador |
| 5. Vapor | 6: Caldera · Turbina · Agua sin fuentes · Primera corriente · Banco de baterías · Vapor en serie | Las dos estructuras y energía almacenada | Cuadrado de submeta |
| 6. Fusión | 9: Fusion Coil · Bobinas magnéticas · Matrix Casing · El anillo · Controlador · Encendido · Plasma · Helio-3 · Energía de sobra | Piezas del anillo, el reactor montado, plasma y helio-3 | Hexágono grande en el Plasma; 1000 XP |
| 7. Fundir con plasma | 6: Combustible de estrella · Calvar fundido · La ruta buena · 64 lingotes · Bloques en masa · Automatizar el Calvar | Usar plasma en la fundición y producir Calvar en serie | Caja de botín |
| 8. Circuitos | 5: Pines de Calvar · Procesador de Calvar · 16 procesadores · Celda de Helio-3 · Ocho celdas | El circuito nuevo y su automatización | Hexágono en el Procesador |
| 9. El guardián | 6: Ofrenda Ígnea · Altar de Shimmer · El ritual · Shimmer Blaze · Núcleo de Shimmer Blaze · Lo que guardaba | Fabricar la ofrenda y el altar, matar al jefe | Engranaje del jefe; 128 Experience Nuggets |
| 10. Forja de Plasma | 7: Controlador de la Forja · La estructura · Lingote Hiperbárico · Catalizador en serie · 16 lingotes · 42 lingotes · Automatizar la Forja | La máquina y el material estrella en cantidad | Hexágono en el Lingote Hiperbárico |
| 11. Propulsor de Plasma | 5: Otra vez el capítulo 5 · Seis Radiant Thrusters · Propulsor de Plasma · No lo toques · Seis propulsores | Rehacer 6 Radiant Thrusters y convertirlos | Hexágono en el Propulsor |
| 12. Cierre | 4: Corazón de la señal · Núcleo de Salto · Rumbo al Cinturón · Epílogo | Fabricar el Núcleo de Salto | Engranaje de salida, tamaño 5; 1500 XP y caja de botín. De aquí colgará el capítulo 8 |

**Reglas para escribirlas, sacadas de los capítulos 5 y 6:**

- Formas: entrada en pentágono, hitos en hexágono, submetas en cuadrado, jefe y salida en engranaje. El resto, círculos.
- Tareas: casi todas de objeto. También hay de dimensión, bioma, estructura, matar y marca de verificación. El pack nunca usa tareas de fluido, así que los fluidos se piden en cubo o en celda.
- Recompensas: unas 2 de cada 3 misiones no dan nada; los hitos dan XP, objetos o la caja de botín.
- Caja de botín nueva: `reward_tables/chapter_7.snbt`, con objetos del capítulo. El capítulo 6 no tiene caja propia.
- Textos: claves `ftbquests.chapter.7.questsN.*` en `en_us.json` y `es_es.json`, con descripciones de unos 200 caracteres. Hay historia en primera persona en 2 o 3 misiones (la entrada, el jefe y el epílogo); el resto son instrucciones.
- IDs: 16 caracteres hexadecimales, generados con un script que comprueba que no chocan con los 2866 que ya existen.

## Archivos

Casi todo va en archivos nuevos con `astralplus` en la ruta. Así se distinguen del pack original y es más fácil juntar los cambios si sale la versión oficial 2.2. Solo se tocan 5 archivos del pack. Todas las rutas son relativas a la carpeta de la instancia.

**Archivos del pack que cambian:**

| Archivo | Cambio |
|---|---|
| `kubejs/data/ad_astra/planet_data/planets/the_nether.json` | `orbit_world` pasa a `astralplus:old_world_orbit` |
| `kubejs/startup_scripts/misc/planet_destroyer.js` | Deja de borrar Venus; sigue borrando el clon de Glacio |
| `kubejs/server_scripts/misc/interaction.js` | Añadir `astralplus:veiled_stone` a `conduitBlocks` |
| `kubejs/assets/createastral/lang/en_us.json` y `es_es.json` | Bloque nuevo de claves `ftbquests.chapter.7.*` y de la caja de botín, tras el bloque del capítulo 5 |

**Archivos nuevos:**

| Ruta | Contenido |
|---|---|
| `kubejs/startup_scripts/registry/astralplus/items.js`, `blocks.js`, `fluids.js` | Registro de los objetos, bloques y fluidos |
| `kubejs/startup_scripts/astralplus/worldgen.js` | Mena de Calvar en Venus |
| `kubejs/startup_scripts/astralplus/tooltips.js` | Aviso de objeto frágil en el Propulsor de Plasma |
| `kubejs/server_scripts/astralplus/recipes/*.js` | Recetas por máquina: ensamblado, mezcla, fundición, triturado, alto horno, llenado y máquinas |
| `kubejs/server_scripts/astralplus/fragile.js` | Rotura del Propulsor de Plasma en el inventario |
| `kubejs/server_scripts/astralplus/ritual.js` | Altar + Ofrenda → aparece el jefe; botín del Núcleo |
| `kubejs/data/astralplus/machines/*.json` | Las 6 máquinas nuevas |
| `kubejs/data/ad_astra/planet_data/planets/venus.json` | Datos de planeta de Venus, con `rocket_tier: 99` |
| `kubejs/data/astralplus/dimension/old_world_orbit.json` y `dimension_type/old_world_orbit.json` | La órbita nueva del Viejo Mundo |
| `kubejs/data/astralportals/portals/venusportal.json` | Portal Mercurio → Venus |
| `kubejs/assets/astralplus/textures/`, `models/` y `lang/` | Texturas de 16×16, modelos y nombres en inglés y español |
| `config/ftbquests/quests/chapters/7.snbt` | Las 77 misiones |
| `config/ftbquests/quests/reward_tables/chapter_7.snbt` | La caja de botín |

**Formato:** los `.snbt` y los archivos de idioma usan saltos de línea de Windows (CRLF). Los `.snbt` van con tabuladores y los JSON con 2 espacios, como los originales.

**Reparto:** la carpeta `kubejs/` y `config/ftbquests/` tienen que ser idénticas en el servidor y en el PC de cada amigo. Se reparte como una versión nueva del perfil de CurseForge.

## Pruebas y riesgos

Nada se sube al servidor hasta que el capítulo funcione entero en una copia de la instancia y del mundo.

**Orden de pruebas:**

1. Copia de seguridad del mundo del servidor y de la instancia completa.
2. Arrancar la copia y revisar los registros de KubeJS (`logs/kubejs/startup.txt` y `server.txt`): cero errores.
3. En creativo: comprobar en REI cada receta nueva, que cada máquina se forma y que el portal funciona en los dos sentidos.
4. En Venus: que haga 464 °C, que llueva ácido, que aparezca la mena de Calvar y que el agua no se pueda colocar.
5. Recorrer la cadena completa una vez en creativo, hasta el Núcleo de Salto.
6. El probador juega el capítulo en supervivencia y ajusta cantidades y tiempos.
7. Revisar los textos en inglés y en español dentro del libro.
8. Subir al servidor y repartir el perfil a todos a la vez.

| Riesgo | Qué pasa si falla | Plan B |
|---|---|---|
| Venus aparece en el menú del cohete aunque tenga nivel 99 | Se podría llegar sin pasar por el portal | Un script que cancela el viaje en cohete a Venus |
| El Shimmer Blaze es débil o falla como jefe | El jefe no supone un reto | Invocarlo con más vida, o en oleadas de 3 |
| El calor del alto horno de Tech Reborn no llega a 2500 | La ruta temprana de Calvar no funciona | Bajar el calor pedido |
| High Magnetic Coil o Matrix Casing no tienen receta | No se puede montar el reactor | Añadirles receta propia |
| El script de objetos frágiles da lag | Tirones con muchos jugadores | Revisar una vez cada 2 segundos |
| Sale la versión oficial 2.2 | Choques en los 5 archivos tocados | La lista de la sección «Archivos» dice qué juntar |

**Progreso de los jugadores:** el capítulo nuevo solo añade misiones y no cambia IDs existentes, así que el progreso de los capítulos 1 a 6 no se pierde.

## Revisión técnica

Un revisor independiente leyó este diseño y comprobó en la instancia los IDs y archivos que cita. Encontró 4 fallos, ya corregidos arriba:

1. **Venus se quedaba a 20 °C.** El pack borra Venus de la lista de planetas, y de esa lista sale la temperatura. Ahora se deja de borrar y se le pone un nivel de cohete inalcanzable.
2. **La Destilería no podía separar la atmósfera.** Tiene una sola salida y solo acepta 3 fluidos. Ahora lo hace el Fraccionador Atmosférico, una máquina nueva.
3. **El Gas Mixer no aceptaba dos fluidos.** Ahora el litio entra en celda.
4. **Un bioma de Venus también está en Marte.** Las misiones de bioma usan solo el que es exclusivo de Venus.

También quedaron resueltas dos dudas: el ensamblador mecánico de Create acepta recetas de 9×9 (Create fija ese tamaño al arrancar), y Custom Machinery puede exigir que una máquina esté en un planeta concreto.

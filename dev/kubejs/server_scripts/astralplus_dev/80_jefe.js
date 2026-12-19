// Create: Astral Plus — capítulo 7 — autoprueba de la tarea 8: ritual y jefe
//
// El trozo de Venus se fija con forceload y se espera a que esté activo: en un trozo cargado sin
// jugador cerca, el jefe se crea pero no entra en la lista de entidades (visto el 2026-12-18).
(function jefeCheck() {
  const t = global.apTest;
  const VENUS = "ad_astra:venus";
  const X = 0.5;
  const Y = 200;
  const Z = 0.5;

  function jefesCerca(level) {
    let lista = [];
    level.getEntities().forEach((e) => {
      if (e.getTags().contains("astralplus_boss") && e.getDistance(X, Y, Z) < 16) lista.push(e);
    });
    return lista;
  }

  t.alCargar((servidor, intento) => {
    const ritual = global.astralplusRitual;
    const level = t.levelJS(VENUS);
    if (intento == 0) {
      t.check("jefe/receta/crafting/igneous_offering", t.recipe("astralplus:crafting/igneous_offering"));
      t.check("jefe/receta/crafting/shimmer_altar", t.recipe("astralplus:crafting/shimmer_altar"));
      t.check("jefe/invocar_definido", !!ritual && typeof ritual.invocar === "function");
      t.check("jefe/venus_cargado", level != null);
      if (!ritual || level == null) return;
      servidor.runCommandSilent(`execute in ${VENUS} run forceload add 0 0`);
      return t.OTRA_VEZ;
    }

    // Espera a que el trozo (0, 0) tenga sus entidades activas
    const $BlockPos = java("net.minecraft.core.BlockPos");
    if (!level.minecraftLevel.isPositionEntityTicking(new $BlockPos(0, Y, 0))) return t.OTRA_VEZ;

    // Quita jefes de vueltas anteriores (sin matarlos, para que no suelten el núcleo)
    jefesCerca(level).forEach((e) => e.minecraftEntity.discard());

    // Otra entidad en Venus antes que el jefe: con un const dentro del bucle, jefeCercano solo miraba la
    // primera entidad del mundo y no encontraba al jefe (visto en la partida de prueba del 2026-12-19).
    servidor.runCommandSilent(
      `execute in ${VENUS} run summon minecraft:armor_stand ${X + 4} ${Y} ${Z} {Tags:["astralplus_prueba"],NoGravity:1b}`
    );
    let otras = 0;
    level.getEntities().forEach((e) => {
      if (e.getTags().contains("astralplus_prueba")) otras++;
    });
    t.check("jefe/hay_otra_entidad", otras > 0, `otras=${otras}`);

    const jefe = ritual.invocar(level, X, Y, Z);
    t.check("jefe/aparece", jefe != null, `tras ${intento} ticks de espera, con otra entidad antes`);
    servidor.runCommandSilent(`execute in ${VENUS} run kill @e[tag=astralplus_prueba]`);
    if (jefe != null) {
      t.check("jefe/tipo", String(jefe.type) == "astraladditions:shimmer_blaze", jefe.type);
      t.check("jefe/vida_300", jefe.getMaxHealth() == 300 && jefe.getHealth() == 300, `${jefe.getHealth()}/${jefe.getMaxHealth()}`);
      t.check("jefe/etiqueta", jefe.getTags().contains("astralplus_boss"));
      t.check("jefe/uno_solo", jefesCerca(level).length == 1, `jefes=${jefesCerca(level).length}`);
      jefe.minecraftEntity.discard();
    }
    servidor.runCommandSilent(`execute in ${VENUS} run forceload remove 0 0`);
  });
})();

// Create: Astral Plus — capítulo 7 — autoprueba de la tarea 8: ritual y jefe
(function jefeCheck() {
  const t = global.apTest;
  t.alCargar(() => {
    t.check("jefe/receta/crafting/igneous_offering", t.recipe("astralplus:crafting/igneous_offering"));
    t.check("jefe/receta/crafting/shimmer_altar", t.recipe("astralplus:crafting/shimmer_altar"));

    const ritual = global.astralplusRitual;
    t.check("jefe/invocar_definido", !!ritual && typeof ritual.invocar === "function");
    const level = t.estado.servidor.getLevel("ad_astra:venus");
    t.check("jefe/venus_cargado", level != null);
    if (!ritual || level == null) return;

    // Carga el chunk (0, 0) de Venus para que el jefe aparezca en un sitio activo
    level.minecraftLevel.getChunk(0, 0);
    const jefe = ritual.invocar(level, 0.5, 200, 0.5);
    t.check("jefe/aparece", jefe != null);
    if (jefe == null) return;
    t.check("jefe/tipo", String(jefe.type) == "astraladditions:shimmer_blaze", jefe.type);
    t.check("jefe/vida_300", jefe.getMaxHealth() == 300 && jefe.getHealth() == 300, `${jefe.getHealth()}/${jefe.getMaxHealth()}`);
    t.check("jefe/etiqueta", jefe.getTags().contains("astralplus_boss"));
    // Lo quita sin matarlo, para que no suelte el núcleo
    jefe.minecraftEntity.discard();
  });
})();

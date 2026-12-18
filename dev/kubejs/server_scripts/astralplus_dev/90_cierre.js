// Create: Astral Plus — capítulo 7 — autoprueba de la tarea 9: Propulsor de Plasma y Núcleo de Salto
(function cierreCheck() {
  const t = global.apTest;
  t.alCargar(() => {
    t.check("cierre/receta/plasma_thruster", t.recipe("astralplus:sequenced_assembly/plasma_thruster"));
    t.check("cierre/receta/jump_core", t.recipe("astralplus:mechanical_crafting/jump_core"));
    const fragil = global.astralplusFragil;
    t.check("cierre/revisar_definido", !!fragil && typeof fragil.revisar === "function");
  });
})();

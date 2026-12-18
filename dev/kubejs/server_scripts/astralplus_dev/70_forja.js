// Create: Astral Plus — capítulo 7 — autoprueba de la tarea 7: procesador, helio-3 y Forja de Plasma
(function forjaCheck() {
  const t = global.apTest;
  const ids = [
    "sequenced_assembly/calvar_processor",
    "filling/helium3_cell",
    "mechanical_crafting/plasma_forge",
    "machine/hyperbaric_ingot",
  ];
  t.alCargar(() => {
    ids.forEach((id) => t.check(`forja/receta/${id}`, t.recipe(`astralplus:${id}`)));
  });
})();

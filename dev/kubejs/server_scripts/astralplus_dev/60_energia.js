// Create: Astral Plus — capítulo 7 — autoprueba de la tarea 6: vapor y fusión
(function energiaCheck() {
  const t = global.apTest;
  const ids = [
    "machine/steam_boiler_solid",
    "machine/steam_boiler_hellfire",
    "machine/steam_turbine",
    "machine/fusion_reactor",
    "crafting/boiler_casing",
    "crafting/firebox_casing",
    "crafting/steam_turbine_casing",
    "crafting/steam_turbine_vent",
    "mechanical_crafting/high_magnetic_coil",
    "mechanical_crafting/matrix_casing",
    "mechanical_crafting/fusion_coil",
    "mechanical_crafting/steam_boiler",
    "mechanical_crafting/steam_turbine",
    "mechanical_crafting/fusion_reactor",
  ];
  t.alCargar(() => {
    ids.forEach((id) => t.check(`energia/receta/${id}`, t.recipe(`astralplus:${id}`)));
  });
})();

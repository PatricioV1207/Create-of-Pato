// Create: Astral Plus — capítulo 7 — autoprueba de la tarea 5: química de Venus
(function quimicaCheck() {
  const t = global.apTest;
  const ids = [
    "machine/atmospheric_condenser",
    "machine/atmospheric_fractionator",
    "gas_mixer/tritium_s1",
    "gas_mixer/tritium_s256",
    "mixing/acid_catalyst",
    "mechanical_crafting/atmospheric_condenser",
    "mechanical_crafting/atmospheric_fractionator",
  ];
  t.alCargar(() => {
    ids.forEach((id) => t.check(`quimica/receta/${id}`, t.recipe(`astralplus:${id}`)));
  });
})();

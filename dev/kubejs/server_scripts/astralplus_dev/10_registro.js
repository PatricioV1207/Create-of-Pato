// Create: Astral Plus — capítulo 7 — autoprueba de la tarea 1: objetos, bloques y fluidos
(function registroCheck() {
  const t = global.apTest;
  const objetos = [
    "raw_calvar",
    "calvar_pin",
    "calvar_processor",
    "incomplete_calvar_processor",
    "acid_catalyst",
    "helium3_cell",
    "igneous_offering",
    "shimmer_blaze_core",
    "hyperbaric_ingot",
    "plasma_thruster",
    "jump_core",
    "incomplete_veiled_stone",
    "incomplete_plasma_thruster",
  ];
  const bloques = ["veiled_stone", "venus_calvar_ore", "shimmer_altar"];
  // Bloques que dan aspecto a cada máquina, apagada y encendida (19-12-2026)
  ["atmospheric_condenser", "atmospheric_fractionator", "fusion_reactor", "plasma_forge", "steam_boiler", "steam_turbine"]
    .forEach((m) => bloques.push(`${m}_dummy`, `${m}_dummy_on`));
  const fluidos = ["kubejs:molten_calvar", "kubejs:venusian_atmosphere"];
  t.alCargar(() => {
    objetos.forEach((id) => t.check(`registro/item/${id}`, t.item(`astralplus:${id}`)));
    bloques.forEach((id) => t.check(`registro/block/${id}`, t.block(`astralplus:${id}`) && t.item(`astralplus:${id}`)));
    fluidos.forEach((id) => t.check(`registro/fluid/${id}`, t.fluid(id)));
  });
})();

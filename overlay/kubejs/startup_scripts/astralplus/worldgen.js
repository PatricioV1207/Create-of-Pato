// Create: Astral Plus — capítulo 7 — mena de Calvar en Venus (solo aparece en chunks nuevos)
(function astralPlusWorldgen() {
  onEvent("worldgen.add", (event) => {
    event.addOre((ore) => {
      ore.id = "astralplus:venus_calvar_ore";
      ore.biomes = ["ad_astra:venus_wastelands", "ad_astra:infernal_venus_barrens"];
      ore.addTarget("#ad_astra:venus_ore_replaceables", "astralplus:venus_calvar_ore");
      ore.count(5, 7).squared().uniformHeight(-64, 48);
      ore.size(6);
    });
  });
})();

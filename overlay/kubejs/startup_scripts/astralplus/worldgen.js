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

    // Bichos que en Marte no salen (Patricio, 19-12-2026). Solo en las tierras baldías: el pack también usa los
    // páramos infernales de Venus en Marte. Los cubos de magma aguantan la lluvia ácida por etiquetas.js.
    event.addSpawn((spawn) => {
      spawn.category = "monster";
      spawn.entity = "ad_astra:zombified_mogler";
      spawn.weight = 80;
      spawn.minCount = 1;
      spawn.maxCount = 2;
      spawn.biomes = ["ad_astra:venus_wastelands"];
    });
    event.addSpawn((spawn) => {
      spawn.category = "monster";
      spawn.entity = "minecraft:magma_cube";
      spawn.weight = 50;
      spawn.minCount = 1;
      spawn.maxCount = 3;
      spawn.biomes = ["ad_astra:venus_wastelands"];
    });
  });
})();

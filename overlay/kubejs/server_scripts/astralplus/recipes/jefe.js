// Create: Astral Plus — capítulo 7 — recetas del ritual: Ofrenda Ígnea y Altar de Shimmer
(function astralPlusJefeRecipes() {
  onEvent("recipes", (event) => {
    event
      .shaped("astralplus:igneous_offering", ["RIR", "IUI", "RIR"], {
        R: "astraladditions:shimmer_blaze_rod",
        I: "astralgenerators:calvar_ingot",
        U: "createastral:ultramatter",
      })
      .id("astralplus:crafting/igneous_offering");
    event
      .shaped("astralplus:shimmer_altar", ["BCB", "CNC", "BCB"], {
        B: "ad_astra:chiseled_venus_stone_bricks",
        C: "astralgenerators:calvar_block",
        N: "minecraft:nether_star",
      })
      .id("astralplus:crafting/shimmer_altar");
  });
})();

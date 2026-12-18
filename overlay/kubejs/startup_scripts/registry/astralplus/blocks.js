// Create: Astral Plus — capítulo 7 «Bajo las nubes ácidas» — bloques nuevos
(function astralPlusBlockRegistry() {
  onEvent("block.registry", (event) => {
    event
      .create("astralplus:veiled_stone")
      .material("stone")
      .hardness(20)
      .tagBlock("minecraft:mineable/pickaxe")
      .displayName("Veiled Stone");
    event
      .create("astralplus:venus_calvar_ore")
      .material("stone")
      .hardness(6)
      .requiresTool(true)
      .tagBlock("minecraft:mineable/pickaxe")
      .tagBlock("minecraft:needs_diamond_tool")
      .displayName("Venus Calvar Ore");
    event
      .create("astralplus:shimmer_altar")
      .material("stone")
      .hardness(30)
      .tagBlock("minecraft:mineable/pickaxe")
      .displayName("Shimmer Altar");
  });
})();

// Create: Astral Plus — capítulo 7 «Bajo las nubes ácidas» — objetos nuevos
(function astralPlusItemRegistry() {
  onEvent("item.registry", (event) => {
    event.create("astralplus:raw_calvar").displayName("Raw Calvar");
    event.create("astralplus:calvar_pin").displayName("Calvar Pin");
    event.create("astralplus:calvar_processor").rarity("uncommon").displayName("Calvar Processor");
    event.create("astralplus:acid_catalyst").displayName("Acid Catalyst");
    event.create("astralplus:helium3_cell").maxStackSize(16).displayName("Helium-3 Tank");
    event.create("astralplus:igneous_offering").rarity("rare").displayName("Igneous Offering");
    event.create("astralplus:shimmer_blaze_core").rarity("epic").glow(true).displayName("Shimmer Blaze Core");
    event.create("astralplus:hyperbaric_ingot").rarity("rare").displayName("Hyperbaric Ingot");
    event.create("astralplus:plasma_thruster").rarity("epic").maxStackSize(1).displayName("Plasma Thruster");
    event.create("astralplus:jump_core").rarity("epic").glow(true).maxStackSize(1).displayName("Jump Core");

    // Objetos de transición de los ensamblados por secuencia de Create
    event
      .create("astralplus:incomplete_calvar_processor", "create:sequenced_assembly")
      .displayName("Incomplete Calvar Processor");
    event.create("astralplus:incomplete_veiled_stone", "create:sequenced_assembly").displayName("Incomplete Veiled Stone");
    event
      .create("astralplus:incomplete_plasma_thruster", "create:sequenced_assembly")
      .displayName("Incomplete Plasma Thruster");
  });
})();

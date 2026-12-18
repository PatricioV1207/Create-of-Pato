// Create: Astral Plus — capítulo 7 «Bajo las nubes ácidas» — fluidos nuevos
(function astralPlusFluidRegistry() {
  onEvent("fluid.registry", (event) => {
    // Mismo estilo que molten_calorite en registry/kubejs/fluid.js. Color: PRIMARY del Calvar en Astral Generators.
    event
      .create("molten_calvar")
      .thickTexture(0x536673)
      .bucketColor(0x536673)
      .stillTexture("tconstruct:block/fluid/molten/still")
      .flowingTexture("tconstruct:block/fluid/molten/flowing")
      .tag("tconstruct:tooltips/metal")
      .displayName("Molten Calvar");
    event.create("venusian_atmosphere").thinTexture(0xd9c27a).bucketColor(0xd9c27a).displayName("Venusian Atmosphere");
  });
})();

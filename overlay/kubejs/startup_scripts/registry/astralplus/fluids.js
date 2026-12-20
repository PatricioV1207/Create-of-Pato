// Create: Astral Plus — capítulo 7 «Bajo las nubes ácidas» — fluidos nuevos
(function astralPlusFluidRegistry() {
  onEvent("fluid.registry", (event) => {
    // Mismo estilo que molten_calorite en registry/kubejs/fluid.js. Color: el Calvar al rojo, lila; con el gris
    // azulado del Calvar frío (0x536673) se confundía con el compound mixture y el persulfato de sodio (19-12-2026).
    event
      .create("molten_calvar")
      .thickTexture(0xa199f2)
      .bucketColor(0xa199f2)
      .stillTexture("tconstruct:block/fluid/molten/still")
      .flowingTexture("tconstruct:block/fluid/molten/flowing")
      .tag("tconstruct:tooltips/metal")
      .displayName("Molten Calvar");
    // Verde azufre: el amarillo de Venus (0xd9c27a) era casi el del bioetanol y el de la cerveza del pack.
    // Con la textura del agua, que el juego siempre carga: las de KubeJS (thin_fluid_*) no entran en el atlas
    // de bloques en Fabric y salían como «textura que falta» (19-12-2026). Es gris y se tiñe con el color.
    event
      .create("venusian_atmosphere")
      .thinTexture(0x7a991f)
      .bucketColor(0x7a991f)
      .stillTexture("minecraft:block/water_still")
      .flowingTexture("minecraft:block/water_flow")
      .displayName("Venusian Atmosphere");
  });
})();

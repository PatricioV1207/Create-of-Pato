// Create: Astral Plus — capítulo 7 — etiquetas
(function astralPlusEtiquetas() {
  // La lluvia ácida de Venus daña a todo bicho que no esté en esta etiqueta. Los cubos de magma que ahora salen en
  // Venus (worldgen.js) viven en lava: la lluvia no debe matarlos. Se añade a la etiqueta sin tocar el archivo del pack.
  onEvent("tags.entity_types", (event) => {
    event.add("ad_astra:entities/fire_immune", ["minecraft:magma_cube"]);
  });
})();

// priority: 90
// Create: Astral Plus — capítulo 7 — ayudantes compartidos por las recetas.
// Va después de server-constants.js (priority 100) y antes de las recetas (priority 0).
(function astralPlusComun() {
  /**
   * Ensamblado por secuencia de Create con ID propio (el ayudante del pack no permite poner ID).
   * Cada paso es { tipo: "deploying", item } | { tipo: "filling", fluid, amount } | { tipo: "pressing" } | { tipo: "cutting" }.
   */
  function ensamblado(event, receta) {
    const t = receta.transitional;
    const pasos = receta.pasos.map((paso) => {
      if (paso.tipo == "deploying") return event.recipes.createDeploying(t, [t, paso.item]);
      if (paso.tipo == "filling") return event.recipes.createFilling(t, [t, { fluid: paso.fluid, amount: paso.amount }]);
      if (paso.tipo == "pressing") return event.recipes.createPressing(t, t);
      if (paso.tipo == "cutting") return event.recipes.createCutting(t, t);
      // Sin new Error(): el Rhino de KubeJS 1802 falla al crearlo y taparía este aviso.
      const aviso = `[astralplus] Paso de ensamblado desconocido: ${paso.tipo} (receta ${receta.id})`;
      console.error(aviso);
      throw aviso;
    });
    return event.recipes.create
      .sequenced_assembly(receta.outputs, receta.input, pasos)
      .transitionalItem(t)
      .loops(receta.loops)
      .id(receta.id);
  }

  global.astralplus = Object.freeze({ ensamblado: ensamblado });
})();

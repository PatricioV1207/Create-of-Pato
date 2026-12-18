// Create: Astral Plus — capítulo 7 — Piedra Velada, el marco del portal a Venus
(function astralPlusPortalRecipes() {
  const { mB } = global.fluids;

  onEvent("recipes", (event) => {
    global.astralplus.ensamblado(event, {
      id: "astralplus:sequenced_assembly/veiled_stone",
      input: "createastral:mercurian_stone",
      transitional: "astralplus:incomplete_veiled_stone",
      outputs: ["astralplus:veiled_stone"],
      loops: 3,
      pasos: [
        { tipo: "deploying", item: "createastral:ultramatter" },
        { tipo: "filling", fluid: "kubejs:molten_calorite", amount: 111 * mB },
        { tipo: "pressing" },
      ],
    });
  });
})();

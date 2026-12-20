// Create: Astral Plus — capítulo 7 — oculta en REI los bloques que solo dan aspecto a las máquinas, como hace el pack
// con los suyos (createastral:distillery_dummy en client_scripts/hide_from_rei.js)
(function astralPlusOcultar() {
  onEvent("rei.hide.items", (event) => {
    [
      "astralplus:atmospheric_condenser_dummy",
      "astralplus:atmospheric_condenser_dummy_on",
      "astralplus:atmospheric_fractionator_dummy",
      "astralplus:atmospheric_fractionator_dummy_on",
      "astralplus:fusion_reactor_dummy",
      "astralplus:fusion_reactor_dummy_on",
      "astralplus:plasma_forge_dummy",
      "astralplus:plasma_forge_dummy_on",
      "astralplus:steam_boiler_dummy",
      "astralplus:steam_boiler_dummy_on",
      "astralplus:steam_turbine_dummy",
      "astralplus:steam_turbine_dummy_on",
    ].forEach((id) => event.hide(id));
  });
})();

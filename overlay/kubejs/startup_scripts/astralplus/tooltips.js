// Create: Astral Plus — capítulo 7 — aviso de objeto frágil, igual que los Fragile del pack
(function astralPlusTooltips() {
  onEvent("item.tooltip", (event) => {
    event.addAdvanced("astralplus:plasma_thruster", (item, advanced, text) => {
      text.add(1, [Text.of(Component.translate("tooltip.astralplus.fragile")).red()]);
    });
  });
})();

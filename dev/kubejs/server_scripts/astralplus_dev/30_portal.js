// Create: Astral Plus — capítulo 7 — autoprueba de la tarea 3: portal a Venus
(function portalCheck() {
  const t = global.apTest;
  t.alCargar(() => {
    t.check("portal/receta_piedra_velada", t.recipe("astralplus:sequenced_assembly/veiled_stone"));
  });
})();

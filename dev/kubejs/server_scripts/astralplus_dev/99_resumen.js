// priority: -1000
// Create: Astral Plus — capítulo 7 — línea final de la autoprueba
(function resumen() {
  const t = global.apTest;
  t.alCargar(() => console.info(`[ASTRALPLUS-TEST] RESUMEN pass=${t.estado.pass} fail=${t.estado.fail}`));
})();

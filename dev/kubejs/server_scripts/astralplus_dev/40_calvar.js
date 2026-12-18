// Create: Astral Plus — capítulo 7 — autoprueba de la tarea 4: recetas del Calvar
(function calvarCheck() {
  const t = global.apTest;
  const ids = [
    "crushing/venus_calvar_ore",
    "crushing/venus_cobblestone",
    "crushing/venus_coal_ore",
    "crushing/venus_diamond_ore",
    "crushing/venus_calorite_ore",
    "blast_furnace/calvar_ingot",
    "melting_fuel/plasma",
    "melting/raw_calvar",
    "melting/calvar_ingot",
    "melting/calvar_nugget",
    "melting/calvar_block",
    "casting/calvar_ingot",
    "casting/calvar_nugget",
    "casting/calvar_block",
    "pressing/calvar_plate",
    "rolling/calvar_rod",
    "rolling/calvar_pin",
    "milling/calvar_dust",
    "crafting/calvar_block",
    "crafting/calvar_ingot_from_block",
    "crafting/calvar_ingot_from_nuggets",
    "crafting/calvar_nugget",
    "item_application/calvar_casing",
  ];
  t.alCargar(() => {
    ids.forEach((id) => t.check(`calvar/receta/${id}`, t.recipe(`astralplus:${id}`)));
    // Punto a vigilar 3: una sola receta por entrada
    [
      ["create:crushing", "ad_astra:venus_cobblestone"],
      ["tconstruct:melting", "astralplus:raw_calvar"],
      ["create:pressing", "astralgenerators:calvar_ingot"],
    ].forEach((fila) => {
      let [tipo, item] = fila;
      const n = t.contarRecetas(tipo, item);
      t.check(`calvar/una_receta/${tipo}/${item}`, n == 1, `recetas=${n}`);
    });
  });
})();

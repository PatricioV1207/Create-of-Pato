// Create: Astral Plus — capítulo 7 — autoprueba del propio banco de pruebas
(function harnessSelfcheck() {
  const t = global.apTest;
  t.alCargar(() => {
    t.check("banco/item_existente", t.item("ad_astra:calorite_ingot") === true);
    t.check("banco/item_inexistente", t.item("astralplus:no_existe") === false);
    t.check("banco/bloque_existente", t.block("ad_astra:venus_stone") === true);
    t.check("banco/bloque_inexistente", t.block("astralplus:no_existe") === false);
    t.check("banco/fluido_existente", t.fluid("kubejs:plasma_fluid") === true);
    t.check("banco/receta_existente", t.recipe("minecraft:crafting_table") === true);
    t.check("banco/receta_inexistente", t.recipe("astralplus:no_existe") === false);
    t.check("banco/nivel_venus", t.level("ad_astra:venus") !== null);
  });
  // Un bloque que pide repetirse: debe correr 3 veces, con intento 0, 1 y 2
  let vistos = [];
  t.alCargar((servidor, intento) => {
    vistos.push(intento);
    if (intento < 2) return t.OTRA_VEZ;
    t.check("banco/repetir", vistos.join(",") == "0,1,2", vistos.join(","));
  });
})();

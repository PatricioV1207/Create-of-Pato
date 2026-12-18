// Create: Astral Plus — capítulo 7 — Calvar: refinado, fundición y piezas.
// Dos rutas, como el resto del pack: alto horno (temprana) y fundición con plasma (eficiente).
(function astralPlusCalvarRecipes() {
  const { BUCKET, INGOT, NUGGET } = global.fluids;
  const BONUS_CRUSH_ORE = 0.75; // los mismos valores que create/crushing.js
  const BLOCK_CHANCE = 0.12;
  const AG = "astralgenerators";

  onEvent("recipes", (event) => {
    // ---------- Triturado ----------
    function triturar(entrada, salidas) {
      event.remove({ type: "create:crushing", input: entrada });
      event.recipes.createCrushing(salidas, entrada).id(`astralplus:crushing/${entrada.split(":")[1]}`);
    }
    triturar("astralplus:venus_calvar_ore", [
      Item.of("astralplus:raw_calvar"),
      Item.of("astralplus:raw_calvar").withChance(0.25),
      Item.of("create:experience_nugget").withChance(BONUS_CRUSH_ORE),
      Item.of("ad_astra:venus_cobblestone").withChance(BLOCK_CHANCE),
    ]);
    triturar("ad_astra:venus_cobblestone", [
      Item.of("astralplus:raw_calvar").withChance(0.04),
      Item.of("minecraft:basalt").withChance(0.2),
      Item.of("ad_astra:venus_sand").withChance(0.2),
      Item.of("techreborn:sulfur_dust").withChance(0.08),
    ]);
    // Menas de Venus que create/crushing.js tiene comentadas (el oro ya tiene receta en el pack)
    [
      ["coal", "minecraft:coal", 2],
      ["diamond", "minecraft:diamond", 2],
      ["calorite", "ad_astra:raw_calorite", 2],
    ].forEach((fila) => {
      let [mena, resultado, cantidad] = fila;
      triturar(`ad_astra:venus_${mena}_ore`, [
        Item.of(resultado, cantidad),
        Item.of(resultado).withChance(BONUS_CRUSH_ORE),
        Item.of("create:experience_nugget").withChance(BONUS_CRUSH_ORE),
        Item.of("ad_astra:venus_cobblestone").withChance(BLOCK_CHANCE),
      ]);
    });

    // ---------- Ruta temprana: alto horno industrial de Tech Reborn ----------
    event
      .custom({
        type: "techreborn:blast_furnace",
        power: 256,
        time: 600,
        heat: 2500,
        ingredients: [{ item: "astralplus:raw_calvar" }, { item: "techreborn:sulfur_dust" }],
        results: [{ item: `${AG}:calvar_ingot` }],
      })
      .id("astralplus:blast_furnace/calvar_ingot");

    // ---------- Ruta eficiente: fundición de Tinkers con plasma ----------
    event
      .custom({
        type: "tconstruct:melting_fuel",
        fluid: { name: "kubejs:plasma_fluid", amount: NUGGET },
        duration: 150,
        temperature: 5000,
      })
      .id("astralplus:melting_fuel/plasma");
    // Mismos tiempos que el Calorite en tconstruct/smeltery/melting.js; 4500 °C: solo el plasma llega
    [
      ["raw_calvar", { item: "astralplus:raw_calvar" }, NUGGET * 12, 71],
      ["calvar_ingot", { item: `${AG}:calvar_ingot` }, INGOT, 47],
      ["calvar_nugget", { item: `${AG}:calvar_nugget` }, NUGGET, 16],
      ["calvar_block", { item: `${AG}:calvar_block` }, BUCKET, 141],
    ].forEach((fila) => {
      let [nombre, entrada, cantidad, tiempo] = fila;
      event.remove({ type: "tconstruct:melting", input: entrada.item });
      event
        .custom({
          type: "tconstruct:melting",
          ingredient: entrada,
          result: { fluid: "kubejs:molten_calvar", amount: cantidad },
          temperature: 4500,
          time: tiempo,
        })
        .id(`astralplus:melting/${nombre}`);
    });
    // Moldes: igual que el Calorite en casting_table.js y casting_basin.js
    [
      ["calvar_ingot", INGOT, 65, "ingot"],
      ["calvar_nugget", NUGGET, 22, "nugget"],
      ["calvar_plate", INGOT, 65, "plate"],
    ].forEach((fila) => {
      let [nombre, cantidad, enfriado, molde] = fila;
      event
        .custom({
          type: "tconstruct:casting_table",
          fluid: { name: "kubejs:molten_calvar", amount: cantidad },
          result: `${AG}:${nombre}`,
          cooling_time: enfriado,
          cast: { tag: `tconstruct:casts/multi_use/${molde}` },
        })
        .id(`astralplus:casting/${nombre}`);
      event
        .custom({
          type: "tconstruct:casting_table",
          fluid: { name: "kubejs:molten_calvar", amount: cantidad },
          result: `${AG}:${nombre}`,
          cooling_time: enfriado,
          cast: { tag: `tconstruct:casts/single_use/${molde}` },
          cast_consumed: true,
        })
        .id(`astralplus:casting/${nombre}_single_use`);
    });
    event
      .custom({
        type: "tconstruct:casting_basin",
        fluid: { name: "kubejs:molten_calvar", amount: BUCKET },
        result: `${AG}:calvar_block`,
        cooling_time: 194,
      })
      .id("astralplus:casting/calvar_block");

    // ---------- Placas, varillas, pines y polvo ----------
    event.remove({ type: "create:pressing", input: `${AG}:calvar_ingot` });
    event.recipes.createPressing(`${AG}:calvar_plate`, `${AG}:calvar_ingot`).id("astralplus:pressing/calvar_plate");
    event
      .custom({
        type: "createaddition:rolling",
        input: { item: `${AG}:calvar_ingot` },
        result: { item: `${AG}:calvar_rod`, count: 2 },
      })
      .id("astralplus:rolling/calvar_rod");
    event
      .custom({
        type: "createaddition:rolling",
        input: { item: `${AG}:calvar_nugget` },
        result: { item: "astralplus:calvar_pin", count: 1 },
      })
      .id("astralplus:rolling/calvar_pin");
    event.recipes.createMilling(`${AG}:calvar_dust`, `${AG}:calvar_ingot`).id("astralplus:milling/calvar_dust");

    // ---------- Compactar y descompactar ----------
    event.shaped(`${AG}:calvar_block`, ["III", "III", "III"], { I: `${AG}:calvar_ingot` }).id("astralplus:crafting/calvar_block");
    event.shapeless(Item.of(`${AG}:calvar_ingot`, 9), [`${AG}:calvar_block`]).id("astralplus:crafting/calvar_ingot_from_block");
    event
      .shaped(`${AG}:calvar_ingot`, ["NNN", "NNN", "NNN"], { N: `${AG}:calvar_nugget` })
      .id("astralplus:crafting/calvar_ingot_from_nuggets");
    event.shapeless(Item.of(`${AG}:calvar_nugget`, 9), [`${AG}:calvar_ingot`]).id("astralplus:crafting/calvar_nugget");

    // ---------- Calvar Casing: base de todas las estructuras del capítulo ----------
    event
      .custom({
        type: "create:item_application",
        ingredients: [{ item: "techreborn:advanced_machine_frame" }, { item: `${AG}:calvar_plate` }],
        results: [{ item: `${AG}:calvar_casing` }],
      })
      .id("astralplus:item_application/calvar_casing");
  });
})();

// Create: Astral Plus — capítulo 7 — Procesador de Calvar, celdas de helio-3 y Forja de Plasma
(function astralPlusForjaRecipes() {
  const { BUCKET, mB } = global.fluids;
  const AG = "astralgenerators";

  // Jaula de 5×5×5: suelo y techo llenos de Calvar Casing, 4 pilares en las esquinas
  // y 4 bobinas en la capa del medio. Capas de abajo arriba; filas de atrás a delante.
  const LLENA = ["ccccc", "ccccc", "ccccc", "ccccc", "ccccc"];
  const FORJA = [
    LLENA,
    ["c   c", "     ", "     ", "     ", "c m c"],
    ["c h c", "     ", "h   h", "     ", "c h c"],
    ["c   c", "     ", "     ", "     ", "c   c"],
    LLENA,
  ];

  onEvent("recipes", (event) => {
    // ---------- Procesador de Calvar: 24 pines y 300 mB de helio-3 ----------
    global.astralplus.ensamblado(event, {
      id: "astralplus:sequenced_assembly/calvar_processor",
      input: "techreborn:data_storage_chip",
      transitional: "astralplus:incomplete_calvar_processor",
      outputs: ["astralplus:calvar_processor"],
      loops: 12,
      pasos: [
        { tipo: "deploying", item: "astralplus:calvar_pin" },
        { tipo: "deploying", item: "astralplus:calvar_pin" },
        { tipo: "filling", fluid: "techreborn:helium3", amount: 25 * mB },
        { tipo: "pressing" },
      ],
    });

    // ---------- Celda de Helio-3 ----------
    event.recipes
      .createFilling("astralplus:helium3_cell", ["techreborn:cell", { fluid: "techreborn:helium3", amount: BUCKET }])
      .id("astralplus:filling/helium3_cell");

    // ---------- Controlador de la Forja (ensamblador mecánico 5×5) ----------
    event.recipes.create
      .mechanical_crafting(
        Item.of("custommachinery:custom_machine_item", { machine: "astralplus:plasma_forge" }),
        ["C H C", "CP PC", "H S H", "CP PC", "C H C"],
        {
          C: `${AG}:calvar_casing`,
          H: `${AG}:high_magnetic_coil`,
          P: "astralplus:calvar_processor",
          S: "astralplus:shimmer_blaze_core",
        }
      )
      .id("astralplus:mechanical_crafting/plasma_forge");

    // ---------- Lingote Hiperbárico: 200 ticks a 250 FE/t (50 000 FE en total) ----------
    event
      .custom({
        type: "custommachinery:custom_machine",
        machine: "astralplus:plasma_forge",
        time: 200,
        requirements: [
          {
            type: "custommachinery:structure",
            pattern: FORJA,
            keys: { c: `${AG}:calvar_casing`, h: `${AG}:high_magnetic_coil` },
          },
          { type: "custommachinery:item", mode: "input", item: "createastral:subatomic_ingot", amount: 2 },
          { type: "custommachinery:item", mode: "input", item: `${AG}:calvar_ingot`, amount: 4 },
          { type: "custommachinery:item", mode: "input", item: "astralplus:acid_catalyst", amount: 1 },
          { type: "custommachinery:fluid", mode: "input", fluid: "kubejs:plasma_fluid", amount: 500 * mB, tank: "in_plasma" },
          { type: "custommachinery:energy_per_tick", mode: "input", amount: 250 },
          { type: "custommachinery:item", mode: "output", item: "astralplus:hyperbaric_ingot", amount: 1, slot: "out_slot" },
        ],
      })
      .id("astralplus:machine/hyperbaric_ingot");
  });
})();

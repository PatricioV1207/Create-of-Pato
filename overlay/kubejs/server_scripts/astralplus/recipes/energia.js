// Create: Astral Plus — capítulo 7 — energía: caldera de vapor, turbina y reactor de fusión.
// Escalera: el vapor da la energía para arrancar el reactor; después el reactor se alimenta solo.
(function astralPlusEnergiaRecipes() {
  const { BUCKET, mB } = global.fluids;
  const AG = "astralgenerators";

  // Patrones de Custom Machinery: capas de abajo arriba; filas de atrás (norte) a delante (sur).
  // «m» es el controlador, que mira al frente. « » es cualquier bloque.
  const CALDERA = [
    ["fff", "fff", "fff"],
    ["bbb", "bbb", "bmb"],
    ["bbb", "bbb", "bbb"],
  ];
  const TURBINA = [
    ["ccc", "ccc", "cmc"],
    ["ccc", "ccc", "ccc"],
    ["ccc", "ccc", "ccc"],
    ["ccc", "ccc", "ccc"],
    ["ccc", "cvc", "ccc"],
  ];
  // Anillo de 11×11 y 3 capas. Arriba y abajo, Calvar Casing; en medio, bobinas (h),
  // Matrix Casing (x) y una Fusion Coil (f) en el centro de cada lado; el controlador va delante.
  const ANILLO = ["ccccccccccc"];
  for (let i = 0; i < 9; i++) ANILLO.push("c         c");
  ANILLO.push("ccccccccccc");
  const LADO = ["h", "x", "h", "x", "f", "x", "h", "x", "h"];
  const MEDIO = ["xhxhxfxhxhx"].concat(
    LADO.map((b) => `${b}         ${b}`),
    ["xhxhxmxhxhx"]
  );
  const REACTOR = [ANILLO, MEDIO, ANILLO];

  function maquina(event, id, machine, time, requisitos) {
    event.custom({ type: "custommachinery:custom_machine", machine: machine, time: time, requirements: requisitos }).id(id);
  }
  function estructura(pattern, keys) {
    return { type: "custommachinery:structure", pattern: pattern, keys: keys };
  }
  function fluido(mode, fluid, amount, tank) {
    return { type: "custommachinery:fluid", mode: mode, fluid: fluid, amount: amount, tank: tank };
  }

  onEvent("recipes", (event) => {
    // ---------- Caldera de vapor ----------
    const caldera = estructura(CALDERA, { f: `${AG}:firebox_casing`, b: `${AG}:boiler_casing` });
    maquina(event, "astralplus:machine/steam_boiler_solid", "astralplus:steam_boiler", 100, [
      caldera,
      fluido("input", "minecraft:water", BUCKET, "in_water"),
      { type: "custommachinery:item", mode: "input", item: "minecraft:coal_block", amount: 1, slot: "in_slot" },
      fluido("output", `${AG}:steam`, BUCKET, "out_steam"),
    ]);
    maquina(event, "astralplus:machine/steam_boiler_hellfire", "astralplus:steam_boiler", 100, [
      caldera,
      fluido("input", "minecraft:water", BUCKET, "in_water"),
      fluido("input", "kubejs:hellfire", 100 * mB, "in_fuel"),
      fluido("output", `${AG}:steam`, BUCKET, "out_steam"),
    ]);

    // ---------- Turbina de vapor: 1 cubo de vapor = 51 200 FE ----------
    maquina(event, "astralplus:machine/steam_turbine", "astralplus:steam_turbine", 100, [
      estructura(TURBINA, { c: `${AG}:steam_turbine_casing`, v: `${AG}:steam_turbine_vent` }),
      fluido("input", `${AG}:steam`, BUCKET, "in_steam"),
      { type: "custommachinery:energy_per_tick", mode: "output", amount: 512 },
    ]);

    // ---------- Reactor de fusión: gasta 1 000 000 FE al empezar y devuelve 4 000 000 ----------
    maquina(event, "astralplus:machine/fusion_reactor", "astralplus:fusion_reactor", 400, [
      estructura(REACTOR, {
        c: `${AG}:calvar_casing`,
        h: `${AG}:high_magnetic_coil`,
        x: `${AG}:matrix_casing`,
        f: "techreborn:fusion_coil",
      }),
      { type: "custommachinery:energy", mode: "input", amount: 1000000 },
      fluido("input", "techreborn:deuterium", BUCKET, "in_deuterium"),
      fluido("input", "techreborn:tritium", BUCKET, "in_tritium"),
      fluido("output", "kubejs:plasma_fluid", BUCKET, "out_plasma"),
      fluido("output", "techreborn:helium3", 250 * mB, "out_helium3"),
      { type: "custommachinery:energy_per_tick", mode: "output", amount: 10000 },
    ]);

    // ---------- Bloques de Astral Generators (hoy sin receta): unos 4 lingotes de Calvar cada uno ----------
    const P = `${AG}:calvar_plate`;
    event.shaped(`${AG}:boiler_casing`, ["PCP", "C C", "PCP"], { P: P, C: "create:copper_sheet" }).id(
      "astralplus:crafting/boiler_casing"
    );
    event
      .shaped(`${AG}:firebox_casing`, ["PBP", "BFB", "PBP"], { P: P, B: "minecraft:bricks", F: "minecraft:blast_furnace" })
      .id("astralplus:crafting/firebox_casing");
    event.shaped(`${AG}:steam_turbine_casing`, ["PSP", "S S", "PSP"], { P: P, S: "ad_astra:steel_plate" }).id(
      "astralplus:crafting/steam_turbine_casing"
    );
    event.shaped(`${AG}:steam_turbine_vent`, ["PBP", "B B", "PBP"], { P: P, B: "minecraft:iron_bars" }).id(
      "astralplus:crafting/steam_turbine_vent"
    );

    const mecanica = (salida, patron, claves, id) =>
      event.recipes.create.mechanical_crafting(salida, patron, claves).id(`astralplus:mechanical_crafting/${id}`);
    const D = "techreborn:data_storage_chip";
    mecanica(`${AG}:high_magnetic_coil`, ["PRP", "RDR", "PRP"], { P: P, R: `${AG}:calvar_rod`, D: D }, "high_magnetic_coil");
    mecanica(
      `${AG}:matrix_casing`,
      ["PEP", "ECE", "PEP"],
      { P: P, E: "ad_astra:calorite_plate", C: `${AG}:calvar_casing` },
      "matrix_casing"
    );
    // Receta nueva: la original de Tech Reborn está quitada en el pack
    mecanica("techreborn:fusion_coil", ["PHP", "HDH", "PHP"], { P: P, H: `${AG}:high_magnetic_coil`, D: D }, "fusion_coil");

    // ---------- Controladores: cuestan como 2 bloques de su estructura ----------
    const controlador = (maquinaId) => Item.of("custommachinery:custom_machine_item", { machine: maquinaId });
    mecanica(
      controlador("astralplus:steam_boiler"),
      ["PBP", "PDP", "PFP"],
      { P: P, B: `${AG}:boiler_casing`, F: `${AG}:firebox_casing`, D: D },
      "steam_boiler"
    );
    mecanica(
      controlador("astralplus:steam_turbine"),
      ["PCP", "PDP", "PVP"],
      { P: P, C: `${AG}:steam_turbine_casing`, V: `${AG}:steam_turbine_vent`, D: D },
      "steam_turbine"
    );
    mecanica(
      controlador("astralplus:fusion_reactor"),
      ["PFP", "XDX", "PCP"],
      { P: P, F: "techreborn:fusion_coil", X: `${AG}:matrix_casing`, C: `${AG}:calvar_casing`, D: D },
      "fusion_reactor"
    );
  });
})();

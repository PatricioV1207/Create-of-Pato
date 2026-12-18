// Create: Astral Plus — capítulo 7 — química de Venus: atmósfera, tritio y Catalizador Ácido
(function astralPlusQuimicaRecipes() {
  const { BUCKET, mB } = global.fluids;
  const AG = "astralgenerators";

  // Torre del Condensador, de abajo arriba. Cada capa va de atrás (norte) a delante (sur):
  // el controlador «m» mira al frente y está arriba para que vea el cielo.
  const TORRE_CONDENSADOR = [
    ["ccc", "ccc", "ccc"],
    ["ccc", "ccc", "ccc"],
    ["ccc", "ccc", "ccc"],
    ["bbb", "bcb", "bmb"],
  ];

  onEvent("recipes", (event) => {
    // ---------- Condensador Atmosférico: solo en Venus y a cielo abierto ----------
    event
      .custom({
        type: "custommachinery:custom_machine",
        machine: "astralplus:atmospheric_condenser",
        time: 100,
        requirements: [
          {
            type: "custommachinery:structure",
            pattern: TORRE_CONDENSADOR,
            keys: { c: `${AG}:calvar_casing`, b: "minecraft:iron_bars" },
          },
          { type: "custommachinery:dimension", filter: ["ad_astra:venus"], blacklist: false },
          { type: "custommachinery:sky" },
          { type: "custommachinery:energy_per_tick", mode: "input", amount: 512 },
          {
            type: "custommachinery:fluid",
            mode: "output",
            fluid: "kubejs:venusian_atmosphere",
            amount: 250 * mB,
            tank: "out_atmosphere",
          },
        ],
      })
      .id("astralplus:machine/atmospheric_condenser");

    // ---------- Fraccionador Atmosférico ----------
    event
      .custom({
        type: "custommachinery:custom_machine",
        machine: "astralplus:atmospheric_fractionator",
        time: 200,
        requirements: [
          { type: "custommachinery:energy_per_tick", mode: "input", amount: 256 },
          {
            type: "custommachinery:fluid",
            mode: "input",
            fluid: "kubejs:venusian_atmosphere",
            amount: BUCKET,
            tank: "in_atmosphere",
          },
          { type: "custommachinery:fluid", mode: "output", fluid: "techreborn:sulfuric_acid", amount: 500 * mB, tank: "out_acid" },
          { type: "custommachinery:fluid", mode: "output", fluid: "techreborn:nitrogen", amount: 250 * mB, tank: "out_nitrogen" },
          { type: "custommachinery:fluid", mode: "output", fluid: "techreborn:deuterium", amount: 200 * mB, tank: "out_deuterium" },
          { type: "custommachinery:item", mode: "output", item: "techreborn:sulfur_dust", amount: 1, slot: "out_slot" },
        ],
      })
      .id("astralplus:machine/atmospheric_fractionator");

    // ---------- Tritio en el Gas Mixer del pack (mismo bucle de velocidades que custommachinery/machines.js) ----------
    const MIN_SPEED = 1;
    const MAX_SPEED = 256;
    const MIXER_MAX_LEN = 600;
    const MIXER_MIN_LEN = 20;
    const MIXER_SLOPE = (MIXER_MAX_LEN - MIXER_MIN_LEN) / (MIN_SPEED - MAX_SPEED);
    const MIXER_IMPACT = 16;
    for (let speed = MIN_SPEED; speed <= MAX_SPEED; speed++) {
      event
        .custom({
          type: "custommachinery:custom_machine",
          machine: "createastral:gas_mixer",
          time: MIXER_SLOPE * (speed - MAX_SPEED) + MIXER_MIN_LEN,
          priority: speed,
          requirements: [
            {
              type: "custommachinery:structure",
              pattern: [["m"], ["a"], ["b"]],
              keys: { a: "techreborn:reinforced_glass", b: "railways:smokestack_diesel" },
            },
            { type: "custommachinerycreate:contraption", mode: "input", speed: speed, stress: MIXER_IMPACT },
            { type: "custommachinery:fluid", mode: "input", fluid: "techreborn:deuterium", amount: 500 * mB, tank: "in_fluid" },
            {
              type: "custommachinery:item",
              mode: "input",
              item: "techreborn:cell",
              nbt: { fluid: "techreborn:lithium" },
              amount: 1,
            },
            { type: "custommachinery:fluid", mode: "output", fluid: "techreborn:tritium", amount: BUCKET, tank: "out_fluid" },
            { type: "custommachinery:item", mode: "output", item: "techreborn:cell", amount: 1 },
          ],
        })
        .id(`astralplus:gas_mixer/tritium_s${speed}`);
    }

    // ---------- Catalizador Ácido ----------
    event.recipes
      .createMixing(Item.of("astralplus:acid_catalyst", 2), [
        "createastral:separation_agent",
        { fluid: "techreborn:sulfuric_acid", amount: BUCKET },
        `${AG}:calvar_dust`,
      ])
      .heatRequirement("superheated")
      .processingTime(1000)
      .id("astralplus:mixing/acid_catalyst");

    // ---------- Controladores (ensamblador mecánico) ----------
    event.recipes.create
      .mechanical_crafting(
        Item.of("custommachinery:custom_machine_item", { machine: "astralplus:atmospheric_condenser" }),
        ["CPC", "PDP", "CPC"],
        { C: `${AG}:calvar_casing`, P: `${AG}:calvar_plate`, D: "techreborn:data_storage_chip" }
      )
      .id("astralplus:mechanical_crafting/atmospheric_condenser");
    event.recipes.create
      .mechanical_crafting(
        Item.of("custommachinery:custom_machine_item", { machine: "astralplus:atmospheric_fractionator" }),
        ["CTC", "TDT", "CTC"],
        { C: `${AG}:calvar_casing`, T: "create:fluid_tank", D: "techreborn:data_storage_chip" }
      )
      .id("astralplus:mechanical_crafting/atmospheric_fractionator");
  });
})();

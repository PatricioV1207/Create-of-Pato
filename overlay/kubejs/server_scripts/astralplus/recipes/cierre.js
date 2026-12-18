// Create: Astral Plus — capítulo 7 — cierre del capítulo: Propulsor de Plasma y Núcleo de Salto
(function astralPlusCierreRecipes() {
  const { mB } = global.fluids;
  const AG = "astralgenerators";

  onEvent("recipes", (event) => {
    // ---------- Propulsor de Plasma: parte del Radiant Thruster del capítulo 5 ----------
    global.astralplus.ensamblado(event, {
      id: "astralplus:sequenced_assembly/plasma_thruster",
      input: "astraladditions:fragile_item_3",
      transitional: "astralplus:incomplete_plasma_thruster",
      outputs: ["astralplus:plasma_thruster"],
      loops: 5,
      pasos: [
        { tipo: "deploying", item: "astralplus:hyperbaric_ingot" },
        { tipo: "deploying", item: "astralplus:calvar_processor" },
        { tipo: "filling", fluid: "kubejs:plasma_fluid", amount: 500 * mB },
        { tipo: "deploying", item: `${AG}:calvar_plate` },
        { tipo: "pressing" },
      ],
    });

    // ---------- Núcleo de Salto: 81 ensambladores mecánicos ----------
    // S singularidad astral · T propulsores · H lingotes hiperbáricos · E celdas de helio-3
    // P procesadores · B bloques de Calvar · C Calvar Casing
    const PATRON_NUCLEO = [
      // PATRON-NUCLEO-INICIO
      "  CB BC  ",
      "CCBEHEBCC",
      "CBHPTPHBC",
      "CBEHTHEBC",
      "  HTSTH  ",
      "CBEHTHEBC",
      "CBHPTPHBC",
      "CCBEHEBCC",
      "  CB BC  ",
      // PATRON-NUCLEO-FIN
    ];
    event.recipes.create
      .mechanical_crafting("astralplus:jump_core", PATRON_NUCLEO, {
        S: "createastral:astral_singularity",
        T: "astralplus:plasma_thruster",
        H: "astralplus:hyperbaric_ingot",
        E: "astralplus:helium3_cell",
        P: "astralplus:calvar_processor",
        B: `${AG}:calvar_block`,
        C: `${AG}:calvar_casing`,
      })
      .id("astralplus:mechanical_crafting/jump_core");
  });
})();

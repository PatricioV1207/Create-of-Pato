// Create: Astral Plus — capítulo 7 «Bajo las nubes ácidas» — bloques nuevos
(function astralPlusBlockRegistry() {
  onEvent("block.registry", (event) => {
    event
      .create("astralplus:veiled_stone")
      .material("stone")
      .hardness(20)
      .tagBlock("minecraft:mineable/pickaxe")
      .displayName("Veiled Stone");
    event
      .create("astralplus:venus_calvar_ore")
      .material("stone")
      .hardness(6)
      .requiresTool(true)
      .tagBlock("minecraft:mineable/pickaxe")
      .tagBlock("minecraft:needs_diamond_tool")
      .displayName("Venus Calvar Ore");
    event
      .create("astralplus:shimmer_altar")
      .material("stone")
      .hardness(30)
      .tagBlock("minecraft:mineable/pickaxe")
      .displayName("Shimmer Altar");

    // Aspecto de las máquinas del capítulo (Custom Machinery), como createastral:distillery_dummy del pack. El frente
    // es de cada máquina (tools/texturas.py) y los lados, los de la carcasa en la que va el controlador. No se pueden
    // conseguir: solo dan forma a la máquina, y están ocultos en REI (client_scripts/astralplus/ocultar.js).
    // Patricio (19-12-2026): antes el condensador era igual que la Calvar Casing y la turbina que la del pack.
    const TR3 = "techreborn:block/machines/tier3_machines/";
    const CALVAR = "astralgenerators:block/machines/side";
    function aspecto(bloque, frente, lados) {
      return bloque
        .hardness(4)
        .resistance(1200)
        .texture("east", lados || `${TR3}machine_east`)
        .texture("south", lados || `${TR3}machine_back`)
        .texture("west", lados || `${TR3}machine_west`)
        .texture("down", lados || `${TR3}machine_bottom`)
        .texture("up", lados || `${TR3}machine_top`)
        .texture("north", `astralplus:block/${frente}`)
        .tagBlock("minecraft:mineable/pickaxe");
    }
    // En una torre de Calvar Casing
    aspecto(event.create("astralplus:atmospheric_condenser_dummy"), "atmospheric_condenser_dummy", CALVAR);
    aspecto(event.create("astralplus:atmospheric_condenser_dummy_on"), "atmospheric_condenser_dummy_on", CALVAR);
    // Suelto, como la torre de destilación del pack
    aspecto(event.create("astralplus:atmospheric_fractionator_dummy"), "atmospheric_fractionator_dummy");
    aspecto(event.create("astralplus:atmospheric_fractionator_dummy_on"), "atmospheric_fractionator_dummy_on");
    // En la capa del medio del anillo, entre Matrix Casing
    const MATRIX = "astralgenerators:block/casings/matrix_casing";
    aspecto(event.create("astralplus:fusion_reactor_dummy"), "fusion_reactor_dummy", MATRIX);
    aspecto(event.create("astralplus:fusion_reactor_dummy_on"), "fusion_reactor_dummy_on", MATRIX);
    // En una jaula de Calvar Casing
    aspecto(event.create("astralplus:plasma_forge_dummy"), "plasma_forge_dummy", CALVAR);
    aspecto(event.create("astralplus:plasma_forge_dummy_on"), "plasma_forge_dummy_on", CALVAR);
    // En una caldera de Boiler Casing
    const CALDERA = "astralgenerators:block/casings/boiler_casing";
    aspecto(event.create("astralplus:steam_boiler_dummy"), "steam_boiler_dummy", CALDERA);
    aspecto(event.create("astralplus:steam_boiler_dummy_on"), "steam_boiler_dummy_on", CALDERA);
    // En una columna de Steam Turbine Casing
    const TURBINA = "astralgenerators:block/casings/steam_turbine_casing";
    aspecto(event.create("astralplus:steam_turbine_dummy"), "steam_turbine_dummy", TURBINA);
    aspecto(event.create("astralplus:steam_turbine_dummy_on"), "steam_turbine_dummy_on", TURBINA);
  });
})();

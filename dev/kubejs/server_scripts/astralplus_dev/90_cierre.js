// Create: Astral Plus — capítulo 7 — autoprueba de la tarea 9: Propulsor de Plasma y Núcleo de Salto
(function cierreCheck() {
  const t = global.apTest;
  t.alCargar(() => {
    t.check("cierre/receta/plasma_thruster", t.recipe("astralplus:sequenced_assembly/plasma_thruster"));
    t.check("cierre/receta/jump_core", t.recipe("astralplus:mechanical_crafting/jump_core"));
    const fragil = global.astralplusFragil;
    t.check("cierre/revisar_definido", !!fragil && typeof fragil.revisar === "function");
    if (!fragil) return;
    // El propulsor se rompe en cualquier ranura, no solo en la primera: con un const dentro del bucle,
    // revisar miraba siempre la ranura 0 (visto en la partida de prueba del 2026-12-19).
    let ranuras = [Item.of("minecraft:stone"), Item.of("astralplus:plasma_thruster", 2)];
    let puestos = [];
    let falso = {
      id: "astralplus_prueba",
      inventory: {
        size: ranuras.length,
        get: (i) => ranuras[i],
        set: (i, pila) => puestos.push(`${i}=${Item.of(pila).id}x${Item.of(pila).count}`),
      },
      server: { runCommandSilent: (orden) => 0 },
      tell: (texto) => 0,
    };
    let rotos = fragil.revisar(falso);
    t.check(
      "cierre/revisar_mira_todas_las_ranuras",
      rotos == 2 && puestos.join(";") == "1=astralgenerators:calvar_platex8",
      `rotos=${rotos} puestos=${puestos.join(";")}`
    );
  });
})();

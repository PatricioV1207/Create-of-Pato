// Create: Astral Plus — capítulo 7 — autoprueba de la tarea 2: Venus, órbita del Viejo Mundo y mena de Calvar
(function venusCheck() {
  const t = global.apTest;
  const $AdAstra = java("com.github.alexnijjar.ad_astra.AdAstra");
  const $ModUtils = java("com.github.alexnijjar.ad_astra.util.ModUtils");

  function planeta(mundo) {
    return $AdAstra.planets.toArray().find((p) => String(p.world().location()) == mundo);
  }

  function contarMena(nivel) {
    const mena = Block.getBlock("astralplus:venus_calvar_ore");
    let total = 0;
    for (let cx = 0; cx <= 3; cx++) {
      for (let cz = 0; cz <= 3; cz++) {
        nivel.getChunk(cx, cz).getSections().forEach((seccion) => {
          seccion.getStates().count((estadoBloque, n) => {
            if (estadoBloque.is(mena)) total += n;
          });
        });
      }
    }
    return total;
  }

  t.alCargar(() => {
    const venus = t.level("ad_astra:venus");
    t.check("venus/existe", venus !== null);
    if (venus) t.check("venus/temperatura_464", $ModUtils.getWorldTemperature(venus) == 464);

    // Ad Astra carga todas las copias de un planeta (la del mod y la nuestra): debe quedar solo la nuestra
    const venusEnLista = $AdAstra.planets.toArray().filter((p) => String(p.world().location()) == "ad_astra:venus");
    t.check("venus/una_sola_en_la_lista", venusEnLista.length == 1, `copias=${venusEnLista.length}`);
    const pVenus = planeta("ad_astra:venus");
    t.check("venus/en_lista_de_planetas", !!pVenus);
    if (pVenus) t.check("venus/nivel_cohete_99", pVenus.rocketTier() == 99, `nivel=${pVenus.rocketTier()}`);

    const pNether = planeta("minecraft:the_nether");
    t.check(
      "viejo_mundo/orbita_nueva",
      !!pNether && String(pNether.orbitWorld().location()) == "astralplus:old_world_orbit",
      pNether ? String(pNether.orbitWorld().location()) : "sin planeta"
    );
    t.check("viejo_mundo/dimension_orbita", t.level("astralplus:old_world_orbit") !== null);

    if (venus) {
      let menas = contarMena(venus);
      t.check("calvar/mena_50_en_16_chunks", menas >= 50, `menas=${menas}`);
    }
  });
})();

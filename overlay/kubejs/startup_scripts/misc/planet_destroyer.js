(function planetDestroyer() {
  const $AdAstra = java("com.github.alexnijjar.ad_astra.AdAstra");
  const $ServerLifecycleEvents = /** @type {any} */ (
    java("net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents")
  );
  onEvent("fabric.event.register", (event) => {
    event.register("ServerLifecycleEvents.EndDataPackReload", $ServerLifecycleEvents, "END_DATA_PACK_RELOAD");
    event.register("ServerLifecycleEvents.ServerStarted", $ServerLifecycleEvents, "SERVER_STARTED");
  });
  /**
   * Kills of the Ad Astra planets that refuse to die.
   * @param {Internal.ProxyEventJS} event
   */
  function planetDestroyer(event) {
    const planets = $AdAstra.planets;
    // Create: Astral Plus (capítulo 7): Venus ya no se borra. Vuelve a ser planeta (464 °C) y se
    // queda fuera del menú del cohete por su rocket_tier 99 (planet_data/planets/venus.json).
    // Ad Astra carga también la Venus de su jar (nivel 3): esa copia sí se borra, como el Glacio de abajo.
    planets
      .toArray()
      .filter((planet) => String(planet.world().location()) == "ad_astra:venus" && planet.rocketTier() != 99)
      .forEach((planet) => planets.remove(planet));
    //DESTROY GLACIO CLONE
    const fakeGlacio = planets
      .toArray()
      .find((planet) => planet.world().location() == "ad_astra:glacio" && planet.rocketTier() == 4);
    if (fakeGlacio) planets.remove(fakeGlacio);
  }
  onEvent("ServerLifecycleEvents.ServerStarted", planetDestroyer);
  onEvent("ServerLifecycleEvents.EndDataPackReload", planetDestroyer);
})();

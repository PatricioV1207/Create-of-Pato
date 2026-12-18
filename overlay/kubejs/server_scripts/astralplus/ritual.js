// priority: 80
// Create: Astral Plus — capítulo 7 — el ritual del Altar de Shimmer y el jefe Shimmer Blaze
(function astralPlusRitual() {
  const VENUS = "ad_astra:venus";
  const ETIQUETA = "astralplus_boss";
  const RADIO = 64;
  const NBT_JEFE =
    "{Attributes:[{Name:\"generic.max_health\",Base:300d}],Health:300f," +
    `Tags:["${ETIQUETA}"],PersistenceRequired:1b,` +
    "CustomName:'{\"translate\":\"entity.astralplus.guardian\"}'}";

  // Busca el jefe más cercano a (x, y, z) dentro de «radio» bloques, o null
  function jefeCercano(level, x, y, z, radio) {
    let mejor = null;
    let distMejor = radio;
    const lista = level.getEntities();
    for (let i = 0; i < lista.size(); i++) {
      const e = lista.get(i);
      if (!e.getTags().contains(ETIQUETA)) continue;
      const d = e.getDistance(x, y, z);
      if (d < distMejor) {
        mejor = e;
        distMejor = d;
      }
    }
    return mejor;
  }

  global.astralplusRitual = {
    // Invoca al jefe en (x, y, z) del nivel dado y devuelve su entidad
    invocar: (level, x, y, z) => {
      level
        .getServer()
        .runCommandSilent(
          `execute in ${level.getDimension()} run summon astraladditions:shimmer_blaze ${x} ${y} ${z} ${NBT_JEFE}`
        );
      return jefeCercano(level, x, y, z, 2);
    },
  };

  onEvent("block.right_click", (event) => {
    if (event.block.id != "astralplus:shimmer_altar") return;
    if (event.item.id != "astralplus:igneous_offering") return;
    if (event.hand != MAIN_HAND) return;
    event.cancel();

    const player = event.player;
    const level = player.level;
    if (String(level.getDimension()) != VENUS) {
      player.tell(Component.translate("message.astralplus.altar_fuera_de_venus"));
      return;
    }
    const x = event.block.x + 0.5;
    const y = event.block.y + 3;
    const z = event.block.z + 0.5;
    if (jefeCercano(level, x, y, z, RADIO) != null) {
      player.tell(Component.translate("message.astralplus.altar_ocupado"));
      return;
    }
    if (!player.isCreativeMode()) event.item.count--;
    global.astralplusRitual.invocar(level, x, y, z);
  });

  // El jefe suelta su núcleo al morir
  onEvent("entity.death", (event) => {
    const e = event.entity;
    if (!e.getTags().contains(ETIQUETA)) return;
    e.getServer().runCommandSilent(
      `execute in ${e.level.getDimension()} run summon item ${e.x} ${e.y} ${e.z} ` +
        '{Item:{id:"astralplus:shimmer_blaze_core",Count:1b},PickupDelay:10s}'
    );
  });
})();

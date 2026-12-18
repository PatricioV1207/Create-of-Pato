// Create: Astral Plus — capítulo 7 — el Propulsor de Plasma es frágil: se rompe si lo lleva un jugador.
// Se revisa una vez por segundo el inventario principal, la armadura y la mano secundaria.
// En cintas, brazos mecánicos, cofres y mochilas no se rompe: solo en el inventario del jugador.
(function astralPlusFragil() {
  const FRAGIL = "astralplus:plasma_thruster";
  const RESTO = "astralgenerators:calvar_plate";
  const PLACAS_POR_PROPULSOR = 4;

  global.astralplusFragil = {
    // Cambia cada propulsor que lleve el jugador por placas de Calvar y devuelve cuántos rompió
    revisar: (player) => {
      const inv = player.inventory;
      let rotos = 0;
      for (let i = 0; i < inv.size; i++) {
        const stack = inv.get(i);
        if (stack.id != FRAGIL) continue;
        const n = stack.count;
        rotos += n;
        inv.set(i, Item.of(RESTO, PLACAS_POR_PROPULSOR * n).itemStack);
      }
      if (rotos > 0) {
        const server = player.server;
        server.runCommandSilent(
          `execute as ${player.id} at @s run playsound minecraft:block.glass.break player @a ~ ~ ~ 1 0.8`
        );
        server.runCommandSilent(
          `execute as ${player.id} at @s run particle minecraft:smoke ~ ~1 ~ 0.3 0.5 0.3 0.02 20 normal`
        );
        player.tell(Component.translate("message.astralplus.propulsor_roto").red());
      }
      return rotos;
    },
  };

  onEvent("player.tick", (event) => {
    if (event.player.ticksExisted % 20 != 0) return;
    global.astralplusFragil.revisar(event.player);
  });
})();

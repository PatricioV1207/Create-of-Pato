// priority: 1000
// Create: Astral Plus — capítulo 7 — banco de pruebas. Solo se instala en el servidor de pruebas.
(function harness() {
  const MARCA = "[ASTRALPLUS-TEST]";
  const pendientes = [];
  const estado = { pass: 0, fail: 0, ejecutado: false, servidor: null };

  function check(nombre, ok, detalle) {
    if (ok) estado.pass++;
    else estado.fail++;
    console.info(`${MARCA} ${ok ? "PASS" : "FAIL"} ${nombre}${detalle ? " " + detalle : ""}`);
  }

  global.apTest = {
    estado: estado,
    check: check,
    alCargar: (fn) => pendientes.push(fn),
    item: (id) => Item.exists(id),
    fluid: (id) => Fluid.exists(id),
    block: (id) => !Block.getBlock(id).equals(Block.getBlock("minecraft:air")),
    recipe: (id) => estado.servidor.minecraftServer.getRecipeManager().byKey(id).isPresent(),
    // Cuántas recetas de un tipo (p. ej. "create:crushing") aceptan ese objeto como ingrediente.
    contarRecetas: (tipo, itemId) => {
      const $Registry = java("net.minecraft.core.Registry");
      const pila = Item.of(itemId).itemStack;
      let n = 0;
      estado.servidor.minecraftServer
        .getRecipeManager()
        .getRecipes()
        .forEach((receta) => {
          if (String($Registry.RECIPE_TYPE.getKey(receta.getType())) != tipo) return;
          if (receta.getIngredients().stream().anyMatch((ing) => ing.test(pila))) n++;
        });
      return n;
    },
    level: (dim) => {
      try {
        const nivel = estado.servidor.getLevel(dim);
        return nivel ? nivel.minecraftLevel : null;
      } catch (e) {
        return null;
      }
    },
  };

  onEvent("server.tick", (event) => {
    if (estado.ejecutado) return;
    estado.ejecutado = true;
    estado.servidor = event.server;
    pendientes.forEach((fn) => {
      try {
        fn(event.server);
      } catch (e) {
        check("excepcion", false, String(e));
      }
    });
  });
})();

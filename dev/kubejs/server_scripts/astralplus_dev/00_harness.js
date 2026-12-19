// priority: 1000
// Create: Astral Plus — capítulo 7 — banco de pruebas. Solo se instala en la copia de pruebas (--dev).
//
// Sin try/catch: el Rhino de KubeJS 1802 falla al crear el objeto Error (IllegalArgumentException: fileName),
// tapa el error real y corta todo sin avisar. En su lugar, cada bloque de comprobaciones corre en su propio
// tick: si un bloque falla, KubeJS escribe el error con su línea, el bloque cuenta como FAIL y el siguiente
// tick sigue con el resto.
//
// Un bloque recibe (servidor, intento). Si devuelve t.OTRA_VEZ, se repite en el tick siguiente con
// intento + 1 (sirve para esperar a que cargue un trozo de mundo), hasta MAX_INTENTOS.
(function harness() {
  const MARCA = "[ASTRALPLUS-TEST]";
  const OTRA_VEZ = "__astralplus_otra_vez__";
  const MAX_INTENTOS = 200;
  const pendientes = [];
  const estado = { pass: 0, fail: 0, siguiente: 0, intento: 0, enCurso: null, servidor: null };

  function check(nombre, ok, detalle) {
    if (ok) estado.pass++;
    else estado.fail++;
    console.info(`${MARCA} ${ok ? "PASS" : "FAIL"} ${nombre}${detalle ? " " + detalle : ""}`);
  }

  // Mundo de Minecraft (ServerLevel) de una dimensión, o null si no existe.
  function level(dim) {
    let hallado = null;
    estado.servidor.minecraftServer.getAllLevels().forEach((nivel) => {
      if (String(nivel.dimension().location()) == dim) hallado = nivel;
    });
    return hallado;
  }

  global.apTest = {
    OTRA_VEZ: OTRA_VEZ,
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
    level: level,
    // El mismo mundo envuelto por KubeJS (LevelJS), como lo reciben los scripts del capítulo.
    // Sale de la lista que KubeJS llena al arrancar (wrapMinecraftLevel está oculto para los scripts).
    levelJS: (dim) => {
      let hallado = null;
      estado.servidor.getAllLevels().forEach((nivel) => {
        if (String(nivel.getDimension()) == dim) hallado = nivel;
      });
      return hallado;
    },
  };

  onEvent("server.tick", (event) => {
    if (estado.enCurso !== null) {
      check(`bloque_cortado/${estado.enCurso}`, false, "(el error de KubeJS está justo encima)");
      estado.enCurso = null;
      estado.siguiente++;
      estado.intento = 0;
    }
    if (estado.siguiente >= pendientes.length) return;
    estado.servidor = event.server;
    estado.enCurso = estado.siguiente;
    let resultado = pendientes[estado.siguiente](event.server, estado.intento);
    estado.enCurso = null;
    if (resultado === OTRA_VEZ && estado.intento + 1 < MAX_INTENTOS) {
      estado.intento++;
      return;
    }
    if (resultado === OTRA_VEZ) check(`espera_agotada/${estado.siguiente}`, false, `(${MAX_INTENTOS} ticks)`);
    estado.siguiente++;
    estado.intento = 0;
  });
})();

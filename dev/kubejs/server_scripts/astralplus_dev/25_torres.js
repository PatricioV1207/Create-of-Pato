// Create: Astral Plus — capítulo 7 — autoprueba: torres pygro de Venus y bichos propios de Venus (19-12-2026)
(function torresCheck() {
  const t = global.apTest;
  const $Registry = java("net.minecraft.core.Registry");
  const $ResourceLocation = java("net.minecraft.resources.ResourceLocation");
  const $EntityType = java("net.minecraft.world.entity.EntityType");
  const $TagKey = java("net.minecraft.tags.TagKey");
  const $LootTable = java("net.minecraft.world.level.storage.loot.LootTable");
  const $BlockPos = java("net.minecraft.core.BlockPos");
  const $StructurePlaceSettings = java(
    "net.minecraft.world.level.levelgen.structure.templatesystem.StructurePlaceSettings"
  );
  const $Blocks = java("net.minecraft.world.level.block.Blocks");

  t.alCargar(() => {
    const mc = t.estado.servidor.minecraftServer;

    // Los cofres de la torre usan la tabla nueva, y la tabla está cargada
    const tabla = mc.getLootTables().get(new $ResourceLocation("astralplus:chests/venus_tower"));
    t.check("torres/tabla_cargada", !tabla.equals($LootTable.EMPTY));
    const datos = JsonIO.read("kubejs/data/astralplus/loot_tables/chests/venus_tower.json");
    const faltan = [];
    datos.pools.forEach((p) => p.entries.forEach((e) => (t.item(String(e.name)) ? null : faltan.push(e.name))));
    t.check("torres/objetos_del_botin_existen", faltan.length == 0, faltan.join(","));
    const plantilla = mc.getStructureManager().get(new $ResourceLocation("ad_astra:venus_tower"));
    t.check("torres/estructura_existe", plantilla.isPresent());
    if (plantilla.isPresent()) {
      let tablas = [];
      plantilla
        .get()
        .filterBlocks($BlockPos.ZERO, new $StructurePlaceSettings(), $Blocks.CHEST)
        .forEach((info) => tablas.push(info.nbt ? String(info.nbt.getString("LootTable")) : ""));
      t.check(
        "torres/cofres_con_botin_de_venus",
        tablas.length == 5 && tablas.every((x) => x == "astralplus:chests/venus_tower"),
        tablas.join(",")
      );
    }

    // Los bichos nuevos de Venus (addSpawn en startup_scripts/astralplus/worldgen.js) no se comprueban aquí:
    // leída desde un script, la lista de bichos de cualquier bioma sale vacía, incluso la de la llanura
    // normal (19-12-2026, quizá por cómo la guarda Lithium). Se comprueban mirando en el juego.

    const inmunes = $TagKey.create(
      $Registry.ENTITY_TYPE_REGISTRY,
      new $ResourceLocation("ad_astra:entities/fire_immune")
    );
    t.check("venus/magma_aguanta_lluvia_acida", $EntityType.MAGMA_CUBE.is(inmunes));
  });
})();

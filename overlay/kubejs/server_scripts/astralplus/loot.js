// Create: Astral Plus — capítulo 7 — botín de la mena de Calvar (como una mena normal: Fortuna y Toque de seda)
(function astralPlusLoot() {
  onEvent("block.loot_tables", (event) => {
    event.addJson("astralplus:venus_calvar_ore", {
      type: "minecraft:block",
      pools: [
        {
          rolls: 1,
          bonus_rolls: 0,
          entries: [
            {
              type: "minecraft:alternatives",
              children: [
                {
                  type: "minecraft:item",
                  name: "astralplus:venus_calvar_ore",
                  conditions: [
                    {
                      condition: "minecraft:match_tool",
                      predicate: { enchantments: [{ enchantment: "minecraft:silk_touch", levels: { min: 1 } }] },
                    },
                  ],
                },
                {
                  type: "minecraft:item",
                  name: "astralplus:raw_calvar",
                  functions: [
                    {
                      function: "minecraft:apply_bonus",
                      enchantment: "minecraft:fortune",
                      formula: "minecraft:ore_drops",
                    },
                    { function: "minecraft:explosion_decay" },
                  ],
                },
              ],
            },
          ],
        },
      ],
    });
  });
})();

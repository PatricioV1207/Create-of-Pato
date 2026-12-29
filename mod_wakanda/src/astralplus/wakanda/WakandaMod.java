package astralplus.wakanda;

import net.fabricmc.api.ModInitializer;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Registry;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.tags.TagKey;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.GameMasterBlock;
import net.minecraft.world.level.block.state.BlockState;

/** Lo de Wakanda que no cabe en los scripts. Por ahora, la mena de minerales impuros y el Taladro Subatómico. */
public class WakandaMod implements ModInitializer {
    public static final String ID = "astralplus_wakanda";
    public static final Mena MENA = new Mena();
    public static final Taladro TALADRO = new Taladro();
    public static final Item INCOMPLETO = new TaladroIncompleto(new Item.Properties().stacksTo(1).tab(CreativeModeTab.TAB_TOOLS));
    /** El mismo a medio montar. No sale en el creativo. */
    public static final Item EN_PROCESO = new TaladroEnProceso();
    public static final Item PEPITA = new Item(new Item.Properties().tab(CreativeModeTab.TAB_MATERIALS));
    /** Bloques que el taladro no rompe de golpe: el sello del tesoro del guardián. */
    public static final TagKey<Block> INMUNES = TagKey.create(Registry.BLOCK_REGISTRY, id("drill_immune"));

    public static ResourceLocation id(String n) {
        return new ResourceLocation(ID, n);
    }

    @Override
    public void onInitialize() {
        Registry.register(Registry.BLOCK, id("impure_ore"), MENA);
        Registry.register(Registry.ITEM, id("impure_ore"), new BlockItem(MENA, new Item.Properties().tab(CreativeModeTab.TAB_BUILDING_BLOCKS)));
        Registry.register(Registry.ITEM, id("subatomic_drill"), TALADRO);
        Registry.register(Registry.ITEM, id("incomplete_subatomic_drill"), INCOMPLETO);
        Registry.register(Registry.ITEM, id("subatomic_drill_in_process"), EN_PROCESO);
        Registry.register(Registry.ITEM, id("bedrock_nugget"), PEPITA);
    }

    public static boolean esTaladro(ItemStack o) {
        return o.is(TALADRO) || o.is(INCOMPLETO);
    }

    /** ¿Este jugador rompe este bloque de un golpe? Todos menos la mena, el sello y los bloques de mandatos. */
    public static boolean deUnGolpe(BlockState b, Player p) {
        return p.getMainHandItem().is(TALADRO) && !b.is(MENA) && !b.is(INMUNES) && !(b.getBlock() instanceof GameMasterBlock);
    }
}

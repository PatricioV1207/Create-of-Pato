package astralplus.wakanda;

import java.util.List;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Registry;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.TranslatableComponent;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.material.Material;
import net.minecraft.world.level.material.MaterialColor;

/** La mena de minerales impuros. Con el taladro tarda siempre lo mismo; sin él se rompe, pero el mineral se pierde. */
public class Mena extends Block {
    private static final ResourceLocation MINERAL = new ResourceLocation("astralplus_refineria", "impure_mineral");

    public Mena() {
        super(BlockBehaviour.Properties.of(Material.STONE, MaterialColor.STONE).strength(30, 1200).requiresCorrectToolForDrops());
    }

    static Item mineral() {
        return Registry.ITEM.get(MINERAL);
    }

    @Override
    public float getDestroyProgress(BlockState b, Player p, BlockGetter m, BlockPos q) {
        return p.getMainHandItem().is(WakandaMod.TALADRO) ? 1f / Taladro.TICKS_MENA : super.getDestroyProgress(b, p, m, q);
    }

    /** El mineral, solo a un jugador de verdad: los desplegadores de Create usan uno de mentira, que es una subclase. */
    @Override
    public void playerDestroy(Level m, Player p, BlockPos q, BlockState b, BlockEntity e, ItemStack con) {
        super.playerDestroy(m, p, q, b, e, con);
        if (con.is(WakandaMod.TALADRO) && p.getClass() == ServerPlayer.class) popResource(m, q, new ItemStack(mineral()));
    }

    @Override
    public void appendHoverText(ItemStack o, BlockGetter m, List<Component> l, TooltipFlag f) {
        l.add(new TranslatableComponent("tooltip.astralplus_wakanda.ore").withStyle(ChatFormatting.GRAY));
    }
}

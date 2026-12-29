package astralplus.wakanda;

import java.util.List;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.TranslatableComponent;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;

/** El taladro sin montar del todo, o ya gastado. Mina igual que un pico de diamante y no se desgasta. */
public class TaladroIncompleto extends Item {
    public TaladroIncompleto(Properties p) {
        super(p);
    }

    @Override
    public float getDestroySpeed(ItemStack o, BlockState b) {
        return new ItemStack(Items.DIAMOND_PICKAXE).getDestroySpeed(b);
    }

    @Override
    public boolean isCorrectToolForDrops(BlockState b) {
        return new ItemStack(Items.DIAMOND_PICKAXE).isCorrectToolForDrops(b);
    }

    @Override
    public void appendHoverText(ItemStack o, Level m, List<Component> l, TooltipFlag f) {
        l.add(new TranslatableComponent("tooltip.astralplus_wakanda.incomplete.speed").withStyle(ChatFormatting.GRAY));
        l.add(new TranslatableComponent("tooltip.astralplus_wakanda.incomplete.ore").withStyle(ChatFormatting.GRAY));
    }
}

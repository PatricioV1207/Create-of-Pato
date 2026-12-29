package astralplus.wakanda;

import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;

/** El taladro a medio montar en los desplegadores. La barra enseña cuánto lleva: el dato lo escribe Create. */
public class TaladroEnProceso extends Item {
    public TaladroEnProceso() {
        super(new Properties().stacksTo(1));
    }

    private static float lleva(ItemStack o) {
        return o.hasTag() ? o.getTag().getCompound("SequencedAssembly").getFloat("Progress") : 0;
    }

    @Override
    public boolean isBarVisible(ItemStack o) {
        return true;
    }

    @Override
    public int getBarWidth(ItemStack o) {
        return Math.round(13 * lleva(o));
    }

    @Override
    public int getBarColor(ItemStack o) {
        return 0x6fe3f0;
    }
}

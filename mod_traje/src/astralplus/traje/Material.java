package astralplus.traje;

import java.util.List;
import net.minecraft.network.chat.Component;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Rarity;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.level.Level;

/** Un material del traje. Los que están a medio hacer enseñan en una barra cuánto les falta, como los de Create. */
public class Material extends Item {
    private final boolean brilla, medio;

    public Material(boolean brilla, boolean medio) {
        super(new Item.Properties().tab(CreativeModeTab.TAB_MATERIALS).rarity(Rarity.EPIC).fireResistant().stacksTo(medio ? 1 : 64));
        this.brilla = brilla;
        this.medio = medio;
    }

    private static float hecho(ItemStack s) {
        return s.hasTag() ? s.getTag().getCompound("SequencedAssembly").getFloat("Progress") : 0;
    }

    @Override
    public void inventoryTick(ItemStack s, Level nivel, Entity quien, int casilla, boolean enMano) {
        if (Despertar.revisa(nivel, quien.position().add(0, 1, 0), s)) s.setCount(0);
    }

    @Override
    public void appendHoverText(ItemStack s, Level nivel, List<Component> l, TooltipFlag f) {
        Despertar.textos(s, nivel, l);
    }

    @Override
    public boolean isFoil(ItemStack s) {
        return brilla || super.isFoil(s);
    }

    @Override
    public boolean isBarVisible(ItemStack s) {
        return medio && hecho(s) > 0;
    }

    @Override
    public int getBarWidth(ItemStack s) {
        return Math.round(hecho(s) * 13);
    }

    @Override
    public int getBarColor(ItemStack s) {
        return 0x5CE1FF;
    }
}

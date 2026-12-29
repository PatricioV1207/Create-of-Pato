package astralplus.refineria;

import java.util.List;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.TranslatableComponent;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.level.Level;

/** Una mejora de la refinería. Se mete en la ranura del pupitre, y el cristal toma su color. */
public class Tarjeta extends Item {
    public final int nivel;

    public Tarjeta(int nivel) {
        super(new Properties().stacksTo(1).tab(CreativeModeTab.TAB_MISC));
        this.nivel = nivel;
    }

    static int nivel(ItemStack o) {
        return o.getItem() instanceof Tarjeta t ? t.nivel : 0;
    }

    @Override
    public void appendHoverText(ItemStack o, Level m, List<Component> l, TooltipFlag f) {
        for (int i = 1; i <= 2; i++) l.add(new TranslatableComponent("gui.astralplus_refineria.card." + nivel + "." + i).withStyle(ChatFormatting.GRAY));
    }
}

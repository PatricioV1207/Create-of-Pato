package astralplus.wakanda;

import java.util.List;
import net.fabricmc.fabric.api.item.v1.FabricItem;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.TranslatableComponent;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;

/**
 * El Taladro Subatómico. Rompe cualquier bloque de un golpe (BloqueMixin), y la mena, en 20 segundos (Mena).
 * Los usos van en un dato propio y no en la durabilidad normal: así ni Irrompibilidad ni Reparación los alargan.
 */
public class Taladro extends Item implements FabricItem {
    public static final int USOS = 100;
    public static final int POR_MENA = 10;
    public static final int TICKS_MENA = 400;
    public static final int PEPITAS = 5;
    public static final int ALCANCE = 8;
    private static final String DATO = "Usos";

    public Taladro() {
        super(new Properties().stacksTo(1).tab(CreativeModeTab.TAB_TOOLS));
    }

    public static int usos(ItemStack o) {
        return o.hasTag() && o.getTag().contains(DATO) ? o.getTag().getInt(DATO) : USOS;
    }

    public static ItemStack con(int usos) {
        ItemStack o = new ItemStack(WakandaMod.TALADRO);
        o.getOrCreateTag().putInt(DATO, usos);
        return o;
    }

    @Override
    public boolean isCorrectToolForDrops(BlockState b) {
        return true;
    }

    /** Se llama en el servidor cada vez que se rompe un bloque con él, nunca en creativo. */
    @Override
    public boolean mineBlock(ItemStack o, Level m, BlockState b, BlockPos q, LivingEntity e) {
        if (m.isClientSide) return true;
        boolean bedrock = b.is(Blocks.BEDROCK);
        int quedan = bedrock ? 0 : usos(o) - (b.is(WakandaMod.MENA) ? POR_MENA : 1);
        if (bedrock) Block.popResource(m, q, new ItemStack(WakandaMod.PEPITA, PEPITAS));
        if (quedan > 0) {
            o.getOrCreateTag().putInt(DATO, quedan);
        } else {
            e.broadcastBreakEvent(EquipmentSlot.MAINHAND);
            e.setItemInHand(InteractionHand.MAIN_HAND, new ItemStack(WakandaMod.INCOMPLETO));
        }
        return true;
    }

    /** Bloques hasta la mena más cercana, o -1 si no hay ninguna dentro del radio. */
    public static double distanciaMena(Level m, BlockPos c, int radio) {
        double d = -1;
        for (BlockPos q : BlockPos.betweenClosed(c.offset(-radio, -radio, -radio), c.offset(radio, radio, radio))) {
            double a = Math.sqrt(q.distSqr(c));
            if (a <= radio && (d < 0 || a < d) && m.getBlockState(q).is(WakandaMod.MENA)) d = a;
        }
        return d;
    }

    @Override
    public boolean isEnchantable(ItemStack o) {
        return false;
    }

    /** Solo se ve en la punta, porque el cuerpo lo dibuja TaladroDibujo sin brillo. */
    @Override
    public boolean isFoil(ItemStack o) {
        return true;
    }

    /** Al gastar un uso no hace el gesto de sacar el objeto otra vez. */
    @Override
    public boolean allowNbtUpdateAnimation(Player p, InteractionHand mano, ItemStack antes, ItemStack ahora) {
        return false;
    }

    @Override
    public boolean isBarVisible(ItemStack o) {
        return usos(o) < USOS;
    }

    @Override
    public int getBarWidth(ItemStack o) {
        return Math.round(13f * usos(o) / USOS);
    }

    @Override
    public int getBarColor(ItemStack o) {
        return 0x6fe3f0;
    }

    @Override
    public void appendHoverText(ItemStack o, Level m, List<Component> l, TooltipFlag f) {
        int n = usos(o);
        l.add(new TranslatableComponent("tooltip.astralplus_wakanda.drill.uses", n, USOS, (n + POR_MENA - 1) / POR_MENA, n).withStyle(ChatFormatting.AQUA));
        l.add(new TranslatableComponent("tooltip.astralplus_wakanda.drill.any").withStyle(ChatFormatting.GRAY));
        l.add(new TranslatableComponent("tooltip.astralplus_wakanda.drill.bedrock", PEPITAS).withStyle(ChatFormatting.GRAY));
        l.add(new TranslatableComponent("tooltip.astralplus_wakanda.drill.near", ALCANCE).withStyle(ChatFormatting.GRAY));
        l.add(new TranslatableComponent("tooltip.astralplus_wakanda.drill.careful").withStyle(ChatFormatting.RED));
    }
}

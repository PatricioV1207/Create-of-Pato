package astralplus.traje;

import com.github.alexnijjar.ad_astra.registry.ModFluids;
import com.github.alexnijjar.ad_astra.util.ModKeyBindings;
import com.github.erdragh.per_aspera.items.armour.ImprovedJetSuit;
import java.util.List;
import net.fabricmc.fabric.api.transfer.v1.fluid.FluidVariant;
import net.minecraft.ChatFormatting;
import net.minecraft.core.NonNullList;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.KeybindComponent;
import net.minecraft.network.chat.TranslatableComponent;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Rarity;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.level.Level;
import software.bernie.geckolib3.core.IAnimatable;
import software.bernie.geckolib3.core.manager.AnimationData;
import software.bernie.geckolib3.core.manager.AnimationFactory;

/** Una pieza del Vibranium Suit. Es un Jet Suit a ojos de Ad Astra y Per Aspera: de ahí salen el vuelo, el oxígeno, la
 *  temperatura y sus teclas, y se puede mezclar con piezas del Jet Suit. No tiene animaciones propias: se mueve con el cuerpo. */
public class PiezaTraje extends ImprovedJetSuit implements IAnimatable {
    /** Cuántas veces la energía del Jet Suit. */
    public static final int ENERGIA = 3;
    private final AnimationFactory animaciones = new AnimationFactory(this);

    public PiezaTraje(EquipmentSlot casilla) {
        super(Vibranium.MATERIAL, casilla, new Item.Properties().tab(CreativeModeTab.TAB_COMBAT).rarity(Rarity.EPIC).fireResistant());
    }

    /** La energía y el oxígeno van en la pechera. */
    @Override
    public long getEnergyCapacity() {
        return getSlot() == EquipmentSlot.CHEST ? ENERGIA * super.getEnergyCapacity() : 0;
    }

    @Override
    public long getTankSize() {
        return getSlot() == EquipmentSlot.CHEST ? super.getTankSize() : 0;
    }

    /** El Jet Suit guarda en el objeto, y no en cada jugador, si se va volando rápido: con varios amigos, el que se queda
     *  quieto en el aire le corta el vuelo al otro. Aquí se mira a cada uno. */
    @Override
    public boolean useCustomElytra(LivingEntity e, ItemStack pechera, boolean tick) {
        return e instanceof Player p && !p.getAbilities().flying && !p.isPassenger() && pechera.getOrCreateTag().getBoolean("toggle_on")
                && ModKeyBindings.jumpKeyDown(p) && ModKeyBindings.sprintKeyDown(p) && hasFullSet(p)
                && (p.isCreative() || getStoredEnergy(pechera) > 0);
    }

    /** La pechera con la energía y el oxígeno al máximo, para el inventario creativo. */
    public ItemStack cargada() {
        ItemStack s = new ItemStack(this);
        setStoredEnergy(s, getEnergyCapacity());
        setFluid(s, FluidVariant.of(ModFluids.OXYGEN_STILL));
        setAmount(s, getTankSize());
        return s;
    }

    @Override
    public void fillItemCategory(CreativeModeTab pestana, NonNullList<ItemStack> lista) {
        super.fillItemCategory(pestana, lista);
        if (getSlot() == EquipmentSlot.CHEST && allowdedIn(pestana)) lista.add(cargada());
    }

    @Override
    public void appendHoverText(ItemStack s, Level nivel, List<Component> lineas, TooltipFlag modo) {
        String base = "tip." + TrajeMod.ID + ".";
        lineas.add(new TranslatableComponent(base + getSlot().getName(), new KeybindComponent(TrajeMod.TECLA)).withStyle(ChatFormatting.AQUA));
        if (getSlot() != EquipmentSlot.CHEST) return;
        long energia = getStoredEnergy(s), oxigeno = getAmount(s);
        lineas.add(new TranslatableComponent(base + "vuelo", new KeybindComponent("per_aspera.key.toggle_jet_suit")).withStyle(ChatFormatting.AQUA));
        lineas.add(new TranslatableComponent("gauge_text.ad_astra.storage", energia, getEnergyCapacity()).withStyle(energia > 0 ? ChatFormatting.GREEN : ChatFormatting.RED));
        lineas.add(new TranslatableComponent("tooltip.ad_astra.space_suit", oxigeno / 81, getTankSize() / 81).withStyle(oxigeno > 0 ? ChatFormatting.GREEN : ChatFormatting.RED));
        lineas.add(Poderes.textoFuerza(s).withStyle(ChatFormatting.GRAY));
        for (String t : List.of("toggle_on", "toggle_hover")) {
            boolean si = s.hasTag() && s.getTag().getBoolean(t);
            lineas.add(new TranslatableComponent("per_aspera.msg.jet_suit_" + (t.equals("toggle_on") ? "toggle" : t))
                    .append(new TranslatableComponent("per_aspera.msg.jet_suit_" + (si ? "on" : "off")).withStyle(si ? ChatFormatting.GREEN : ChatFormatting.RED)));
        }
    }

    @Override
    public void registerControllers(AnimationData d) {
    }

    @Override
    public AnimationFactory getFactory() {
        return animaciones;
    }
}

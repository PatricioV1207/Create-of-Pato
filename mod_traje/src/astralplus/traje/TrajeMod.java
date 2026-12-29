package astralplus.traje;

import com.github.alexnijjar.ad_astra.items.FluidContainingItem;
import com.github.alexnijjar.ad_astra.items.OxygenTankItem;
import java.util.LinkedHashMap;
import java.util.Map;
import net.fabricmc.api.ModInitializer;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.fabricmc.fabric.api.event.player.UseItemCallback;
import net.fabricmc.fabric.api.networking.v1.ServerPlayNetworking;
import net.fabricmc.fabric.api.transfer.v1.context.ContainerItemContext;
import net.fabricmc.fabric.api.transfer.v1.fluid.FluidStorage;
import net.fabricmc.fabric.api.transfer.v1.fluid.FluidVariant;
import net.fabricmc.fabric.api.transfer.v1.item.PlayerInventoryStorage;
import net.fabricmc.fabric.api.transfer.v1.storage.Storage;
import net.fabricmc.fabric.api.transfer.v1.storage.StorageUtil;
import net.minecraft.core.Registry;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;

public class TrajeMod implements ModInitializer {
    public static final String ID = "astralplus_traje", TECLA = "key." + ID + ".casco";
    public static final ResourceLocation CASCO = id("casco");
    public static final Map<String, PiezaTraje> PIEZAS = new LinkedHashMap<>();
    public static final Map<String, Item> MATERIALES = new LinkedHashMap<>();
    /** Dónde guarda el inventario del jugador lo que lleva en el pecho. */
    private static final int PECHO = 38;

    public static ResourceLocation id(String n) {
        return new ResourceLocation(ID, n);
    }

    @Override
    public void onInitialize() {
        for (String n : new String[] {"dormant_vibranium_ingot", "incomplete_vibranium_ingot", "resonant_vibranium_ingot", "unstable_vibranium_ingot", "vibranium_ingot", "incomplete_vibranium_plate", "vibranium_plate",
                "vibranium_tank", "incomplete_vibranium_engine", "vibranium_engine", "incomplete_quantum_circuit", "quantum_circuit"})
            MATERIALES.put(n, Registry.register(Registry.ITEM, id(n), new Material(n.equals("quantum_circuit"), n.startsWith("incomplete_") || n.equals(Despertar.INESTABLE))));
        pieza("vibranium_helmet", EquipmentSlot.HEAD);
        pieza("vibranium_chestplate", EquipmentSlot.CHEST);
        pieza("vibranium_leggings", EquipmentSlot.LEGS);
        pieza("vibranium_boots", EquipmentSlot.FEET);
        FluidStorage.ITEM.registerForItems((s, c) -> new FluidContainingItem.TankStorage(s, c), PIEZAS.get("vibranium_chestplate"));
        ServerTickEvents.END_SERVER_TICK.register(s -> s.getPlayerList().getPlayers().forEach(Poderes::tick));
        ServerTickEvents.END_WORLD_TICK.register(Despertar::tick);
        ServerLifecycleEvents.SERVER_STOPPED.register(s -> Despertar.olvida());
        ServerPlayNetworking.registerGlobalReceiver(CASCO, (s, p, h, b, r) -> s.execute(() -> Poderes.cambiaModo(p)));
        UseItemCallback.EVENT.register(TrajeMod::botella);
    }

    private static void pieza(String nombre, EquipmentSlot casilla) {
        PIEZAS.put(nombre, Registry.register(Registry.ITEM, id(nombre), new PiezaTraje(casilla)));
    }

    /** La botella de oxígeno de Ad Astra solo rellena sus propios trajes: aquí, también la pechera. */
    public static InteractionResultHolder<ItemStack> botella(Player p, Level nivel, InteractionHand mano) {
        ItemStack s = p.getItemInHand(mano);
        if (nivel.isClientSide || p.isSpectator() || !(s.getItem() instanceof OxygenTankItem) || !Poderes.lleva(p, EquipmentSlot.CHEST)) return InteractionResultHolder.pass(s);
        Storage<FluidVariant> de = ContainerItemContext.ofPlayerHand(p, mano).find(FluidStorage.ITEM);
        Storage<FluidVariant> a = ContainerItemContext.ofPlayerSlot(p, PlayerInventoryStorage.of(p).getSlot(PECHO)).find(FluidStorage.ITEM);
        if (de == null || a == null || StorageUtil.move(de, a, f -> true, Long.MAX_VALUE, null) <= 0) return InteractionResultHolder.pass(s);
        return InteractionResultHolder.consume(p.getItemInHand(mano));
    }
}

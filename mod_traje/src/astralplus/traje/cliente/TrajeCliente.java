package astralplus.traje.cliente;

import astralplus.traje.PiezaTraje;
import astralplus.traje.TrajeMod;
import com.mojang.blaze3d.platform.InputConstants;
import net.fabricmc.api.ClientModInitializer;
import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import net.fabricmc.fabric.api.client.keybinding.v1.KeyBindingHelper;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayNetworking;
import net.fabricmc.fabric.api.networking.v1.PacketByteBufs;
import net.minecraft.client.KeyMapping;
import software.bernie.geckolib3.renderers.geo.GeoArmorRenderer;

public class TrajeCliente implements ClientModInitializer {
    @Override
    public void onInitializeClient() {
        GeoArmorRenderer.registerArmorRenderer(new TrajeRenderer(), TrajeMod.PIEZAS.values().toArray(PiezaTraje[]::new));
        KeyMapping tecla = KeyBindingHelper.registerKeyBinding(new KeyMapping(TrajeMod.TECLA, InputConstants.KEY_Y, "key.categories." + TrajeMod.ID));
        ClientTickEvents.END_CLIENT_TICK.register(j -> {
            while (tecla.consumeClick()) if (j.player != null) ClientPlayNetworking.send(TrajeMod.CASCO, PacketByteBufs.empty());
        });
    }
}

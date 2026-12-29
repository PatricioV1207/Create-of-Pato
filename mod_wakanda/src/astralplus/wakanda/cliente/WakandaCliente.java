package astralplus.wakanda.cliente;

import astralplus.wakanda.Taladro;
import astralplus.wakanda.WakandaMod;
import net.fabricmc.api.ClientModInitializer;
import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import net.fabricmc.fabric.api.client.model.ModelLoadingRegistry;
import net.fabricmc.fabric.api.client.rendering.v1.BuiltinItemRendererRegistry;
import net.minecraft.client.Minecraft;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;

public class WakandaCliente implements ClientModInitializer {
    /** De 0 (no hay mena cerca) a 1 (la tienes al lado). */
    static float cerca;
    private static int reloj, sonido;

    @Override
    public void onInitializeClient() {
        ModelLoadingRegistry.INSTANCE.registerModelProvider((r, pide) -> TaladroDibujo.MODELOS.forEach(pide));
        BuiltinItemRendererRegistry.INSTANCE.register(WakandaMod.TALADRO, new TaladroDibujo());
        BuiltinItemRendererRegistry.INSTANCE.register(WakandaMod.INCOMPLETO, new TaladroDibujo());
        ClientTickEvents.END_CLIENT_TICK.register(WakandaCliente::busca);
        ClientTickEvents.END_CLIENT_TICK.register(c -> {
            if (c.level != null && !c.isPaused()) Giro.avanza(c.level);
        });
    }

    /** Con el taladro en la mano, zumba y tiembla si hay una mena cerca: más seguido y más agudo cuanto más cerca. */
    private static void busca(Minecraft c) {
        if (c.level == null || c.player == null || !c.player.getMainHandItem().is(WakandaMod.TALADRO)) {
            cerca = 0;
            return;
        }
        if (c.isPaused()) return;
        if (++reloj % 10 == 0) {
            double d = Taladro.distanciaMena(c.level, c.player.blockPosition(), Taladro.ALCANCE);
            cerca = d < 0 ? 0 : (float) (1 - d / (Taladro.ALCANCE + 1));
        }
        if (cerca > 0 && --sonido <= 0) {
            sonido = Math.round(40 - 30 * cerca);
            c.level.playLocalSound(c.player.getX(), c.player.getEyeY(), c.player.getZ(), SoundEvents.NOTE_BLOCK_DIDGERIDOO, SoundSource.PLAYERS, .35f, .5f + .8f * cerca, false);
        }
    }
}

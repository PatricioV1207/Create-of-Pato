package astralplus.wakanda.mixin;

import astralplus.wakanda.WakandaMod;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.MultiPlayerGameMode;
import net.minecraft.core.BlockPos;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** Con el clic pulsado, el taladro rompe 10 bloques por segundo. Sin esto serían 20, y con 100 usos se gastaría en 5 segundos.
 * method_2899 es destroyBlock, y field_3716, la espera hasta el siguiente bloque. */
@Mixin(value = MultiPlayerGameMode.class, remap = false)
public abstract class RitmoMixin {
    @Shadow
    private int field_3716;

    @Inject(method = "method_2899", at = @At("RETURN"))
    private void astralplus_ritmo(BlockPos q, CallbackInfoReturnable<Boolean> r) {
        var p = Minecraft.getInstance().player;
        if (r.getReturnValueZ() && p != null && p.getMainHandItem().is(WakandaMod.TALADRO)) field_3716 = 1;
    }
}

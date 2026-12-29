package astralplus.wakanda.mixin;

import astralplus.wakanda.WakandaMod;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.world.entity.LivingEntity;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** En tercera persona, los brazos tampoco dan golpes de pico con el taladro. method_29353 es setupAttackAnimation. */
@Mixin(value = HumanoidModel.class, remap = false)
public abstract class GolpeMixin {
    @Inject(method = "method_29353", at = @At("HEAD"), cancellable = true)
    private void astralplus_sinGolpe(LivingEntity e, float t, CallbackInfo ci) {
        if (WakandaMod.esTaladro(e.getMainHandItem())) ci.cancel();
    }
}

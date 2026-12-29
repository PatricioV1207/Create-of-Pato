package astralplus.traje.mixin;

import astralplus.traje.Poderes;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** Los nombres method_… son los internos de LivingEntity: getDamageAfterMagicAbsorb, hurt y causeFallDamage. */
@Mixin(value = LivingEntity.class, remap = false)
public abstract class GolpesMixin {
    @Inject(method = "method_6036", at = @At("RETURN"), cancellable = true)
    private void astralplus_reduce(DamageSource s, float dano, CallbackInfoReturnable<Float> ci) {
        ci.setReturnValue(Poderes.reducido((LivingEntity) (Object) this, s, ci.getReturnValueF()));
    }

    @Inject(method = "method_5643", at = @At("RETURN"))
    private void astralplus_golpe(DamageSource s, float dano, CallbackInfoReturnable<Boolean> ci) {
        if (ci.getReturnValueZ()) Poderes.golpe((LivingEntity) (Object) this, s, dano);
    }

    @Inject(method = "method_5747", at = @At("HEAD"), cancellable = true)
    private void astralplus_caida(float altura, float cuanto, DamageSource s, CallbackInfoReturnable<Boolean> ci) {
        if (Poderes.lleva((LivingEntity) (Object) this, EquipmentSlot.FEET)) ci.setReturnValue(false);
    }
}

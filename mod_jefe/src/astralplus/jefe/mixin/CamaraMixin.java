package astralplus.jefe.mixin;

import astralplus.jefe.cliente.JefeCliente;
import net.minecraft.client.Camera;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.level.BlockGetter;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** La cámara tiembla con los golpes fuertes. Los nombres method_… son los internos de Camera: setup, getXRot, getYRot y setRotation. */
@Mixin(value = Camera.class, remap = false)
public abstract class CamaraMixin {
    @Shadow
    public abstract float method_19329();

    @Shadow
    public abstract float method_19330();

    @Shadow
    protected abstract void method_19325(float giro, float altura);

    @Inject(method = "method_19321", at = @At("TAIL"))
    private void astralplus_tiembla(BlockGetter nivel, Entity quien, boolean fuera, boolean espejo, float parcial, CallbackInfo ci) {
        float a = JefeCliente.sacude(parcial, 0), b = JefeCliente.sacude(parcial, 2);
        if (a != 0 || b != 0) method_19325(method_19330() + a, method_19329() + b);
    }
}

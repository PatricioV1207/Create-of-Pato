package astralplus.traje.mixin;

import astralplus.traje.Despertar;
import net.minecraft.world.entity.item.ItemEntity;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** Los objetos tirados en el suelo. method_5773 es tick. */
@Mixin(value = ItemEntity.class, remap = false)
public abstract class SueltoMixin {
    @Inject(method = "method_5773", at = @At("HEAD"))
    private void astralplus_mira(CallbackInfo ci) {
        ItemEntity yo = (ItemEntity) (Object) this;
        if (!yo.isAlive()) return;
        if (Despertar.revisa(yo.level, yo.position(), yo.getItem())) yo.discard();
        else if (Despertar.cuenta(yo.getItem())) yo.setUnlimitedLifetime(); // si no, desaparecería a los 5 minutos sin explotar
    }
}

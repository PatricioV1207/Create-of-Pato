package astralplus.traje.mixin;

import astralplus.traje.Despertar;
import com.simibubi.create.content.processing.sequenced.SequencedAssemblyRecipe;
import net.minecraft.world.item.ItemStack;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** Cada paso de un montaje de Create: el objeto que sale pierde los datos del que entra, y aquí se le pasa la cuenta atrás. */
@Pseudo
@Mixin(value = SequencedAssemblyRecipe.class, remap = false)
public abstract class RecetaMixin {
    @Inject(method = "advance", at = @At("RETURN"), cancellable = true)
    private void astralplus_paso(ItemStack antes, CallbackInfoReturnable<ItemStack> ci) {
        ItemStack sale = ci.getReturnValue().copy();
        Despertar.paso(antes, sale);
        ci.setReturnValue(sale);
    }
}

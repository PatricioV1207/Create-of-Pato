package astralplus.traje.mixin;

import astralplus.traje.PiezaTraje;
import net.minecraft.world.inventory.CraftingContainer;
import net.minecraft.world.item.crafting.ArmorDyeRecipe;
import net.minecraft.world.level.Level;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** El Jet Suit cuenta como armadura que se tiñe, pero al traje no se le notaría: que no gaste tintes. */
@Mixin(value = ArmorDyeRecipe.class, remap = false)
public abstract class TinteMixin {
    @Inject(method = "method_17701", at = @At("HEAD"), cancellable = true)
    private void astralplus_no_se_tine(CraftingContainer mesa, Level nivel, CallbackInfoReturnable<Boolean> ci) {
        for (int i = 0; i < mesa.getContainerSize(); i++) if (mesa.getItem(i).getItem() instanceof PiezaTraje) ci.setReturnValue(false);
    }
}

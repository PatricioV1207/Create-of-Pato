package astralplus.traje.mixin;

import astralplus.traje.Despertar;
import com.simibubi.create.content.kinetics.belt.transport.TransportedItemStack;
import com.simibubi.create.content.logistics.depot.DepotBehaviour;
import com.simibubi.create.foundation.blockEntity.behaviour.BlockEntityBehaviour;
import net.minecraft.world.phys.Vec3;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** Lo que hay sobre un depósito de Create. Se mira en cada tick y también nada más trabajarlo, antes de que un embudo se lo lleve. */
@Pseudo
@Mixin(value = DepotBehaviour.class, remap = false)
public abstract class DepositoMixin {
    @Shadow
    TransportedItemStack heldItem;

    @Inject(method = {"tick()V", "applyToAllItems"}, at = {@At("HEAD"), @At("RETURN")})
    private void astralplus_mira(CallbackInfo ci) {
        if (heldItem == null) return;
        BlockEntityBehaviour yo = (BlockEntityBehaviour) (Object) this;
        if (yo.getWorld() != null && Despertar.revisa(yo.getWorld(), Vec3.atCenterOf(yo.getPos()).add(0, .5, 0), heldItem.stack)) heldItem = null;
    }
}

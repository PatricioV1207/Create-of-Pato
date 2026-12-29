package astralplus.traje.mixin;

import astralplus.traje.Despertar;
import com.simibubi.create.content.kinetics.belt.transport.TransportedItemStack;
import com.simibubi.create.content.logistics.depot.DepotBehaviour;
import com.simibubi.create.foundation.blockEntity.behaviour.BlockEntityBehaviour;
import io.github.fabricators_of_create.porting_lib.transfer.item.ItemStackHandler;
import net.minecraft.world.item.ItemStack;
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
    @Shadow
    ItemStackHandler processingOutputBuffer; // si se pone un montón, el que ya ha trabajado queda apartado aquí

    @Inject(method = {"tick()V", "applyToAllItems"}, at = {@At("HEAD"), @At("RETURN")})
    private void astralplus_mira(CallbackInfo ci) {
        BlockEntityBehaviour yo = (BlockEntityBehaviour) (Object) this;
        if (yo.getWorld() == null || yo.getWorld().isClientSide) return;
        Vec3 donde = Vec3.atCenterOf(yo.getPos()).add(0, .5, 0);
        if (heldItem != null && Despertar.revisa(yo.getWorld(), donde, heldItem.stack)) heldItem = null;
        for (int i = 0; i < processingOutputBuffer.getSlots(); i++) {
            ItemStack s = processingOutputBuffer.getStackInSlot(i);
            if (!s.hasTag()) continue;
            ItemStack q = s.copy();
            if (Despertar.revisa(yo.getWorld(), donde, q)) q = ItemStack.EMPTY;
            if (!ItemStack.matches(s, q)) processingOutputBuffer.setStackInSlot(i, q);
        }
    }
}

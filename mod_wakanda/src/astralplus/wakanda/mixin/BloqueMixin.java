package astralplus.wakanda.mixin;

import astralplus.wakanda.WakandaMod;
import net.minecraft.core.BlockPos;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** Con el taladro, cualquier bloque se rompe en el primer golpe, también los irrompibles. method_26165 es getDestroyProgress. */
@Mixin(value = BlockBehaviour.BlockStateBase.class, remap = false)
public abstract class BloqueMixin {
    @Inject(method = "method_26165", at = @At("RETURN"), cancellable = true)
    private void astralplus_deUnGolpe(Player p, BlockGetter m, BlockPos q, CallbackInfoReturnable<Float> r) {
        if (WakandaMod.deUnGolpe((BlockState) (Object) this, p)) r.setReturnValue(1f);
    }
}

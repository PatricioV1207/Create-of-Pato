package astralplus.wakanda.mixin;

import astralplus.wakanda.WakandaMod;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.client.renderer.entity.player.PlayerRenderer;
import net.minecraft.world.InteractionHand;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** El taladro se lleva con las dos manos y apuntando a donde se mira, como una ballesta cargada. method_4210 es getArmPose. */
@Mixin(value = PlayerRenderer.class, remap = false)
public abstract class BrazoMixin {
    @Inject(method = "method_4210", at = @At("HEAD"), cancellable = true)
    private static void astralplus_postura(AbstractClientPlayer p, InteractionHand mano, CallbackInfoReturnable<HumanoidModel.ArmPose> r) {
        if (WakandaMod.esTaladro(p.getItemInHand(mano))) r.setReturnValue(HumanoidModel.ArmPose.CROSSBOW_HOLD);
    }
}

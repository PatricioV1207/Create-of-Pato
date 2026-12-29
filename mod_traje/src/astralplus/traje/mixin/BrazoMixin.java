package astralplus.traje.mixin;

import astralplus.traje.PiezaTraje;
import astralplus.traje.cliente.TrajeRenderer;
import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.model.PlayerModel;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.player.PlayerRenderer;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.item.ItemStack;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** El brazo en primera persona. Tiene que ir antes que el de Ad Astra (por eso la prioridad baja): el suyo pintaría el brazo
 *  del traje espacial. Los nombres method_… son renderRightHand y renderLeftHand. */
@Mixin(value = PlayerRenderer.class, remap = false, priority = 500)
public abstract class BrazoMixin {
    @Inject(method = "method_4220", at = @At("HEAD"), cancellable = true)
    private void astralplus_derecho(PoseStack m, MultiBufferSource b, int luz, AbstractClientPlayer p, CallbackInfo ci) {
        astralplus_brazo(m, b, luz, p, true, ci);
    }

    @Inject(method = "method_4221", at = @At("HEAD"), cancellable = true)
    private void astralplus_izquierdo(PoseStack m, MultiBufferSource b, int luz, AbstractClientPlayer p, CallbackInfo ci) {
        astralplus_brazo(m, b, luz, p, false, ci);
    }

    private void astralplus_brazo(PoseStack m, MultiBufferSource b, int luz, AbstractClientPlayer p, boolean derecho, CallbackInfo ci) {
        ItemStack s = p.getItemBySlot(EquipmentSlot.CHEST);
        if (!(s.getItem() instanceof PiezaTraje)) return;
        ci.cancel();
        PlayerModel<AbstractClientPlayer> j = ((PlayerRenderer) (Object) this).getModel();
        j.attackTime = 0;
        j.crouching = false;
        j.swimAmount = 0;
        j.setupAnim(p, 0, 0, 0, 0, 0);
        (derecho ? j.rightArm : j.leftArm).xRot = 0;
        TrajeRenderer.brazo(m, b, s, p, luz, j, derecho);
    }
}

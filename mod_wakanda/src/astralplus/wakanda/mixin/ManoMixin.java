package astralplus.wakanda.mixin;

import astralplus.wakanda.WakandaMod;
import astralplus.wakanda.cliente.Giro;
import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.client.renderer.ItemInHandRenderer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.block.model.ItemTransforms.TransformType;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.ItemStack;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.ModifyVariable;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** Quién lleva el taladro, y sin el golpe de pico en primera persona: un taladro empuja. method_3233 es renderItem y method_3228, renderArmWithItem. */
@Mixin(value = ItemInHandRenderer.class, remap = false)
public abstract class ManoMixin {
    @Inject(method = "method_3233", at = @At("HEAD"))
    private void astralplus_quien(LivingEntity e, ItemStack o, TransformType d, boolean zurda, PoseStack p, MultiBufferSource b, int luz, CallbackInfo ci) {
        Giro.quien = e;
    }

    @Inject(method = "method_3233", at = @At("RETURN"))
    private void astralplus_nadie(LivingEntity e, ItemStack o, TransformType d, boolean zurda, PoseStack p, MultiBufferSource b, int luz, CallbackInfo ci) {
        Giro.quien = null;
    }

    @ModifyVariable(method = "method_3228", at = @At("HEAD"), ordinal = 2, argsOnly = true)
    private float astralplus_sinGolpe(float golpe, AbstractClientPlayer j, float parcial, float altura, InteractionHand mano, float mismo, ItemStack o, float saca, PoseStack p, MultiBufferSource b, int luz) {
        return WakandaMod.esTaladro(o) ? 0 : golpe;
    }
}

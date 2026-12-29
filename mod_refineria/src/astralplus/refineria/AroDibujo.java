package astralplus.refineria;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Vector3f;
import net.fabricmc.fabric.api.transfer.v1.fluid.FluidVariant;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.blockentity.BlockEntityRenderer;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.core.Direction;
import net.minecraft.resources.ResourceLocation;

/**
 * El aro del ducto, del color del líquido que hay en su depósito. Sin líquido se ve el del modelo, que es de metal.
 * No usa el tinte normal de los bloques porque Sodium lo mezcla con el de los bloques vecinos.
 */
public class AroDibujo implements BlockEntityRenderer<DuctoEntidad> {
    private static final ResourceLocation TEXTURA = new ResourceLocation(RefineriaMod.ID, "textures/block/ducto_aro.png");
    private static final float Z = 1 + .65f / 16; // un pelo por delante de la boca

    @Override
    public void render(DuctoEntidad e, float parcial, PoseStack pila, MultiBufferSource b, int luz, int capa) {
        DepositoEntidad d = RefineriaMod.DUCTO.deposito(e.getLevel(), e.getBlockPos(), e.getBlockState());
        FluidVariant v = d == null ? FluidVariant.blank() : d.tanque.variant;
        if (v.isBlank()) return;
        Direction frente = e.getBlockState().getValue(Pieza.FRENTE);
        int c = ColorLiquido.de(v, e.getLevel(), e.getBlockPos());
        // El tono medio de la textura es 204 de 255, y Minecraft oscurece los lados de los bloques según a dónde miran
        float k = 255 / 204f * (frente.getAxis() == Direction.Axis.Z ? .8f : .6f);
        int[] rgb = new int[3];
        for (int i = 0; i < 3; i++) rgb[i] = Math.min(255, Math.round((c >> 16 - 8 * i & 255) * k));
        pila.pushPose();
        pila.translate(.5, 0, .5);
        pila.mulPose(Vector3f.YP.rotationDegrees(-90 * frente.get2DDataValue()));
        pila.translate(-.5, 0, -.5);
        VertexConsumer q = b.getBuffer(RenderType.entityCutout(TEXTURA));
        PoseStack.Pose m = pila.last();
        for (int i = 0; i < 4; i++) {
            int u = i == 1 || i == 2 ? 1 : 0, w = i < 2 ? 1 : 0;
            q.vertex(m.pose(), .5f + u, 1 - w, Z).color(rgb[0], rgb[1], rgb[2], 255).uv(u, w).overlayCoords(OverlayTexture.NO_OVERLAY).uv2(luz).normal(m.normal(), 0, 1, 0).endVertex();
        }
        pila.popPose();
    }
}

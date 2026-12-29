package astralplus.refineria;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Vector3f;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.blockentity.BlockEntityRenderer;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.ResourceLocation;

/** El cristal del núcleo: dos puntas de 8 caras que giran despacio y brillan a oscuras. */
public class NucleoDibujo implements BlockEntityRenderer<CamaraEntidad> {
    private static final ResourceLocation[] TEXTURAS = new ResourceLocation[4]; // sin mejora y con cada una de las tres

    static {
        for (int i = 0; i < 4; i++) TEXTURAS[i] = new ResourceLocation(RefineriaMod.ID, "textures/block/nucleo" + (i == 0 ? "" : "_" + i) + ".png");
    }

    private static final float LARGO = .54f, ANCHO = .55f, PUNTA = .06f;

    @Override
    public void render(CamaraEntidad e, float parcial, PoseStack pila, MultiBufferSource b, int luz, int capa) {
        // Parado da una vuelta en 18 segundos. Trabajando gira más deprisa cuanto mejor es la tarjeta, y vibra.
        double ahora = e.getLevel().getGameTime() + (double) parcial, paso = Math.max(0, Math.min(20, ahora - e.visto));
        e.visto = ahora;
        e.giro = (e.giro + paso * (e.trabaja ? 3 * Reparto.PASO[e.nivel] : 1)) % 360;
        double giro = e.giro, vibra = e.trabaja ? .012 * Math.sin(ahora * 2.6) : 0;
        pila.pushPose();
        pila.translate(.5, .5, .5);
        pila.mulPose(Vector3f.YP.rotationDegrees(-90 * e.getBlockState().getValue(Pieza.FRENTE).get2DDataValue()));
        pila.translate(.5 + vibra, 0, 0); // al centro de la cámara
        VertexConsumer q = b.getBuffer(RenderType.entityCutoutNoCull(TEXTURAS[e.nivel]));
        PoseStack.Pose m = pila.last();
        double k = 1 / Math.cos(Math.PI / 8), g = Math.toRadians(giro);
        for (int i = 0; i < 8; i++) {
            double a0 = g + Math.PI / 4 * i, a1 = a0 + Math.PI / 4;
            int c = (int) (255 * (.86 + .14 * Math.sin(a0 + Math.PI / 8))); // cada cara, un poco más clara cuando mira arriba
            for (int s = -1; s <= 1; s += 2) {
                punto(q, m, s * LARGO, PUNTA * k, a0, .22f, 0, c);
                punto(q, m, s * LARGO, PUNTA * k, a1, .28f, 0, c);
                punto(q, m, 0, ANCHO * k, a1, .5f, .73f, c);
                punto(q, m, 0, ANCHO * k, a0, 0, .73f, c);
            }
        }
        pila.popPose();
    }

    private static void punto(VertexConsumer q, PoseStack.Pose m, float x, double r, double a, float u, float v, int c) {
        q.vertex(m.pose(), x, (float) (r * Math.sin(a)), (float) (r * Math.cos(a))).color(c, c, c, 255).uv(u, v).overlayCoords(OverlayTexture.NO_OVERLAY).uv2(LightTexture.FULL_BRIGHT).normal(m.normal(), 0, 1, 0).endVertex();
    }
}

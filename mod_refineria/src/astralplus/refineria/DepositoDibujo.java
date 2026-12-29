package astralplus.refineria;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Vector3f;
import net.fabricmc.fabric.api.transfer.v1.client.fluid.FluidVariantRendering;
import net.fabricmc.fabric.api.transfer.v1.fluid.FluidVariant;
import net.fabricmc.fabric.api.transfer.v1.fluid.FluidVariantAttributes;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.blockentity.BlockEntityRenderer;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.client.renderer.texture.TextureAtlas;
import net.minecraft.client.renderer.texture.TextureAtlasSprite;

/** Dibuja el líquido con su propia textura, su color y su brillo, y con la altura que toca según la cantidad. */
public class DepositoDibujo implements BlockEntityRenderer<DepositoEntidad> {
    private static final float P = 1 / 16f, R = 11 * P, SUELO = 3 * P, TECHO = 13 * P; // de aro a aro: justo lo que se ve por la ventana

    /** Altura del líquido, en bloques, para una parte de 0 a 1. */
    static float altura(float parte) {
        return SUELO + (TECHO - SUELO) * parte;
    }

    @Override
    public void render(DepositoEntidad e, float parcial, PoseStack pila, MultiBufferSource b, int luz, int capa) {
        FluidVariant v = e.tanque.variant;
        float real = e.tanque.amount / (float) DepositoEntidad.CAPACIDAD;
        double ahora = e.getLevel().getGameTime() + (double) parcial;
        if (e.nivel < 0) e.nivel = real;
        if (!v.isBlank()) {
            if (!v.equals(e.pintado) && !e.pintado.isBlank()) e.nivel = 0; // otro líquido: no hereda el nivel del anterior
            e.pintado = v;
        }
        e.nivel += (real - e.nivel) * (float) (1 - Math.pow(.7, Math.max(0, Math.min(20, ahora - e.visto))));
        if (Math.abs(real - e.nivel) < .0005f) e.nivel = real;
        e.visto = ahora;
        if (e.nivel <= 0 || e.pintado.isBlank()) return;
        v = e.pintado;
        TextureAtlasSprite t = FluidVariantRendering.getSprite(v);
        if (t == null) return;
        int c = FluidVariantRendering.getColor(v, e.getLevel(), e.getBlockPos());
        if (c >>> 24 == 0) c |= 0xFF000000;
        luz = LightTexture.pack(Math.max(LightTexture.block(luz), FluidVariantAttributes.getLuminance(v)), LightTexture.sky(luz));

        pila.pushPose();
        pila.translate(.5, 0, .5);
        pila.mulPose(Vector3f.YP.rotationDegrees(-90 * e.getBlockState().getValue(Pieza.FRENTE).get2DDataValue()));
        pila.translate(.5, 0, 0); // al centro de las dos celdas
        VertexConsumer q = b.getBuffer(RenderType.entityTranslucentCull(TextureAtlas.LOCATION_BLOCKS));
        PoseStack.Pose m = pila.last();
        float y = altura(e.nivel), lado = 2 * R * (float) Math.tan(Math.PI / 8);
        float[] x = new float[9], z = new float[9];
        for (int i = 0; i < 9; i++) {
            double a = Math.PI / 4 * i + Math.PI / 8;
            x[i] = (float) (R / Math.cos(Math.PI / 8) * Math.cos(a));
            z[i] = (float) (R / Math.cos(Math.PI / 8) * Math.sin(a));
        }
        float u0 = t.getU(8 - 8 * lado), u1 = t.getU(8 + 8 * lado);
        for (int i = 0; i < 8; i++) {
            float v0 = t.getV(16 - 16 * (y - SUELO)), v1 = t.getV(16);
            punto(q, m, x[i], y, z[i], u0, v0, c, luz);
            punto(q, m, x[i + 1], y, z[i + 1], u1, v0, c, luz);
            punto(q, m, x[i + 1], SUELO, z[i + 1], u1, v1, c, luz);
            punto(q, m, x[i], SUELO, z[i], u0, v1, c, luz);
        }
        // La superficie mide más de un bloque: se parte en las cuatro casillas para no estirar la textura
        for (int i = 0; i < 4; i++) {
            float sx = i % 2 == 0 ? 1 : -1, sz = i < 2 ? 1 : -1, w = lado / 2;
            float[][] f = {{0, 0}, {R, 0}, {R, w}, {w, R}, {0, R}};
            int[][] caras = {{0, 1, 2, 3}, {0, 3, 4, 4}};
            for (int[] k : caras) for (int n = 0; n < 4; n++) {
                float[] g = f[k[sx * sz > 0 ? 3 - n : n]];
                punto(q, m, g[0] * sx, y, g[1] * sz, t.getU(sx > 0 ? 16 * g[0] : 16 - 16 * g[0]), t.getV(sz > 0 ? 16 * g[1] : 16 - 16 * g[1]), c, luz);
            }
        }
        pila.popPose();
    }

    private static void punto(VertexConsumer q, PoseStack.Pose m, float x, float y, float z, float u, float v, int c, int luz) {
        // Todas las caras con la luz de arriba: así ningún lado se oscurece y se ve el color exacto del líquido
        q.vertex(m.pose(), x, y, z).color(c >> 16 & 255, c >> 8 & 255, c & 255, c >>> 24).uv(u, v).overlayCoords(OverlayTexture.NO_OVERLAY).uv2(luz).normal(m.normal(), 0, 1, 0).endVertex();
    }
}

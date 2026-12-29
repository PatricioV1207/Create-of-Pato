package astralplus.jefe.cliente;

import astralplus.jefe.Guardian;
import astralplus.jefe.JefeMod;
import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.ResourceLocation;
import software.bernie.geckolib3.renderers.geo.GeoEntityRenderer;
import software.bernie.geckolib3.renderers.geo.GeoLayerRenderer;

public class GuardianRenderer extends GeoEntityRenderer<Guardian> {
    static final ResourceLocation BRILLO = JefeMod.id("textures/entity/guardian_brillo.png");

    public GuardianRenderer(EntityRendererProvider.Context c) {
        super(c, new GuardianModelo());
        shadowRadius = 1.3f;
        addLayer(new Brillo(this));
    }

    @Override
    public void render(Guardian g, float giro, float parcial, PoseStack m, MultiBufferSource b, int luz) {
        m.pushPose();
        m.scale(Guardian.ESCALA, Guardian.ESCALA, Guardian.ESCALA);
        super.render(g, giro, parcial, m, b, luz);
        m.popPose();
    }

    @Override
    protected float getDeathMaxRotation(Guardian g) {
        return 0;
    }

    @Override
    public int getOverlay(Guardian g, float u) {
        return g.isDeadOrDying() ? OverlayTexture.NO_OVERLAY : super.getOverlay(g, u);
    }

    /** Ojos, núcleo, líneas y filo: brillan a oscuras, más o menos según lo que esté haciendo. */
    static class Brillo extends GeoLayerRenderer<Guardian> {
        private final GuardianRenderer quien;

        Brillo(GuardianRenderer r) {
            super(r);
            quien = r;
        }

        @Override
        public void render(PoseStack m, MultiBufferSource b, int luz, Guardian g, float a, float c, float parcial, float edad, float y, float x) {
            float f = g.brillo(parcial);
            RenderType t = RenderType.eyes(BRILLO);
            for (float v = Math.min(1, f * .8f); v > .01f; v = v == Math.min(1, f * .8f) && f > 1.25f ? Math.min(.9f, f - 1.25f) : 0) {
                quien.render(getEntityModel().getModel(GuardianModelo.MODELO), g, parcial, t, m, b, b.getBuffer(t), 15728640, OverlayTexture.NO_OVERLAY, v, v, v, 1);
            }
        }
    }
}

package astralplus.jefe.cliente;

import astralplus.jefe.Guardian;
import astralplus.jefe.JefeMod;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Vector3f;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.Entity;
import software.bernie.geckolib3.geo.render.built.GeoModel;
import software.bernie.geckolib3.model.provider.GeoModelProvider;
import software.bernie.geckolib3.renderers.geo.IGeoRenderer;
import software.bernie.geckolib3.resource.GeckoLibCache;

/** Dibuja un modelo de GeckoLib que no se anima: el trono y la lanza suelta. */
public class PiezaRenderer<T extends Entity> extends EntityRenderer<T> {
    public interface Postura<T> {
        void pon(T e, float parcial, PoseStack m);
    }

    private final ResourceLocation modelo, textura, brillo;
    private final Postura<T> postura;
    private final Pintor pintor = new Pintor();

    public PiezaRenderer(EntityRendererProvider.Context c, String modelo, String textura, Postura<T> postura) {
        super(c);
        this.modelo = JefeMod.id("geo/" + modelo + ".geo.json");
        this.textura = JefeMod.id("textures/entity/" + textura + ".png");
        this.brillo = JefeMod.id("textures/entity/" + textura + "_brillo.png");
        this.postura = postura;
    }

    @Override
    public void render(T e, float giro, float parcial, PoseStack m, MultiBufferSource b, int luz) {
        GeoModel g = GeckoLibCache.getInstance().getGeoModels().get(modelo);
        if (g == null) return;
        m.pushPose();
        m.mulPose(Vector3f.YP.rotationDegrees(180 - e.getViewYRot(parcial)));
        postura.pon(e, parcial, m);
        m.scale(Guardian.ESCALA, Guardian.ESCALA, Guardian.ESCALA);
        RenderType t = RenderType.entityCutoutNoCull(textura), o = RenderType.eyes(brillo);
        pintor.render(g, e, parcial, t, m, b, b.getBuffer(t), luz, OverlayTexture.NO_OVERLAY, 1, 1, 1, 1);
        pintor.render(g, e, parcial, o, m, b, b.getBuffer(o), 15728640, OverlayTexture.NO_OVERLAY, .8f, .8f, .8f, 1);
        m.popPose();
    }

    @Override
    public ResourceLocation getTextureLocation(T e) {
        return textura;
    }

    private static final class Pintor implements IGeoRenderer<Object> {
        private MultiBufferSource b;

        @Override
        public MultiBufferSource getCurrentRTB() {
            return b;
        }

        @Override
        public void setCurrentRTB(MultiBufferSource b) {
            this.b = b;
        }

        @Override
        public GeoModelProvider<?> getGeoModelProvider() {
            return null;
        }

        @Override
        public ResourceLocation getTextureLocation(Object o) {
            return null;
        }
    }
}

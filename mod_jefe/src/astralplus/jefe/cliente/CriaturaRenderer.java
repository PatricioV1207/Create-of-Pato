package astralplus.jefe.cliente;

import astralplus.jefe.JefeMod;
import astralplus.jefe.mobs.Criatura;
import astralplus.jefe.mobs.Especie;
import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import software.bernie.geckolib3.core.event.predicate.AnimationEvent;
import software.bernie.geckolib3.core.processor.IBone;
import software.bernie.geckolib3.model.AnimatedGeoModel;
import software.bernie.geckolib3.renderers.geo.GeoEntityRenderer;
import software.bernie.geckolib3.renderers.geo.GeoLayerRenderer;

/** Dibuja cualquier mob de Wakanda: su modelo, la cabeza que sigue al jugador y las partes que brillan a oscuras. */
public class CriaturaRenderer extends GeoEntityRenderer<Criatura> {
    public CriaturaRenderer(EntityRendererProvider.Context c, Especie e) {
        super(c, new Modelo(e));
        shadowRadius = Math.min(1.3f, e.ancho * .55f);
        addLayer(new Brillo(this, e));
    }

    static class Modelo extends AnimatedGeoModel<Criatura> {
        private final ResourceLocation modelo, textura, animaciones;

        Modelo(Especie e) {
            modelo = JefeMod.id("geo/" + e.archivo + ".geo.json");
            textura = JefeMod.id("textures/entity/" + e.archivo + ".png");
            animaciones = JefeMod.id("animations/" + e.archivo + ".animation.json");
        }

        @Override
        public ResourceLocation getModelLocation(Criatura c) {
            return modelo;
        }

        @Override
        public ResourceLocation getTextureLocation(Criatura c) {
            return textura;
        }

        @Override
        public ResourceLocation getAnimationFileLocation(Criatura c) {
            return animaciones;
        }

        @Override
        public void setCustomAnimations(Criatura c, int id, AnimationEvent e) {
            super.setCustomAnimations(c, id, e);
            IBone cabeza = getAnimationProcessor().getBone("cabeza");
            if (cabeza == null || c.accion() != null || c.isDeadOrDying()) return;
            float p = e.getPartialTick(), y = Mth.wrapDegrees(Mth.rotLerp(p, c.yHeadRotO, c.yHeadRot) - Mth.rotLerp(p, c.yBodyRotO, c.yBodyRot)), tope = c.especie.guarda() ? 50 : 25;
            cabeza.setRotationY(cabeza.getRotationY() - (float) Math.toRadians(Mth.clamp(y, -tope, tope)));
            cabeza.setRotationX(cabeza.getRotationX() - (float) Math.toRadians(Mth.clamp(c.getViewXRot(p), -20, 20)));
        }
    }

    static class Brillo extends GeoLayerRenderer<Criatura> {
        private final CriaturaRenderer quien;
        private final ResourceLocation modelo;
        private final RenderType tipo;

        Brillo(CriaturaRenderer r, Especie e) {
            super(r);
            quien = r;
            modelo = JefeMod.id("geo/" + e.archivo + ".geo.json");
            tipo = RenderType.eyes(JefeMod.id("textures/entity/" + e.archivo + "_brillo.png"));
        }

        @Override
        public void render(PoseStack m, MultiBufferSource b, int luz, Criatura c, float a, float d, float parcial, float edad, float y, float x) {
            quien.render(getEntityModel().getModel(modelo), c, parcial, tipo, m, b, b.getBuffer(tipo), 15728640, OverlayTexture.NO_OVERLAY, .75f, .75f, .75f, 1);
        }
    }
}

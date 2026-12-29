package astralplus.jefe.cliente;

import astralplus.jefe.Guardian;
import astralplus.jefe.JefeMod;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import software.bernie.geckolib3.core.event.predicate.AnimationEvent;
import software.bernie.geckolib3.core.processor.IBone;
import software.bernie.geckolib3.model.AnimatedGeoModel;

public class GuardianModelo extends AnimatedGeoModel<Guardian> {
    static final ResourceLocation MODELO = JefeMod.id("geo/guardian.geo.json"), TEXTURA = JefeMod.id("textures/entity/guardian.png"), ANIMACIONES = JefeMod.id("animations/guardian.animation.json");

    @Override
    public ResourceLocation getModelLocation(Guardian g) {
        return MODELO;
    }

    @Override
    public ResourceLocation getTextureLocation(Guardian g) {
        return TEXTURA;
    }

    @Override
    public ResourceLocation getAnimationFileLocation(Guardian g) {
        return ANIMACIONES;
    }

    @Override
    public void setCustomAnimations(Guardian g, int id, AnimationEvent e) {
        super.setCustomAnimations(g, id, e);
        IBone lanza = getAnimationProcessor().getBone("lanza"), cabeza = getAnimationProcessor().getBone("cabeza");
        if (lanza != null) lanza.setHidden(!g.conLanza());
        if (cabeza != null && !g.sentado() && g.accion() == null) { // entre ataques sigue al jugador con la mirada
            float p = e.getPartialTick(), y = Mth.wrapDegrees(Mth.rotLerp(p, g.yHeadRotO, g.yHeadRot) - Mth.rotLerp(p, g.yBodyRotO, g.yBodyRot));
            cabeza.setRotationY(cabeza.getRotationY() - (float) Math.toRadians(Mth.clamp(y, -50, 50)));
            cabeza.setRotationX(cabeza.getRotationX() - (float) Math.toRadians(Mth.clamp(g.getViewXRot(p), -30, 30)));
        }
    }
}

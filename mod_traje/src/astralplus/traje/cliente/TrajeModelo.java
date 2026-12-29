package astralplus.traje.cliente;

import astralplus.traje.PiezaTraje;
import astralplus.traje.TrajeMod;
import net.minecraft.resources.ResourceLocation;
import software.bernie.geckolib3.model.AnimatedGeoModel;

public class TrajeModelo extends AnimatedGeoModel<PiezaTraje> {
    public static final ResourceLocation MODELO = TrajeMod.id("geo/vibranium_suit.geo.json"), TEXTURA = TrajeMod.id("textures/armor/vibranium_suit.png");

    @Override
    public ResourceLocation getModelLocation(PiezaTraje p) {
        return MODELO;
    }

    @Override
    public ResourceLocation getTextureLocation(PiezaTraje p) {
        return TEXTURA;
    }

    /** No hay animaciones, así que GeckoLib nunca llega a abrir este archivo. */
    @Override
    public ResourceLocation getAnimationFileLocation(PiezaTraje p) {
        return TrajeMod.id("animations/vibranium_suit.animation.json");
    }
}

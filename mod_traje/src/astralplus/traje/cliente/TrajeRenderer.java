package astralplus.traje.cliente;

import astralplus.traje.PiezaTraje;
import astralplus.traje.TrajeMod;
import com.github.alexnijjar.ad_astra.AdAstra;
import com.github.alexnijjar.ad_astra.items.armour.JetSuit;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import software.bernie.geckolib3.core.processor.IBone;
import software.bernie.geckolib3.geo.render.built.GeoModel;
import software.bernie.geckolib3.renderers.geo.GeoArmorRenderer;
import software.bernie.geckolib3.util.GeoUtils;

public class TrajeRenderer extends GeoArmorRenderer<PiezaTraje> {
    public static final ResourceLocation BRILLO = TrajeMod.id("textures/armor/vibranium_suit_brillo.png");
    private static final String CINTURON = "armorWaist";

    /** El único hueso que se dibuja, para el brazo en primera persona; null, la pieza entera. */
    private static String solo;

    public TrajeRenderer() {
        super(new TrajeModelo());
    }

    /** Solo un brazo, como lo ve en primera persona quien lleva el traje. Las mangas de la armadura tapan la mano entera. */
    @SuppressWarnings("unchecked")
    public static void brazo(PoseStack m, MultiBufferSource b, ItemStack s, LivingEntity e, int luz, HumanoidModel<?> j, boolean derecho) {
        solo = derecho ? "armorRightArm" : "armorLeftArm";
        try {
            GeoArmorRenderer.getRenderer(PiezaTraje.class).render(m, b, s, e, EquipmentSlot.CHEST, luz, (HumanoidModel<LivingEntity>) j);
        } finally {
            solo = null;
        }
    }

    /** Con el traje completo, los propulsores echan el mismo fuego que los del Jet Suit. */
    @Override
    public void render(PoseStack m, MultiBufferSource b, ItemStack s, LivingEntity e, EquipmentSlot casilla, int luz, HumanoidModel<LivingEntity> j) {
        super.render(m, b, s, e, casilla, luz, j);
        if (casilla == EquipmentSlot.CHEST && e instanceof Player && AdAstra.CONFIG.spaceSuit.spawnJetSuitParticles && JetSuit.hasFullSet(e)) JetSuit.spawnParticles(e.level, e, j);
    }

    /** El cinturón va con los pantalones, pero se mueve con el cuerpo; GeckoLib no tiene un hueso para eso. */
    @Override
    public GeoArmorRenderer<PiezaTraje> applySlot(EquipmentSlot casilla) {
        super.applySlot(casilla);
        IBone c = getGeoModelProvider().getBone(CINTURON);
        ModelPart cuerpo = baseModel.body;
        GeoUtils.copyRotations(cuerpo, c);
        c.setPositionX(cuerpo.x);
        c.setPositionY(-cuerpo.y);
        c.setPositionZ(cuerpo.z);
        c.setHidden(casilla != EquipmentSlot.LEGS);
        if (solo != null) for (String h : new String[] {"armorBody", "armorRightArm", "armorLeftArm"}) getGeoModelProvider().getBone(h).setHidden(!h.equals(solo));
        return this;
    }

    /** Dos pasadas: el traje, con la luz del sitio, y encima ojos, núcleo y líneas, que brillan a oscuras. */
    @Override
    public void render(GeoModel modelo, PiezaTraje p, float parcial, RenderType tipo, PoseStack m, MultiBufferSource b, VertexConsumer v, int luz, int capa, float rojo, float verde, float azul, float alfa) {
        super.render(modelo, p, parcial, tipo, m, b, v, luz, capa, rojo, verde, azul, alfa);
        if (b == null) return;
        RenderType ojos = RenderType.eyes(BRILLO);
        super.render(modelo, p, parcial, ojos, m, b, b.getBuffer(ojos), 15728640, OverlayTexture.NO_OVERLAY, 1, 1, 1, 1);
    }
}

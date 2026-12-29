package astralplus.wakanda.cliente;

import astralplus.wakanda.WakandaMod;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Vector3f;
import java.util.List;
import net.fabricmc.fabric.api.client.model.BakedModelManagerHelper;
import net.fabricmc.fabric.api.client.rendering.v1.BuiltinItemRendererRegistry.DynamicItemRenderer;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.block.model.ItemTransforms.TransformType;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.ItemStack;

/** El taladro, completo o incompleto: en la mano, en 3D y con la punta que gira; en el resto, el dibujo del documento. */
public class TaladroDibujo implements DynamicItemRenderer {
    private static final ResourceLocation PLANO = m("subatomic_drill_body"), PUNTA_PLANA = m("subatomic_drill_tip"), INCOMPLETO_PLANO = m("incomplete_subatomic_drill_flat"),
        CUERPO = m("subatomic_drill_3d_body"), NUCLEO = m("subatomic_drill_3d_core"), PUNTA = m("subatomic_drill_3d_tip"), PUNTA_INCOMPLETA = m("incomplete_subatomic_drill_3d_tip");
    static final List<ResourceLocation> MODELOS = List.of(PLANO, PUNTA_PLANA, INCOMPLETO_PLANO, CUERPO, NUCLEO, PUNTA, PUNTA_INCOMPLETA);
    private static ItemStack sinBrillo;

    private static ResourceLocation m(String n) {
        return WakandaMod.id("item/" + n);
    }

    private static void pon(ItemStack o, ResourceLocation modelo, PoseStack pila, MultiBufferSource b, int luz, int capa) {
        Minecraft c = Minecraft.getInstance();
        c.getItemRenderer().render(o, TransformType.NONE, false, pila, b, luz, capa, BakedModelManagerHelper.getModel(c.getModelManager(), modelo));
    }

    @Override
    public void render(ItemStack o, TransformType donde, PoseStack pila, MultiBufferSource b, int luz, int capa) {
        if (sinBrillo == null) sinBrillo = new ItemStack(WakandaMod.INCOMPLETO);
        boolean completo = o.is(WakandaMod.TALADRO);
        pila.pushPose();
        pila.translate(.5, .5, .5); // render() vuelve a llevarlo a la esquina
        if (donde.firstPerson() || donde == TransformType.THIRD_PERSON_RIGHT_HAND || donde == TransformType.THIRD_PERSON_LEFT_HAND) {
            // Tiembla para avisar de una mena cercana, pero nunca al minar: ahí solo gira la punta
            float aviso = completo && Giro.quien == Minecraft.getInstance().player && Giro.parado() ? WakandaCliente.cerca : 0;
            double t = System.nanoTime() / 1e6, f = .012 * aviso;
            pila.translate(f * Math.sin(t * .11), f * Math.sin(t * .17), 0);
            pon(sinBrillo, CUERPO, pila, b, luz, capa);
            pon(sinBrillo, NUCLEO, pila, b, LightTexture.FULL_BRIGHT, capa);
            pila.mulPose(Vector3f.ZP.rotationDegrees(Giro.angulo(Minecraft.getInstance().getFrameTime())));
            pon(completo ? o : sinBrillo, completo ? PUNTA : PUNTA_INCOMPLETA, pila, b, luz, capa);
        } else if (completo) {
            pon(o, PUNTA_PLANA, pila, b, luz, capa);
            // El brillo se pinta donde la profundidad coincide: si el cuerpo fuera igual de grueso que la punta, brillaría también
            pila.scale(1, 1, .9f);
            pon(sinBrillo, PLANO, pila, b, luz, capa);
        } else {
            pon(sinBrillo, INCOMPLETO_PLANO, pila, b, luz, capa);
        }
        pila.popPose();
    }
}

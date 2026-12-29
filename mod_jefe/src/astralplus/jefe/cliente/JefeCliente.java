package astralplus.jefe.cliente;

import astralplus.jefe.Guardian;
import astralplus.jefe.JefeMod;
import astralplus.jefe.mobs.Mobs;
import net.fabricmc.api.ClientModInitializer;
import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import net.fabricmc.fabric.api.client.rendereregistry.v1.EntityRendererRegistry;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.world.phys.Vec3;

public class JefeCliente implements ClientModInitializer {
    /** Fuerza del temblor de cámara, en grados; baja sola. */
    public static float temblor;
    private static double subida;

    @Override
    public void onInitializeClient() {
        EntityRendererRegistry.INSTANCE.register(JefeMod.GUARDIAN, GuardianRenderer::new);
        EntityRendererRegistry.INSTANCE.register(JefeMod.LANZA, c -> new PiezaRenderer<>(c, "lanza", "guardian", (l, p, m) -> {
            if (!l.clavada()) m.mulPose(com.mojang.math.Vector3f.XP.rotationDegrees(-90 - l.getViewXRot(p)));
        }));
        EntityRendererRegistry.INSTANCE.register(JefeMod.TRONO, c -> new PiezaRenderer<>(c, "trono", "trono", (t, p, m) -> { }));
        Mobs.TIPOS.forEach((e, t) -> EntityRendererRegistry.INSTANCE.register(t, c -> new CriaturaRenderer(c, e)));
        EntityRendererRegistry.INSTANCE.register(Mobs.RED, c -> new PiezaRenderer<>(c, "red", "anansi", (r, p, m) -> {
            m.translate(0, .4, 0);
            m.mulPose(com.mojang.math.Vector3f.XP.rotationDegrees(-r.getViewXRot(p)));
            m.scale(1 / Guardian.ESCALA, 1 / Guardian.ESCALA, 1 / Guardian.ESCALA);
        }));
        Guardian.temblor = f -> temblor = Math.max(temblor, f * 2.2f);
        ClientTickEvents.END_CLIENT_TICK.register(c -> {
            temblor = temblor < .02f ? 0 : temblor * .82f;
            LocalPlayer p = c.player;
            if (p == null || c.isPaused()) return;
            Vec3 v = p.getDeltaMovement();
            // «Enredado»: vuela más lento, pero no se cae
            if (p.hasEffect(Mobs.ENREDO) && !p.isOnGround()) p.setDeltaMovement(v = new Vec3(v.x * .8, v.y > 0 ? v.y * .85 : v.y, v.z * .8));
            // «En tierra»: en el aire se puede seguir subiendo por un salto o un empujón, pero no acelerar hacia arriba
            if (p.hasEffect(JefeMod.SIN_VUELO) && !p.isOnGround() && !p.isInWater() && v.y > subida && p.hurtTime == 0) p.setDeltaMovement(v.x, Math.min(v.y, Math.max(subida, -.6)), v.z);
            subida = p.isOnGround() ? 1 : p.getDeltaMovement().y;
        });
    }

    /** Giro extra de la cámara en este instante. */
    public static float sacude(float parcial, float fase) {
        Minecraft m = Minecraft.getInstance();
        if (temblor == 0 || m.level == null) return 0;
        float t = m.level.getGameTime() % 10000 + parcial;
        return temblor * (float) (Math.sin(t * 2.7 + fase) * .65 + Math.sin(t * 4.9 + fase * 2) * .35);
    }
}

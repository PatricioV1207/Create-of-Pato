package astralplus.jefe;

import net.minecraft.world.effect.MobEffect;
import net.minecraft.world.effect.MobEffectCategory;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;

/** «En tierra»: mientras dura no se planea ni se sube volando. El lado del cliente frena la subida (JefeCliente). */
public class SinVuelo extends MobEffect {
    public SinVuelo() {
        super(MobEffectCategory.HARMFUL, 0x7a35c9);
    }

    @Override
    public boolean isDurationEffectTick(int t, int nivel) {
        return true;
    }

    @Override
    public void applyEffectTick(LivingEntity e, int nivel) {
        if (!(e instanceof Player p) || p.isCreative() || p.isSpectator()) return;
        if (p.isFallFlying()) p.stopFallFlying();
        if (p.getAbilities().flying) {
            p.getAbilities().flying = false;
            p.onUpdateAbilities();
        }
    }
}

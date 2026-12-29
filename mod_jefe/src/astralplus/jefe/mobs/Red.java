package astralplus.jefe.mobs;

import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.protocol.Packet;
import net.minecraft.network.protocol.game.ClientboundAddEntityPacket;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;

/** La red de Anansi: vuela recta hacia donde estaba el jugador y lo frena 2 segundos. No hace daño ni corta el vuelo. */
public class Red extends Entity {
    private Criatura amo;
    private int edad;

    public Red(EntityType<? extends Red> tipo, Level nivel) {
        super(tipo, nivel);
        noPhysics = true;
    }

    static void lanza(Level w, Criatura amo, Vec3 desde, LivingEntity a) {
        Red r = new Red(Mobs.RED, w);
        r.amo = amo;
        Vec3 d = a.position().add(0, a.getBbHeight() * .5, 0).subtract(desde).normalize();
        r.setDeltaMovement(d.scale(1.1));
        r.moveTo(desde.x, desde.y, desde.z, (float) Math.toDegrees(Math.atan2(-d.x, d.z)), (float) Math.toDegrees(-Math.atan2(d.y, Math.hypot(d.x, d.z))));
        w.addFreshEntity(r);
    }

    @Override
    public void tick() {
        super.tick();
        Vec3 a = position(), v = getDeltaMovement(), b = a.add(v);
        if (!level.isClientSide) {
            HitResult h = level.clip(new ClipContext(a, b, ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, this));
            boolean choca = h.getType() != HitResult.Type.MISS;
            Vec3 fin = choca ? h.getLocation() : b;
            for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, getBoundingBox().expandTowards(v).inflate(.6), e -> e.isAlive() && !e.isSpectator() && !(e instanceof Criatura))) {
                if (e.getBoundingBox().inflate(.45).clip(a, fin).isEmpty() && !e.getBoundingBox().inflate(.45).contains(a)) continue;
                e.addEffect(new MobEffectInstance(Mobs.ENREDO, 40), amo);
                playSound(SoundEvents.WOOL_BREAK, 1.4f, .6f);
                discard();
                return;
            }
            if (choca || ++edad > 24) {
                discard();
                return;
            }
        }
        setPos(b.x, b.y, b.z);
    }

    @Override
    protected void defineSynchedData() {
    }

    @Override
    protected void readAdditionalSaveData(CompoundTag n) {
    }

    @Override
    protected void addAdditionalSaveData(CompoundTag n) {
    }

    @Override
    public Packet<?> getAddEntityPacket() {
        return new ClientboundAddEntityPacket(this);
    }
}

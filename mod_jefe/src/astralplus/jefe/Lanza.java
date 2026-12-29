package astralplus.jefe;

import java.util.HashSet;
import java.util.Set;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.protocol.Packet;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.network.protocol.game.ClientboundAddEntityPacket;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;

/** La lanza fuera de la mano: o vuela hacia el jugador y vuelve, o queda clavada en el suelo durante la segunda mitad. */
public class Lanza extends Entity {
    private static final EntityDataAccessor<Boolean> CLAVADA = SynchedEntityData.defineId(Lanza.class, EntityDataSerializers.BOOLEAN);
    private Guardian amo;
    private Vec3 va = Vec3.ZERO;
    private int edad, dura = 14;
    private boolean vuelve;
    private final Set<Integer> tocados = new HashSet<>();

    public Lanza(EntityType<? extends Lanza> tipo, Level nivel) {
        super(tipo, nivel);
        noPhysics = true;
        JefeMod.siempreActivo(this);
    }

    static void lanza(ServerLevel w, Guardian amo, Vec3 desde, Player a, int dura) {
        Lanza l = new Lanza(JefeMod.LANZA, w);
        l.amo = amo;
        l.dura = Math.max(6, dura);
        Vec3 meta = a.position().add(0, a.getBbHeight() * .55, 0);
        double v = Math.max(1.6, Math.min(4, meta.distanceTo(desde) / (l.dura / 2.0 - 1)));
        l.va = meta.add(a.getDeltaMovement().multiply(2, 0, 2)).subtract(desde).normalize().scale(v);
        l.setPos(desde.x, desde.y, desde.z);
        l.apunta(l.va);
        w.addFreshEntity(l);
    }

    static Lanza clava(ServerLevel w, Guardian amo, Vec3 donde) {
        Lanza l = new Lanza(JefeMod.LANZA, w);
        l.amo = amo;
        l.entityData.set(CLAVADA, true);
        l.moveTo(donde.x, donde.y, donde.z, amo.getYRot(), 0);
        w.addFreshEntity(l);
        return l;
    }

    public boolean clavada() {
        return entityData.get(CLAVADA);
    }

    private void apunta(Vec3 d) {
        setYRot((float) Math.toDegrees(Math.atan2(-d.x, d.z)));
        setXRot((float) Math.toDegrees(-Math.atan2(d.y, Math.hypot(d.x, d.z))));
    }

    @Override
    public void tick() {
        super.tick();
        if (level.isClientSide) {
            if (clavada() ? random.nextInt(4) == 0 : true) level.addParticle(Guardian.MORADO, getX() + random.nextGaussian() * .15, getY() + random.nextGaussian() * (clavada() ? 1.2 : .15), getZ() + random.nextGaussian() * .15, 0, 0, 0);
            return;
        }
        if (amo == null || amo.isRemoved()) {
            discard();
            return;
        }
        if (clavada()) return;
        edad++;
        if (!vuelve && edad >= dura / 2) vuelve = true;
        if (vuelve) {
            Vec3 d = amo.enMundo(-1.4, 2.6, 1).subtract(position());
            int queda = dura - edad;
            if (queda <= 0 || d.length() < 1.5) {
                playSound(SoundEvents.TRIDENT_RETURN, 1.5f, .6f);
                discard();
                return;
            }
            va = d.scale(1.0 / (queda + 1));
        }
        Vec3 a = position(), b = a.add(va);
        if (!vuelve) {
            HitResult h = level.clip(new ClipContext(a, b, ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, this));
            if (h.getType() != HitResult.Type.MISS) {
                b = h.getLocation();
                vuelve = true;
                playSound(SoundEvents.TRIDENT_HIT_GROUND, 1.5f, .7f);
            }
            for (Player p : level.getEntitiesOfClass(Player.class, getBoundingBox().expandTowards(va).inflate(1), Guardian::vale)) {
                if (tocados.contains(p.getId()) || p.getBoundingBox().inflate(.55).clip(a, b).isEmpty() && !p.getBoundingBox().inflate(.55).contains(a)) continue;
                tocados.add(p.getId());
                hiere(p);
            }
            apunta(va);
        }
        setPos(b.x, b.y, b.z);
    }

    /** Además del daño, tira al suelo a quien va volando y le corta el vuelo 5 segundos. */
    private void hiere(Player p) {
        p.invulnerableTime = 0;
        if (!p.hurt(DamageSource.indirectMobAttack(this, amo), 12)) return;
        p.addEffect(new MobEffectInstance(JefeMod.SIN_VUELO, 100), amo);
        if (!p.isOnGround()) {
            p.setDeltaMovement(p.getDeltaMovement().x * .3, -1.1, p.getDeltaMovement().z * .3);
            p.hurtMarked = true;
        }
        playSound(SoundEvents.TRIDENT_HIT, 1.5f, .7f);
    }

    @Override
    protected void defineSynchedData() {
        entityData.define(CLAVADA, false);
    }

    @Override
    protected void readAdditionalSaveData(CompoundTag n) {
    }

    @Override
    protected void addAdditionalSaveData(CompoundTag n) {
    }

    @Override
    public boolean shouldRenderAtSqrDistance(double d) {
        return d < 96 * 96;
    }

    @Override
    public Packet<?> getAddEntityPacket() {
        return new ClientboundAddEntityPacket(this);
    }
}

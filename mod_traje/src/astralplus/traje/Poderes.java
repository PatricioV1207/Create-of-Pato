package astralplus.traje;

import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.MutableComponent;
import net.minecraft.network.chat.TranslatableComponent;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.damagesource.EntityDamageSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.TamableAnimal;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.monster.Enemy;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;

/** Lo que hace cada pieza. Funciona con la pieza suelta: no hace falta el traje completo. Todo pasa en el servidor. */
public final class Poderes {
    public static final float FUERZA_MAX = 20, FUERZA_MIN = 4, RADIO = 5, MENOS_DANO = .125f;
    public static final int ENERGIA_POR_DANO = 500, AGACHADO = 20, VISION = 400;
    public static final String FUERZA = "astralplus_fuerza", MODO = "astralplus_vision";
    private static final UUID CORRER = UUID.fromString("6d0f6a53-7f0e-4c39-9d1c-3f1f2a7b8c11");
    private static final AttributeModifier MAS_RAPIDO = new AttributeModifier(CORRER, "Vibranium sprint", .3, AttributeModifier.Operation.MULTIPLY_TOTAL);
    private static final Map<UUID, Integer> agachados = new HashMap<>();

    private Poderes() {
    }

    public static boolean lleva(LivingEntity e, EquipmentSlot casilla) {
        return e.getItemBySlot(casilla).getItem() instanceof PiezaTraje;
    }

    // ---------- Daño ----------

    /** Lo que queda de un golpe después de la armadura: un 12,5 % menos por pieza, la mitad con las cuatro. */
    public static float reducido(LivingEntity e, DamageSource s, float dano) {
        if (dano <= 0 || s.isBypassMagic() || s.isBypassInvul()) return dano; // el vacío, el hambre y /kill
        int n = 0;
        for (EquipmentSlot c : EquipmentSlot.values()) if (c.getType() == EquipmentSlot.Type.ARMOR && lleva(e, c)) n++;
        return dano * (1 - MENOS_DANO * n);
    }

    /** Un golpe que ha entrado. Quien lleva la pechera guarda la mitad como fuerza, tanto si lo da como si lo recibe; si lo
     *  recibe, además carga la batería. */
    public static void golpe(LivingEntity victima, DamageSource s, float dano) {
        Entity quien = s.getEntity();
        if (victima.level.isClientSide || dano <= 0 || s instanceof Onda || quien == null || quien == victima) return;
        dano = Math.min(dano, 100);
        if (lleva(victima, EquipmentSlot.CHEST)) {
            ItemStack p = victima.getItemBySlot(EquipmentSlot.CHEST);
            PiezaTraje t = (PiezaTraje) p.getItem();
            t.setStoredEnergy(p, Math.min(t.getEnergyCapacity(), t.getStoredEnergy(p) + (long) (ENERGIA_POR_DANO * dano)));
            guarda(victima, dano / 2);
        }
        if (quien instanceof LivingEntity l && lleva(l, EquipmentSlot.CHEST)) guarda(l, dano / 2);
    }

    public static float fuerza(ItemStack pechera) {
        return pechera.hasTag() ? pechera.getTag().getFloat(FUERZA) : 0;
    }

    public static MutableComponent textoFuerza(ItemStack pechera) {
        return new TranslatableComponent(TrajeMod.ID + ".fuerza", Mth.floor(fuerza(pechera)), (int) FUERZA_MAX);
    }

    private static void guarda(LivingEntity e, float mas) {
        ItemStack p = e.getItemBySlot(EquipmentSlot.CHEST);
        float antes = fuerza(p), ahora = Math.min(FUERZA_MAX, antes + mas);
        p.getOrCreateTag().putFloat(FUERZA, ahora);
        if (antes < FUERZA_MAX && ahora >= FUERZA_MAX && e instanceof Player j) j.displayClientMessage(new TranslatableComponent(TrajeMod.ID + ".cargada"), true);
    }

    // ---------- Cada tick ----------

    public static void tick(Player p) {
        correr(p);
        vision(p);
        agacharse(p);
    }

    private static void correr(Player p) {
        AttributeInstance v = p.getAttribute(Attributes.MOVEMENT_SPEED);
        boolean toca = p.isSprinting() && lleva(p, EquipmentSlot.LEGS), esta = v.getModifier(CORRER) != null;
        if (toca && !esta) v.addTransientModifier(MAS_RAPIDO);
        else if (!toca && esta) v.removeModifier(CORRER);
    }

    /** 0 apagado, 1 visión nocturna. Recién hecho, el casco ve de noche. */
    public static int modo(LivingEntity e) {
        ItemStack c = e.getItemBySlot(EquipmentSlot.HEAD);
        if (!(c.getItem() instanceof PiezaTraje)) return 0;
        return c.hasTag() && c.getTag().contains(MODO) ? Math.min(1, c.getTag().getInt(MODO)) : 1; // un 2 es de la 0.2.0, que marcaba las menas
    }

    public static void cambiaModo(Player p) {
        if (!lleva(p, EquipmentSlot.HEAD)) return;
        int m = 1 - modo(p);
        p.getItemBySlot(EquipmentSlot.HEAD).getOrCreateTag().putInt(MODO, m);
        p.displayClientMessage(new TranslatableComponent(TrajeMod.ID + ".casco." + m), true);
    }

    private static void vision(Player p) {
        MobEffectInstance hay = p.getEffect(MobEffects.NIGHT_VISION);
        if (modo(p) > 0) { // por debajo de 200 ticks la visión nocturna parpadea
            if (hay == null || hay.getDuration() < 220) p.addEffect(new MobEffectInstance(MobEffects.NIGHT_VISION, VISION, 0, true, false, false));
        } else if (hay != null && hay.isAmbient() && !hay.isVisible() && hay.getDuration() <= VISION) p.removeEffect(MobEffects.NIGHT_VISION); // solo la del casco, no una poción
    }

    private static void agacharse(Player p) {
        if (!p.isShiftKeyDown() || !p.isOnGround() || p.isSpectator() || !p.isAlive() || !lleva(p, EquipmentSlot.CHEST)) {
            agachados.remove(p.getUUID());
            return;
        }
        int t = agachados.merge(p.getUUID(), 1, Integer::sum);
        ItemStack pechera = p.getItemBySlot(EquipmentSlot.CHEST);
        if (t < AGACHADO || fuerza(pechera) < FUERZA_MIN) return;
        List<LivingEntity> cerca = p.level.getEntitiesOfClass(LivingEntity.class, p.getBoundingBox().inflate(RADIO), e -> enemigo(p, e));
        if (cerca.isEmpty()) return; // no se gasta en balde
        agachados.remove(p.getUUID());
        onda(p, pechera, cerca);
    }

    /** Monstruos, y animales que te estén atacando. Nunca jugadores, mascotas ni nadie de tu equipo. */
    private static boolean enemigo(Player p, LivingEntity e) {
        return e != p && e.isAlive() && !(e instanceof Player) && e.distanceTo(p) <= RADIO && !e.isAlliedTo(p)
                && !(e instanceof TamableAnimal t && t.isTame()) && (e instanceof Enemy || e instanceof Mob m && m.getTarget() == p);
    }

    private static void onda(Player p, ItemStack pechera, List<LivingEntity> cerca) {
        float f = fuerza(pechera);
        pechera.getOrCreateTag().putFloat(FUERZA, 0);
        for (LivingEntity e : cerca) {
            e.hurt(new Onda(p), f);
            e.knockback(1.2, p.getX() - e.getX(), p.getZ() - e.getZ());
        }
        p.level.playSound(null, p.getX(), p.getY(), p.getZ(), SoundEvents.TRIDENT_RIPTIDE_3, SoundSource.PLAYERS, 1, .7f);
        p.level.playSound(null, p.getX(), p.getY(), p.getZ(), SoundEvents.GENERIC_EXPLODE, SoundSource.PLAYERS, .6f, 1.6f);
        if (!(p.level instanceof ServerLevel s)) return;
        for (int i = 0; i < 48; i++) { // un anillo de llamas celestes que se abre
            double a = i * Math.PI / 24;
            s.sendParticles(ParticleTypes.SOUL_FIRE_FLAME, p.getX() + Math.cos(a) * .6, p.getY() + .25, p.getZ() + Math.sin(a) * .6, 0, Math.cos(a), 0, Math.sin(a), .32);
        }
    }

    /** El daño de la onda, para que no vuelva a cargar la pechera. */
    public static class Onda extends EntityDamageSource {
        public Onda(Player p) {
            super(TrajeMod.ID + ".onda", p);
        }
    }
}

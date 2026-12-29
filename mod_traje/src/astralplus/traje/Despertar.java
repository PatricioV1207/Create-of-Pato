package astralplus.traje;

import java.util.ArrayList;
import java.util.List;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.TranslatableComponent;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.projectile.FireworkRocketEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.Explosion;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

/** La energía del Vibranium al trabajarlo con Create. Con la primera amatista el lingote queda inestable: o se
 *  completan las 100 vueltas de amatista, golpe y cubo de agua en 10 minutos, o explota. Y al terminar una placa, la energía sale siempre.
 *
 *  La receta de Create no sabe dónde está el objeto, así que solo le pone una marca (NUEVO); quien lo tiene encima (depósito,
 *  cinta, suelo o jugador) la ve con revisa() y hace que pase lo que toca en ese sitio. Lo sacado del creativo no lleva marca
 *  y no explota. Dentro de un cofre nadie lo mira: si se le acaba el tiempo ahí, explota al sacarlo. */
public final class Despertar {
    public static final String INESTABLE = "unstable_vibranium_ingot", LINGOTE = "vibranium_ingot", PLACA = "vibranium_plate";
    public static final String NUEVO = "astralplus_nuevo", EXPLOTA = "astralplus_explota";
    public static final int TIEMPO = 10 * 60 * 20, AVISO = 60 * 20, RADIO = 10, RADIO_PLACA = 5;
    /** Lo que resiste como la obsidiana (o más) aguanta la explosión. */
    public static final float AGUANTA = 1200;

    private record Estallido(Level nivel, Vec3 donde, boolean placa) { }

    /** Esperan al final del tick: si no, se rompería el depósito que todavía está trabajando. */
    private static final List<Estallido> pendientes = new ArrayList<>();

    private Despertar() {
    }

    private static boolean es(ItemStack s, String n) {
        return s.is(TrajeMod.MATERIALES.get(n));
    }

    /** Create acaba de dar un paso de una receta: de «antes» sale «sale». */
    public static void paso(ItemStack antes, ItemStack sale) {
        if (es(sale, INESTABLE) && es(antes, INESTABLE)) { // a medio despertar: la cuenta atrás sigue
            CompoundTag t = antes.getTag();
            if (t != null && t.contains(EXPLOTA)) sale.getOrCreateTag().putLong(EXPLOTA, t.getLong(EXPLOTA));
            else if (t != null && t.contains(NUEVO)) sale.getOrCreateTag().putBoolean(NUEVO, true);
        } else if (es(sale, INESTABLE) || es(sale, LINGOTE) || es(sale, PLACA)) sale.getOrCreateTag().putBoolean(NUEVO, true);
    }

    /** Mira un objeto que está en ese sitio. True si acaba de explotar: quien lo tenga debe quitarlo. */
    public static boolean revisa(Level nivel, Vec3 donde, ItemStack s) {
        if (nivel == null || nivel.isClientSide || !(s.getItem() instanceof Material) || !s.hasTag()) return false;
        CompoundTag t = s.getTag();
        if (t.contains(NUEVO)) {
            t.remove(NUEVO);
            if (es(s, INESTABLE)) t.putLong(EXPLOTA, nivel.getGameTime() + TIEMPO);
            else if (es(s, PLACA)) pendientes.add(new Estallido(nivel, donde, true));
            else if (es(s, LINGOTE)) forja(nivel, donde);
            if (t.isEmpty()) s.setTag(null); // para que se junte con los demás
        }
        if (!cuenta(s)) return false;
        long falta = t.getLong(EXPLOTA) - nivel.getGameTime();
        if (falta <= 0) {
            pendientes.add(new Estallido(nivel, donde, false));
            return true;
        }
        if (falta <= AVISO && falta % 20 == 0) { // el último minuto pita, cada vez más agudo
            suena(nivel, donde, SoundEvents.NOTE_BLOCK_BIT, 2, 2 - 1.5f * falta / AVISO);
            if (nivel instanceof ServerLevel w) w.sendParticles(ParticleTypes.LAVA, donde.x, donde.y + .3, donde.z, 4, .1, .1, .1, 0);
        }
        return false;
    }

    /** ¿Tiene la cuenta atrás en marcha? */
    public static boolean cuenta(ItemStack s) {
        return es(s, INESTABLE) && s.hasTag() && s.getTag().contains(EXPLOTA);
    }

    public static void tick(Level nivel) {
        if (pendientes.isEmpty()) return;
        List<Estallido> toca = pendientes.stream().filter(e -> e.nivel == nivel).toList();
        pendientes.removeAll(toca);
        for (Estallido e : toca) {
            if (e.placa) placa(nivel, e.donde);
            else explota(nivel, e.donde);
        }
    }

    public static void olvida() {
        pendientes.clear();
    }

    /** Todo lo vivo a esa distancia. Los tótems salvan y el modo creativo también, como con cualquier golpe. */
    private static void mata(Level nivel, Vec3 c, int radio) {
        for (LivingEntity e : nivel.getEntitiesOfClass(LivingEntity.class, AABB.ofSize(c, 2 * radio, 2 * radio, 2 * radio), e -> {
            AABB b = e.getBoundingBox();
            return c.distanceToSqr(Mth.clamp(c.x, b.minX, b.maxX), Mth.clamp(c.y, b.minY, b.maxY), Mth.clamp(c.z, b.minZ, b.maxZ)) <= radio * radio;
        })) e.hurt(new Energia(), 1_000_000);
    }

    private static void explota(Level nivel, Vec3 c) {
        mata(nivel, c, RADIO);
        Explosion x = new Explosion(nivel, null, new Energia(), null, c.x, c.y, c.z, RADIO, false, Explosion.BlockInteraction.DESTROY);
        for (BlockPos p : BlockPos.betweenClosed(new BlockPos(c).offset(-RADIO, -RADIO, -RADIO), new BlockPos(c).offset(RADIO, RADIO, RADIO))) {
            if (Vec3.atCenterOf(p).distanceToSqr(c) > RADIO * RADIO) continue;
            BlockState b = nivel.getBlockState(p);
            if (!b.isAir() && !b.getMaterial().isLiquid() && b.getBlock().getExplosionResistance() < AGUANTA) x.getToBlow().add(p.immutable());
        }
        x.finalizeExplosion(false);
        suena(nivel, c, SoundEvents.GENERIC_EXPLODE, 8, .6f);
        if (nivel instanceof ServerLevel w) for (ServerPlayer p : w.players()) { // con «true» se ven desde lejos, no solo a 32 bloques
            w.sendParticles(p, ParticleTypes.EXPLOSION_EMITTER, true, c.x, c.y, c.z, 14, 4, 3, 4, 0);
            w.sendParticles(p, ParticleTypes.SOUL_FIRE_FLAME, true, c.x, c.y, c.z, 300, 4, 4, 4, .1);
        }
    }

    /** Mata, pero no rompe nada: un fuego artificial azul que estalla en el sitio. */
    private static void placa(Level nivel, Vec3 c) {
        mata(nivel, c, RADIO_PLACA);
        ListTag l = new ListTag();
        for (int tipo : new int[] {1, 4}) { // bola grande y estallido
            CompoundTag e = new CompoundTag();
            e.putByte("Type", (byte) tipo);
            e.putIntArray("Colors", new int[] {0x1E5BFF, 0x35E0FF});
            e.putIntArray("FadeColors", new int[] {0x0A1E8C});
            e.putBoolean("Flicker", true);
            l.add(e);
        }
        CompoundTag f = new CompoundTag(), cohete = new CompoundTag();
        f.put("Explosions", l);
        ItemStack s = new ItemStack(Items.FIREWORK_ROCKET);
        s.getOrCreateTag().put("Fireworks", f);
        FireworkRocketEntity r = new FireworkRocketEntity(nivel, c.x, c.y, c.z, s);
        cohete.put("FireworksItem", s.save(new CompoundTag()));
        r.readAdditionalSaveData(cohete); // sin «LifeTime»: estalla al momento
        nivel.addFreshEntity(r);
        suena(nivel, c, SoundEvents.GENERIC_EXPLODE, 2, 1.5f);
    }

    /** El sonido de forja encantada cuando el Vibranium despierta. */
    private static void forja(Level nivel, Vec3 c) {
        suena(nivel, c, SoundEvents.ANVIL_USE, .8f, 1.2f);
        suena(nivel, c, SoundEvents.ENCHANTMENT_TABLE_USE, 1.5f, .9f);
        if (nivel instanceof ServerLevel w) w.sendParticles(ParticleTypes.ENCHANT, c.x, c.y + .8, c.z, 60, .3, .3, .3, .6);
    }

    private static void suena(Level nivel, Vec3 c, SoundEvent s, float volumen, float tono) {
        nivel.playSound(null, c.x, c.y, c.z, s, SoundSource.BLOCKS, volumen, tono);
    }

    public static void textos(ItemStack s, Level nivel, List<Component> l) {
        if (es(s, "dormant_vibranium_ingot")) tip(l, "dormido", ChatFormatting.GRAY);
        else if (es(s, LINGOTE) || es(s, "incomplete_vibranium_plate")) tip(l, "placa", ChatFormatting.RED);
        else if (es(s, INESTABLE)) {
            tip(l, "inestable", ChatFormatting.RED);
            if (nivel == null || !cuenta(s)) return;
            long q = Math.max(0, s.getTag().getLong(EXPLOTA) - nivel.getGameTime()) / 20;
            tip(l, "cuenta", ChatFormatting.GOLD, String.format("%d:%02d", q / 60, q % 60));
        }
    }

    private static void tip(List<Component> l, String n, ChatFormatting color, Object... x) {
        l.add(new TranslatableComponent("tip." + TrajeMod.ID + "." + n, x).withStyle(color));
    }

    /** Ni la armadura ni los encantamientos la paran, y así tampoco los gasta. */
    private static final class Energia extends DamageSource {
        Energia() {
            super(TrajeMod.ID + ".vibranium");
            bypassArmor();
            bypassMagic();
            setExplosion();
        }
    }
}

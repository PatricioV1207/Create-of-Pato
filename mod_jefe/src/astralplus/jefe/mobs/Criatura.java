package astralplus.jefe.mobs;

import astralplus.jefe.Ataques.Golpe;
import astralplus.jefe.Guardian;
import astralplus.jefe.mobs.Especie.Ataque;
import astralplus.jefe.mobs.Especie.Clip;
import java.util.ArrayList;
import java.util.EnumSet;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.Mth;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.MoverType;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.FloatGoal;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.ai.goal.LookAtPlayerGoal;
import net.minecraft.world.entity.ai.goal.MoveTowardsRestrictionGoal;
import net.minecraft.world.entity.ai.goal.RandomLookAroundGoal;
import net.minecraft.world.entity.ai.goal.WaterAvoidingRandomStrollGoal;
import net.minecraft.world.entity.ai.goal.target.HurtByTargetGoal;
import net.minecraft.world.entity.ai.goal.target.NearestAttackableTargetGoal;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.pathfinder.BlockPathTypes;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import software.bernie.geckolib3.core.IAnimatable;
import software.bernie.geckolib3.core.PlayState;
import software.bernie.geckolib3.core.builder.AnimationBuilder;
import software.bernie.geckolib3.core.builder.ILoopType.EDefaultLoopTypes;
import software.bernie.geckolib3.core.controller.AnimationController;
import software.bernie.geckolib3.core.event.predicate.AnimationEvent;
import software.bernie.geckolib3.core.manager.AnimationData;
import software.bernie.geckolib3.core.manager.AnimationFactory;
import software.bernie.geckolib3.core.snapshot.BoneSnapshot;
import software.bernie.geckolib3.util.GeckoLibUtil;

/**
 * Un mob de Wakanda. Se acerca, avisa, pega una vez y descansa: sin combos, sin segunda mitad y sin devolver golpes, que es cosa del
 * guardián. El daño cae en el tick exacto del golpe de la animación; el reloj empieza en -ESPERA por lo mismo que en {@link Guardian}.
 */
public class Criatura extends Monster implements IAnimatable {
    static final int TRANSICION = 3, ESPERA = TRANSICION + 1;
    /** La guardia no se aleja más de su puesto. */
    static final double PUESTO = 24;
    /** La que vuela vigila más terreno, pero tampoco sigue a nadie por todo Wakanda. */
    static final double PUESTO_AIRE = 40;
    private static final DustParticleOptions ROJO = new DustParticleOptions(new com.mojang.math.Vector3f(1f, .16f, .2f), 1.5f);
    private static final EntityDataAccessor<Integer> ACCION = SynchedEntityData.defineId(Criatura.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<Integer> VEZ = SynchedEntityData.defineId(Criatura.class, EntityDataSerializers.INT);

    public final Especie especie;
    private final AnimationFactory animaciones = GeckoLibUtil.createFactory(this);
    // servidor
    private Ataque actual;
    private int reloj, descanso = 20, onda = -1;
    private double corrido;
    private Vec3 rumbo = Vec3.ZERO, centro = Vec3.ZERO, apunta = Vec3.ZERO;
    private boolean frenado;
    private Golpe golpeOnda;
    private BlockPos puesto;
    private final Map<String, Integer> listos = new HashMap<>();
    private final Set<Integer> tocados = new HashSet<>();
    // cliente
    private int vistaVez = -1;
    private float rapidez;

    public Criatura(EntityType<? extends Criatura> tipo, Level nivel, Especie especie) {
        super(tipo, nivel);
        this.especie = especie;
        maxUpStep = 1.1f;
        xpReward = especie.xp;
        if (especie.vuela()) setNoGravity(true);
        if (especie == Especie.COCODRILO) setPathfindingMalus(BlockPathTypes.WATER, 0);
        if (!nivel.isClientSide) metas(); // registerGoals corre antes de saber la especie
    }

    static AttributeSupplier.Builder atributos(Especie e) {
        return Monster.createMonsterAttributes().add(Attributes.MAX_HEALTH, e.vida).add(Attributes.ARMOR, e.armadura).add(Attributes.MOVEMENT_SPEED, e.velocidad)
                .add(Attributes.ATTACK_DAMAGE, e.ataques[0].golpe().dano()).add(Attributes.FOLLOW_RANGE, 24)
                .add(Attributes.KNOCKBACK_RESISTANCE, Math.min(1, e.vida / 160.0));
    }

    private void metas() {
        boolean guardia = especie.guarda();
        goalSelector.addGoal(1, new Pelea());
        if (especie.vuela()) goalSelector.addGoal(5, new Planea());
        else {
            goalSelector.addGoal(0, new FloatGoal(this));
            if (guardia) goalSelector.addGoal(2, new MoveTowardsRestrictionGoal(this, .8));
            goalSelector.addGoal(5, new WaterAvoidingRandomStrollGoal(this, .7, guardia ? .0002f : .001f));
        }
        goalSelector.addGoal(6, new LookAtPlayerGoal(this, Player.class, 10));
        goalSelector.addGoal(7, new RandomLookAroundGoal(this));
        HurtByTargetGoal venga = new HurtByTargetGoal(this, Criatura.class, Guardian.class);
        targetSelector.addGoal(1, especie.juntos() > 1 || guardia ? venga.setAlertOthers() : venga);
        targetSelector.addGoal(2, new NearestAttackableTargetGoal<>(this, Player.class, 10, true, false, p -> !guardia || enPuesto(p)));
    }

    @Override
    protected void defineSynchedData() {
        super.defineSynchedData();
        entityData.define(ACCION, -1);
        entityData.define(VEZ, 0);
    }

    public Clip accion() {
        return especie.clip(entityData.get(ACCION));
    }

    private boolean enPuesto(Entity e) {
        double d = especie.vuela() ? PUESTO_AIRE : PUESTO;
        return puesto == null || e.distanceToSqr(Vec3.atBottomCenterOf(puesto)) < d * d;
    }

    // ---------------------------------------------------------------- servidor

    @Override
    protected void customServerAiStep() {
        super.customServerAiStep();
        if (especie.guarda()) {
            if (puesto == null) puesto = blockPosition();
            if (!especie.vuela() && !hasRestriction()) restrictTo(puesto, 8);
            if (getTarget() != null && !enPuesto(getTarget())) setTarget(null);
        }
        if (descanso > 0) descanso--;
        listos.replaceAll((k, v) -> Math.max(0, v - 1));
        avanzaOnda();
        if (actual != null) actua();
    }

    /** Se acerca, elige y mira a su objetivo. Mientras ataca, no se mueve por su cuenta. */
    private class Pelea extends Goal {
        private int busca;

        Pelea() {
            setFlags(EnumSet.of(Goal.Flag.MOVE, Goal.Flag.LOOK));
        }

        @Override
        public boolean canUse() {
            return actual != null || getTarget() != null && getTarget().isAlive();
        }

        @Override
        public boolean requiresUpdateEveryTick() {
            return true;
        }

        @Override
        public void stop() {
            getNavigation().stop();
        }

        @Override
        public void tick() {
            LivingEntity o = getTarget();
            if (actual != null || o == null) {
                getNavigation().stop();
                return;
            }
            getLookControl().setLookAt(o, 30, 30);
            double d = lejos(o);
            boolean ve = hasLineOfSight(o);
            if (especie.vuela()) {
                ronda(o);
                mira(o, 14);
            } else if (d > especie.cerca() || !ve) {
                if (--busca <= 0) {
                    busca = 6;
                    getNavigation().moveTo(o, 1);
                }
            } else {
                getNavigation().stop();
                mira(o, 12);
            }
            if (descanso == 0 && ve) {
                Ataque a = elige(o, d);
                if (a != null) empieza(a, a.id().equals("carga") ? "carga_aviso" : a.id());
            }
        }
    }

    /** Los que vuelan dan vueltas alrededor de su objetivo, un poco por encima, hasta que atacan. */
    private void ronda(LivingEntity o) {
        double lejos = especie == Especie.AEREA ? 8 : 6, a = Math.atan2(getZ() - o.getZ(), getX() - o.getX()) + .25;
        vuelaHacia(o.position().add(Math.cos(a) * lejos, especie == Especie.AEREA ? .6 : 1.2, Math.sin(a) * lejos), especie == Especie.AEREA ? .42 : .3);
    }

    private void vuelaHacia(Vec3 p, double v) {
        Vec3 d = p.subtract(position());
        double l = d.length();
        Vec3 q = l < .2 ? Vec3.ZERO : d.scale(Math.min(v, l * .2) / l);
        if (horizontalCollision) q = q.add(0, .25, 0); // sube para pasar por encima
        setDeltaMovement(getDeltaMovement().scale(.85).add(q.scale(.15)));
    }

    /** Sin nadie a quien atacar, vuela sin prisa de un sitio a otro cercano. */
    private class Planea extends Goal {
        private Vec3 destino;
        private int quedan;

        Planea() {
            setFlags(EnumSet.of(Goal.Flag.MOVE, Goal.Flag.LOOK));
        }

        @Override
        public boolean canUse() {
            return actual == null && getTarget() == null;
        }

        @Override
        public boolean requiresUpdateEveryTick() {
            return true;
        }

        @Override
        public void tick() {
            if (destino == null || --quedan < 0 || horizontalCollision || destino.distanceToSqr(position()) < 2) {
                Vec3 c = puesto != null ? Vec3.atBottomCenterOf(puesto) : position();
                double lado = puesto != null ? 14 : 12;
                destino = c.add((random.nextDouble() * 2 - 1) * lado, (random.nextDouble() * 2 - 1) * 4, (random.nextDouble() * 2 - 1) * lado);
                if (destino.y < level.getMinBuildHeight() + 24) destino = destino.add(0, 12, 0); // que no se pierda en el vacío
                if (!level.getBlockState(new BlockPos(destino)).isAir()) destino = null;
                quedan = 80 + random.nextInt(80);
            }
            if (destino == null) {
                setDeltaMovement(getDeltaMovement().scale(.85));
                return;
            }
            vuelaHacia(destino, .14);
            if (destino.distanceToSqr(position()) > 4) gira(getYRot() + Mth.clamp(Mth.wrapDegrees((float) Math.toDegrees(Math.atan2(getX() - destino.x, destino.z - getZ())) - getYRot()), -4, 4));
        }
    }

    private Ataque elige(LivingEntity o, double d) {
        List<Ataque> l = new ArrayList<>();
        double sube = o.getY() - getY();
        for (Ataque a : especie.ataques) {
            if (d < a.min() || d > a.max() || listos.getOrDefault(a.id(), 0) > 0) continue;
            boolean vale = switch (a.id()) {
                case "red" -> true; // alcanza a quien vuela
                case "carga" -> Math.abs(sube) < 1.5 && onGround;
                case "golpe_suelo", "pisada" -> Math.abs(sube) < 1.5 && onGround;
                case "salto" -> Math.abs(sube) < 1.8 && onGround;
                case "picado", "embestida" -> Math.abs(sube) < 5;
                default -> sube > -2 && sube < getBbHeight() + .3;
            };
            if (vale) l.add(a);
        }
        return l.isEmpty() ? null : l.get(random.nextInt(l.size()));
    }

    private void empieza(Ataque a, String clip) {
        actual = a;
        reloj = -ESPERA;
        frenado = false;
        if (onda < 0) tocados.clear();
        getNavigation().stop();
        entityData.set(ACCION, especie.numero(clip));
        entityData.set(VEZ, entityData.get(VEZ) + 1);
        switch (clip) {
            case "carga_aviso" -> suena(SoundEvents.RAVAGER_ROAR, 1, 1.1f);
            case "golpe_suelo", "martillazo" -> suena(SoundEvents.HOGLIN_ANGRY, 1.4f, .55f);
            case "red" -> suena(SoundEvents.SPIDER_STEP, 1.4f, .5f);
            case "zarpazo" -> suena(SoundEvents.ZOGLIN_ANGRY, 1, .8f);
            case "estocada", "barrido", "tajo" -> suena(SoundEvents.TRIDENT_RETURN, .8f, 1.3f);
            case "salto", "coletazo" -> suena(SoundEvents.CAT_HISS, 1.2f, .55f);
            case "picado" -> suena(SoundEvents.BEE_LOOP_AGGRESSIVE, 1.6f, .6f);
            case "embestida" -> suena(SoundEvents.ELYTRA_FLYING, .5f, 1.8f);
            case "rugido" -> suena(SoundEvents.POLAR_BEAR_WARNING, 1.2f, .8f);
            case "pisada" -> suena(SoundEvents.RAVAGER_ATTACK, 1.2f, .6f);
            case "barrito" -> suena(SoundEvents.NOTE_BLOCK_DIDGERIDOO, 1.6f, .5f);
            default -> {
            }
        }
    }

    private void termina(int espera) {
        listos.put(actual.id(), actual.espera());
        actual = null;
        descanso = espera;
        entityData.set(ACCION, -1);
    }

    private void actua() {
        Clip c = accion();
        if (c == null) {
            termina(20);
            return;
        }
        int t = ++reloj;
        if (c.id().equals("carga")) {
            corre();
            return;
        }
        boolean avisa = c.id().equals("carga_aviso");
        int fijo = (avisa ? c.dur() : c.golpes()[0]) - 5; // justo antes de pegar deja de girar: ahí es cuando hay que apartarse
        if (t < fijo && getTarget() != null) mira(getTarget(), 9);
        int lanzado = lanzado(c.id()), g = avisa ? 0 : c.golpes()[0];
        if (lanzado > 0) {
            if (t <= fijo && getTarget() != null) apunta = getTarget().getBoundingBox().getCenter();
            if (t >= g && t < g + lanzado) seLanza(t - g);
            else if (especie.vuela()) setDeltaMovement(getDeltaMovement().scale(.75));
            if (t >= c.dur()) termina(16 + random.nextInt(14));
            return;
        }
        if (avisa) {
            if (t % 9 == 0) polvo(enMundo(.5, 0, .9), 10, .3);
            if (t < c.dur()) return;
            Ataque a = actual;
            rumbo = frente();
            corrido = 0;
            empieza(a, "carga");
            return;
        }
        if (t == c.golpes()[0]) golpea();
        if (t >= c.dur()) termina(16 + random.nextInt(14));
    }

    /** Ticks que dura el cuerpo lanzado de los ataques que pegan por contacto. */
    private static int lanzado(String clip) {
        return switch (clip) {
            case "salto" -> 10;
            case "picado" -> 12;
            case "embestida" -> 16;
            default -> 0;
        };
    }

    /** Salto, picado y embestida: sale hacia donde estaba el objetivo justo antes, y se frena al dar a alguien o chocar. */
    private void seLanza(int k) {
        if (k == 0) {
            if (especie.vuela()) {
                rumbo = apunta.subtract(getBoundingBox().getCenter()).normalize().scale(especie == Especie.AEREA ? .95 : .85);
                suena(especie == Especie.AEREA ? SoundEvents.FIREWORK_ROCKET_LAUNCH : SoundEvents.BEE_STING, 1.4f, .7f);
            } else {
                double v = Mth.clamp(Math.hypot(apunta.x - getX(), apunta.z - getZ()) / 9, .3, .8);
                while (v > 0 && !haySuelo(position().add(frente().scale(v * 11)))) v -= .1; // son islas: no salta al vacío
                rumbo = frente().scale(Math.max(0, v));
                setDeltaMovement(rumbo.x, .36, rumbo.z);
                suena(SoundEvents.CAT_HISS, 1, .8f);
            }
        }
        if (frenado) {
            if (especie.vuela()) setDeltaMovement(getDeltaMovement().scale(.6));
            return;
        }
        setDeltaMovement(rumbo.x, especie.vuela() ? rumbo.y : getDeltaMovement().y, rumbo.z);
        if (level instanceof ServerLevel w && especie.vuela()) w.sendParticles(Guardian.CLARO, getX(), getY() + getBbHeight() / 2, getZ(), 3, .4, .5, .4, 0);
        AABB cuerpo = getBoundingBox().inflate(especie.vuela() ? .3 : .5, .1, especie.vuela() ? .3 : .5);
        boolean dado = false;
        for (LivingEntity e : victimas(3)) if (cuerpo.intersects(e.getBoundingBox()) && tocados.add(e.getId())) {
            hiere(e, actual.golpe());
            dado = true;
        }
        if (dado || k > 0 && horizontalCollision) {
            frenado = true;
            setDeltaMovement(getDeltaMovement().multiply(.15, .5, .15));
        }
    }

    private void golpea() {
        Golpe g = actual.golpe();
        switch (actual.id()) {
            case "red" -> {
                if (getTarget() != null) Red.lanza(level, this, enMundo(0, 1.3, 1.8), getTarget());
                suena(SoundEvents.WOOL_PLACE, 1.4f, .6f);
                return;
            }
            case "golpe_suelo", "pisada" -> {
                onda = 0;
                tocados.clear();
                golpeOnda = g;
                centro = enMundo(0, 0, 1.2);
                suena(SoundEvents.GENERIC_EXPLODE, 1.2f, .7f);
                return;
            }
            case "martillazo" -> {
                suena(SoundEvents.GENERIC_EXPLODE, 1, .9f);
                polvo(enMundo(0, 0, g.b()), 50, .8);
            }
            case "rugido" -> {
                suena(SoundEvents.RAVAGER_ROAR, 1.6f, 1.3f);
                soplo(Guardian.CLARO, g.a(), .7);
                for (LivingEntity e : victimas(g.a())) if (alcanza(g, e)) empuja(e, g, e.getDeltaMovement());
                return;
            }
            case "barrito" -> {
                suena(SoundEvents.RAVAGER_ROAR, 1.8f, .55f);
                soplo(ROJO, g.a(), .12);
            }
            case "mordisco" -> suena(SoundEvents.FOX_BITE, 1.2f, .6f);
            default -> suena(SoundEvents.PLAYER_ATTACK_SWEEP, 1.1f, .7f + random.nextFloat() * .2f);
        }
        for (LivingEntity e : victimas(Math.max(5, g.a()))) if (alcanza(g, e)) hiere(e, g);
    }

    /** Anillos de luz que salen de la boca o la trompa: enseñan hasta dónde llega. abre = cuánto se ensancha por bloque. */
    private void soplo(DustParticleOptions color, double largo, double abre) {
        if (!(level instanceof ServerLevel w)) return;
        for (double z = 1.5; z <= largo; z += .75) {
            double r = .5 + z * abre;
            int n = (int) (6 + r * 4);
            for (int i = 0; i < n; i++) {
                double a = Math.PI * 2 * i / n;
                Vec3 p = enMundo(Math.cos(a) * r, Math.max(.2, getBbHeight() * .5 + Math.sin(a) * Math.min(r, 1.3)), z);
                w.sendParticles(color, p.x, p.y, p.z, 1, 0, 0, 0, 0);
            }
        }
    }

    /** La carga: recto hasta que choca, da a alguien, recorre 14 bloques o se le acaba el suelo (son islas). */
    private void corre() {
        gira((float) Math.toDegrees(Math.atan2(-rumbo.x, rumbo.z)));
        double v = .44;
        if (reloj > 0 && horizontalCollision || corrido > 14 || !haySuelo(position().add(rumbo.scale(1.8)))) {
            setDeltaMovement(0, getDeltaMovement().y, 0);
            termina(40);
            return;
        }
        corrido += v;
        setDeltaMovement(rumbo.x * v, getDeltaMovement().y, rumbo.z * v);
        if (reloj % 3 == 0) {
            polvo(position(), 8, .6);
            suena(SoundEvents.RAVAGER_STEP, 1, .9f);
        }
        boolean dado = false;
        for (LivingEntity e : victimas(4)) if (tocados.add(e.getId())) {
            if (alcanza(actual.golpe(), e)) {
                hiere(e, actual.golpe());
                dado = true;
            } else tocados.remove(e.getId());
        }
        if (dado) termina(40);
    }

    private boolean haySuelo(Vec3 p) {
        BlockPos b = new BlockPos(p.x, p.y + .5, p.z);
        for (int i = 0; i <= 4; i++) if (!level.getBlockState(b.below(i)).getCollisionShape(level, b.below(i)).isEmpty()) return true;
        return false;
    }

    /** La onda del gorila o del elefante corre por el suelo hacia fuera; saltando no da. */
    private void avanzaOnda() {
        if (onda < 0) return;
        double r = 1 + onda * .6;
        Golpe g = golpeOnda;
        if (r > g.a()) {
            onda = -1;
            tocados.clear();
            return;
        }
        int n = level instanceof ServerLevel ? (int) (8 + r * 5) : 0;
        for (int i = 0; i < n; i++) {
            double a = Math.PI * 2 * i / n;
            Vec3 p = centro.add(Math.cos(a) * r, .1, Math.sin(a) * r);
            BlockState s = level.getBlockState(new BlockPos(p.x, p.y - .5, p.z));
            ServerLevel w = (ServerLevel) level;
            if (!s.isAir()) w.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, s), p.x, p.y, p.z, 2, .1, .1, .1, .1);
            if (i % 3 == 0) w.sendParticles(especie == Especie.ELEFANTE ? ROJO : Guardian.CLARO, p.x, p.y + .1, p.z, 1, 0, 0, 0, 0);
        }
        for (LivingEntity e : victimas(9)) {
            double d = Math.hypot(e.getX() - centro.x, e.getZ() - centro.z), y = e.getY() - centro.y;
            if (Math.abs(d - r) > .75 || y > .4 || y < -1.6 || !tocados.add(e.getId())) continue;
            hiere(e, g);
        }
        onda++;
    }

    /** A quién puede dar: a los jugadores y a lo que esté atacando. A los suyos, nunca. */
    private List<LivingEntity> victimas(double r) {
        return level.getEntitiesOfClass(LivingEntity.class, getBoundingBox().inflate(r), e -> e.isAlive() && (e == getTarget() || e instanceof Player p && !p.isCreative() && !p.isSpectator()));
    }

    private boolean alcanza(Golpe g, LivingEntity e) {
        Vec3 d = e.position().subtract(position()), f = frente();
        double z = d.x * f.x + d.z * f.z, x = Math.abs(d.x * f.z - d.z * f.x), r = Math.hypot(x, z), medio = e.getBbWidth() / 2;
        if (d.y < -2.2 || d.y > getBbHeight() + .4) return false;
        return switch (g.forma()) {
            case LINEA -> z > -.5 && z - medio <= g.a() && x - medio <= g.b() / 2;
            case CONO -> r - medio <= g.a() && (r < .8 || Math.toDegrees(Math.atan2(x, z)) <= g.b());
            case CIRCULO -> Math.hypot(x, z - g.b()) - medio <= g.a();
        };
    }

    private void hiere(LivingEntity e, Golpe g) {
        Vec3 v = e.getDeltaMovement();
        if (!e.hurt(DamageSource.mobAttack(this), g.dano())) return;
        empuja(e, g, v);
        doEnchantDamageEffects(this, e);
        setLastHurtMob(e);
    }

    private void empuja(LivingEntity e, Golpe g, Vec3 v) {
        Vec3 d = new Vec3(e.getX() - getX(), 0, e.getZ() - getZ()).normalize();
        double k = 1 - e.getAttributeValue(Attributes.KNOCKBACK_RESISTANCE);
        e.setDeltaMovement(v.x + d.x * g.lado() * k, Math.max(v.y, g.arriba() * k), v.z + d.z * g.lado() * k);
        e.hurtMarked = true;
    }

    private void polvo(Vec3 p, int n, double ancho) {
        BlockState b = level.getBlockState(new BlockPos(p.x, p.y - .5, p.z));
        if (!b.isAir() && level instanceof ServerLevel w) w.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, b), p.x, p.y + .1, p.z, n, ancho, .1, ancho, .12);
    }

    private void suena(SoundEvent s, float v, float tono) {
        level.playSound(null, getX(), getY() + 1, getZ(), s, getSoundSource(), v, tono);
    }

    // ---- hacia dónde mira

    /** Punto del cuerpo (derecha, arriba, delante) en el mundo. */
    Vec3 enMundo(double x, double y, double z) {
        double g = Math.toRadians(yBodyRot), s = Math.sin(g), c = Math.cos(g);
        return position().add(-s * z - c * x, y, c * z - s * x);
    }

    private Vec3 frente() {
        return enMundo(0, 0, 1).subtract(position());
    }

    private double lejos(Entity e) {
        return Math.hypot(e.getX() - getX(), e.getZ() - getZ());
    }

    private void gira(float g) {
        setYRot(g);
        yBodyRot = yHeadRot = g;
    }

    private void mira(Entity e, float tope) {
        float g = (float) Math.toDegrees(Math.atan2(getX() - e.getX(), e.getZ() - getZ()));
        gira(getYRot() + Mth.clamp(Mth.wrapDegrees(g - getYRot()), -tope, tope));
    }

    @Override
    protected float tickHeadTurn(float a, float b) {
        yBodyRot = getYRot();
        return b;
    }

    // ---- vida en el mundo

    @Override
    public void travel(Vec3 v) {
        if (!especie.vuela() || !isAlive()) super.travel(v);
        else if (isEffectiveAi()) move(MoverType.SELF, getDeltaMovement());
    }

    @Override
    public boolean causeFallDamage(float d, float m, DamageSource f) {
        return !especie.vuela() && super.causeFallDamage(d, m, f);
    }

    @Override
    public boolean onClimbable() {
        return !especie.vuela() && super.onClimbable();
    }

    @Override
    public boolean canBreatheUnderwater() {
        return especie == Especie.COCODRILO;
    }

    /** Las colas, alas y trompas salen de la caja: sin esto desaparecerían en el borde de la pantalla. */
    @Override
    public AABB getBoundingBoxForCulling() {
        return getBoundingBox().inflate(2.5);
    }

    @Override
    public float getWalkTargetValue(BlockPos p, LevelReader w) {
        return 0; // en Wakanda también salen de día: la luz no les importa
    }

    @Override
    public boolean isPersistenceRequired() {
        return especie.guarda() || super.isPersistenceRequired();
    }

    @Override
    public boolean removeWhenFarAway(double d) {
        return !especie.guarda();
    }

    @Override
    protected SoundEvent getAmbientSound() {
        return especie.voz;
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource f) {
        return especie.herida;
    }

    @Override
    protected SoundEvent getDeathSound() {
        return especie.muerte;
    }

    @Override
    public float getVoicePitch() {
        return especie.tono + (random.nextFloat() - .5f) * .15f;
    }

    @Override
    public void addAdditionalSaveData(CompoundTag n) {
        super.addAdditionalSaveData(n);
        if (puesto != null) n.putLong("Puesto", puesto.asLong());
    }

    @Override
    public void readAdditionalSaveData(CompoundTag n) {
        super.readAdditionalSaveData(n);
        if (n.contains("Puesto")) puesto = BlockPos.of(n.getLong("Puesto"));
    }

    // ---------------------------------------------------------------- cliente

    @Override
    public void tick() {
        super.tick();
        if (!level.isClientSide) return;
        rapidez += ((float) (especie.vuela() ? Math.sqrt(distanceToSqr(xo, yo, zo)) : Math.hypot(getX() - xo, getZ() - zo)) - rapidez) * .4f;
        if ((especie == Especie.DEMONIO || especie == Especie.PANTERA) && random.nextInt(8) == 0) level.addParticle(Guardian.MORADO, getRandomX(.7), getRandomY(), getRandomZ(.7), 0, .02, 0);
    }

    private PlayState anima(AnimationEvent<Criatura> e) {
        // como en el guardián: sin esto un hueso que acaba en -360 grados desharía la vuelta delante del jugador
        for (var par : animaciones.getOrCreateAnimationData(getId()).getBoneSnapshotCollection().values()) {
            BoneSnapshot b = par.getRight();
            b.rotationValueX = vuelta(b.rotationValueX);
            b.rotationValueY = vuelta(b.rotationValueY);
            b.rotationValueZ = vuelta(b.rotationValueZ);
        }
        AnimationController<Criatura> c = e.getController();
        String p = "animation." + especie.archivo + ".";
        Clip a = accion();
        c.setAnimationSpeed(1);
        // Simbi enrosca y estira la cola: necesita más tiempo para cambiar; al atacar, todos igual, para que el golpe caiga en su tick
        c.transitionLengthTicks = a == null && especie == Especie.SIMBI ? 8 : TRANSICION;
        if (a != null) {
            if (vistaVez != entityData.get(VEZ)) {
                vistaVez = entityData.get(VEZ);
                c.markNeedsReload();
            }
            if (a.vel() > 0) {
                c.setAnimation(new AnimationBuilder().addAnimation(p + a.id(), EDefaultLoopTypes.LOOP));
                c.setAnimationSpeed(Mth.clamp(rapidez * 20 / a.vel(), .6f, 1.8f));
            } else c.setAnimation(new AnimationBuilder().addAnimation(p + a.id(), EDefaultLoopTypes.PLAY_ONCE).addAnimation(p + "quieto", EDefaultLoopTypes.LOOP));
        } else if (rapidez > (especie.vuela() ? .06f : .015f)) {
            c.setAnimation(new AnimationBuilder().addAnimation(p + "andar", EDefaultLoopTypes.LOOP));
            c.setAnimationSpeed(Mth.clamp(rapidez * 20 / especie.clip(especie.numero("andar")).vel(), .5f, 2.6f));
        } else c.setAnimation(new AnimationBuilder().addAnimation(p + "quieto", EDefaultLoopTypes.LOOP));
        return PlayState.CONTINUE;
    }

    private static float vuelta(float r) {
        float v = (float) (Math.PI * 2);
        return Math.abs(r) <= Math.PI ? r : r - v * Math.round(r / v);
    }

    @Override
    public void registerControllers(AnimationData d) {
        d.setResetSpeedInTicks(TRANSICION);
        d.addAnimationController(new AnimationController<>(this, "cuerpo", TRANSICION, this::anima));
    }

    @Override
    public AnimationFactory getFactory() {
        return animaciones;
    }
}

package astralplus.jefe;

import astralplus.jefe.Ataques.Forma;
import astralplus.jefe.Ataques.Golpe;
import astralplus.jefe.Movimientos.Mov;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import java.util.function.Consumer;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerBossEvent;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.Mth;
import net.minecraft.world.BossEvent;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.MoverType;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.RenderShape;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.phys.HitResult;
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
 * El guardián del trono. Mientras hace un movimiento lo mueve su coreografía ({@link Movimientos}), no las leyes normales de los
 * mobs, y el servidor decide el daño en el tick exacto del golpe. El reloj empieza en -ESPERA porque GeckoLib gasta TRANSICION
 * ticks en pasar de una animación a otra antes de empezar la nueva, y el aviso tarda uno en llegar al cliente.
 */
public class Guardian extends Monster implements IAnimatable {
    public static final float ESCALA = 1.64f;
    static final int TRANSICION = 3, ESPERA = TRANSICION + 1;
    /** El cliente suaviza la posición y va unos 3 ticks por detrás: el avance se adelanta lo mismo. */
    static final int ADELANTO = 3;
    static final double VER = 26, SALA = 56;
    private static final EntityDataAccessor<Integer> ACCION = SynchedEntityData.defineId(Guardian.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<Integer> VEZ = SynchedEntityData.defineId(Guardian.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<Integer> FASE = SynchedEntityData.defineId(Guardian.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<Boolean> SENTADO = SynchedEntityData.defineId(Guardian.class, EntityDataSerializers.BOOLEAN);
    public static final DustParticleOptions MORADO = new DustParticleOptions(new com.mojang.math.Vector3f(.66f, .24f, 1f), 1.6f);
    public static final DustParticleOptions CLARO = new DustParticleOptions(new com.mojang.math.Vector3f(.85f, .62f, 1f), 1.1f);
    /** Lo rellena el lado del cliente: temblor de cámara. Aquí no se puede nombrar nada de la pantalla. */
    public static Consumer<Float> temblor = f -> { };

    private final AnimationFactory animaciones = GeckoLibUtil.createFactory(this);
    private final ServerBossEvent barra = new ServerBossEvent(getDisplayName(), BossEvent.BossBarColor.PURPLE, BossEvent.BossBarOverlay.NOTCHED_10);
    // servidor
    private boolean listo, fijo, pideFase, contra, enSalto, muriendo;
    private int reloj, pausa, golpesRecibidos, vacio;
    private float factor = -1, desnivel;
    private String ultimo = "";
    private Player objetivo;
    private Vec3 paso = Vec3.ZERO, casa = Vec3.ZERO, clavada;
    private float casaGiro;
    private Lanza lanzaClavada;
    private final Set<Integer> tocados = new HashSet<>();
    private final List<Surco> surcos = new ArrayList<>();
    // cliente
    private int relojCliente = 999, vistaVez = -1;
    private float rapidez;

    /** Una onda que corre por el suelo en línea recta. */
    static final class Surco {
        final Vec3 desde, dir;
        int edad;

        Surco(Vec3 desde, Vec3 dir) {
            this.desde = desde;
            this.dir = dir;
        }

        Vec3 punto() {
            return desde.add(dir.scale(1.5 + edad * .95));
        }
    }

    static final int SURCO_DURA = 14;

    public Guardian(EntityType<? extends Guardian> tipo, Level nivel) {
        super(tipo, nivel);
        maxUpStep = 1.1f;
        JefeMod.siempreActivo(this);
        xpReward = 500;
        noCulling = true;
        setPersistenceRequired();
        barra.setVisible(false);
    }

    public static AttributeSupplier.Builder atributos() {
        return Monster.createMonsterAttributes().add(Attributes.MAX_HEALTH, 400).add(Attributes.ARMOR, 10).add(Attributes.ATTACK_DAMAGE, 14)
                .add(Attributes.MOVEMENT_SPEED, .25).add(Attributes.KNOCKBACK_RESISTANCE, 1).add(Attributes.FOLLOW_RANGE, 48);
    }

    @Override
    protected void defineSynchedData() {
        super.defineSynchedData();
        entityData.define(ACCION, -1);
        entityData.define(VEZ, 0);
        entityData.define(FASE, 1);
        entityData.define(SENTADO, true);
    }

    @Override
    protected void registerGoals() {
    }

    public Mov accion() {
        return Movimientos.de(entityData.get(ACCION));
    }

    private boolean hace(String id) {
        Mov m = accion();
        return m != null && m.id.equals(id);
    }

    public int fase() {
        return entityData.get(FASE);
    }

    public boolean sentado() {
        return entityData.get(SENTADO);
    }

    public int reloj() {
        return level.isClientSide ? relojCliente : reloj;
    }

    /** Punto del cuerpo (derecha, arriba, delante) en el mundo. */
    public Vec3 enMundo(double x, double y, double z) {
        double g = Math.toRadians(yBodyRot), s = Math.sin(g), c = Math.cos(g);
        return position().add(-s * z - c * x, y, c * z - s * x);
    }

    private Vec3 frente() {
        return enMundo(0, 0, 1).subtract(position());
    }

    // ---------------------------------------------------------------- servidor

    /** La primera vez que existe: guarda su sitio y coloca el trono. Vale igual con huevo, con /summon o dentro de una estructura. */
    private void prepara(ServerLevel w) {
        listo = true;
        if (casa == Vec3.ZERO) {
            casa = position();
            Player p = fijo ? null : w.getNearestPlayer(this, 64);
            casaGiro = p == null ? Math.round(getYRot() / 90) * 90 : Math.round(hacia(p) / 90) * 90;
        }
        if (w.getEntitiesOfClass(Trono.class, new AABB(casa, casa).inflate(3)).isEmpty()) {
            Trono t = new Trono(JefeMod.TRONO, w);
            t.moveTo(casa.x, casa.y, casa.z, casaGiro, 0);
            w.addFreshEntity(t);
        }
        if (sentado()) gira(casaGiro);
    }

    @Override
    protected void customServerAiStep() {
        ServerLevel w = (ServerLevel) level;
        if (!listo) prepara(w);
        paso = Vec3.ZERO;
        avanzaSurcos();
        if (sentado()) {
            gira(casaGiro);
            setDeltaMovement(Vec3.ZERO);
            if (tickCount % 5 == 0) {
                Player p = w.getNearestPlayer(getX(), getY(), getZ(), VER, e -> vale(e) && Math.abs(e.getY() - getY()) < 6 && hasLineOfSight(e));
                if (p != null) despierta(p);
            }
            return;
        }
        barra.setProgress(getHealth() / getMaxHealth());
        if (fase() == 2 && clavada != null && (lanzaClavada == null || lanzaClavada.isRemoved())) {
            lanzaClavada = Lanza.clava(w, this, clavada);
        }
        if (accion() != null) actua();
        else decide(w);
    }

    static boolean vale(Entity e) {
        return e instanceof Player p && p.isAlive() && !p.isCreative() && !p.isSpectator();
    }

    private List<Player> jugadores(double r) {
        return level.getEntitiesOfClass(Player.class, getBoundingBox().inflate(r), Guardian::vale);
    }

    void despierta(Player p) {
        int n = Math.max(1, jugadores(40).size());
        getAttribute(Attributes.MAX_HEALTH).setBaseValue(400 + 200 * (n - 1));
        setHealth(getMaxHealth());
        entityData.set(SENTADO, false);
        barra.setVisible(true);
        objetivo = p;
        empieza("trono_ataque");
    }

    /** Se quedó solo: vuelve al trono, entero, para el siguiente intento. */
    private void vuelveAlTrono() {
        sueltaPresa();
        quitaLanza();
        entityData.set(ACCION, -1);
        entityData.set(FASE, 1);
        entityData.set(SENTADO, true);
        setHealth(getMaxHealth());
        barra.setVisible(false);
        pideFase = false;
        golpesRecibidos = vacio = 0;
        objetivo = null;
        surcos.clear();
        getNavigation().stop();
        teleportTo(casa.x, casa.y, casa.z);
        gira(casaGiro);
    }

    private void quitaLanza() {
        if (lanzaClavada != null) lanzaClavada.discard();
        lanzaClavada = null;
        clavada = null;
    }

    public void empieza(String id) {
        Mov m = Movimientos.de(id);
        if (m == null) return;
        sueltaPresa();
        reloj = -ESPERA;
        factor = -1;
        contra = enSalto = false;
        tocados.clear();
        getNavigation().stop();
        if (objetivo != null) mira(objetivo, 25);
        entityData.set(ACCION, m.num);
        entityData.set(VEZ, entityData.get(VEZ) + 1);
    }

    private void termina(Mov m, int espera) {
        sueltaPresa();
        enSalto = false;
        entityData.set(ACCION, -1);
        pausa = espera;
        if (!m.id.startsWith("cansado")) ultimo = m.id;
        switch (m.id) {
            case "onda_morada" -> empieza(fase() == 1 ? "cansado" : "cansado_garras");
            case "clavar" -> {
                entityData.set(FASE, 2);
                clavada = enMundo(m.clavada[1], m.clavada[2], m.clavada[3]);
                lanzaClavada = Lanza.clava((ServerLevel) level, this, clavada);
            }
            default -> {
            }
        }
    }

    private int descanso() {
        return fase() == 1 ? 12 + random.nextInt(14) : 6 + random.nextInt(10);
    }

    // ---- moverse entre ataques y elegir

    private void decide(ServerLevel w) {
        if (objetivo == null || !vale(objetivo) || objetivo.level != level || distanceToSqr(objetivo) > SALA * SALA || random.nextInt(160) == 0) {
            List<Player> cerca = jugadores(SALA);
            objetivo = cerca.isEmpty() ? null : random.nextInt(3) == 0 ? cerca.get(random.nextInt(cerca.size())) : w.getNearestPlayer(getX(), getY(), getZ(), SALA, Guardian::vale);
        }
        if (objetivo == null) {
            getNavigation().stop();
            if (++vacio > 160) vuelveAlTrono();
            return;
        }
        vacio = 0;
        if (pideFase && fase() == 1) {
            pideFase = false;
            empieza("clavar");
            return;
        }
        if (golpesRecibidos >= 12) {
            golpesRecibidos = 0;
            empieza("onda_morada");
            return;
        }
        double d = lejos(objetivo);
        double cerca = fase() == 1 ? 4.2 : 3;
        if (d > cerca) getNavigation().moveTo(objetivo, d > 8 ? (fase() == 1 ? 1.65 : 1.85) : 1);
        else getNavigation().stop();
        if (getNavigation().isDone()) mira(objetivo, 12);
        getLookControl().setLookAt(objetivo, 30, 30);
        if (--pausa > 0) return;
        String a = elige(d);
        if (a != null) empieza(a);
    }

    private String elige(double d) {
        double alto = objetivo.getY() - getY();
        boolean ve = hasLineOfSight(objetivo), vuela = alto > 3.5;
        int juntos = jugadores(5).size(), total = 0;
        List<Ataques.Opcion> vale = new ArrayList<>();
        List<Integer> pesos = new ArrayList<>();
        for (Ataques.Opcion o : Ataques.OPCIONES) {
            if (o.fase() != fase() || o.id().equals(ultimo) || o.tarde() && getHealth() > getMaxHealth() * .75f) continue;
            boolean lanza = o.id().equals("lanza_arrojada");
            if (vuela ? !(lanza || o.id().equals("caida_rey") && alto < 8) : d < o.min() || d > o.max()) continue;
            if (!ve && !o.id().equals("ciclon")) continue;
            int p = o.peso() * (o.id().equals("ciclon") && juntos > 1 ? 3 : 1);
            total += p;
            vale.add(o);
            pesos.add(p);
        }
        if (vale.isEmpty()) return null;
        int n = random.nextInt(total);
        for (int i = 0; i < vale.size(); i++) {
            n -= pesos.get(i);
            if (n < 0) return vale.get(i).id();
        }
        return null;
    }

    private double lejos(Entity e) {
        return Math.hypot(e.getX() - getX(), e.getZ() - getZ());
    }

    private float hacia(Entity e) {
        return (float) Math.toDegrees(Math.atan2(getX() - e.getX(), e.getZ() - getZ()));
    }

    private void gira(float g) {
        setYRot(g);
        yBodyRot = yHeadRot = g;
    }

    private void mira(Entity e, float tope) {
        gira(getYRot() + Mth.clamp(Mth.wrapDegrees(hacia(e) - getYRot()), -tope, tope));
    }

    // ---- hacer un movimiento

    private void actua() {
        Mov m = accion();
        int t = ++reloj;
        apunta(t, m);
        paso = avanza(t, m);
        for (int i = 0; i < m.golpes.length; i++) if (t == m.golpes[i]) golpea(m, i);
        especial(t, m);
        if (accion() == m && t >= m.dur) termina(m, descanso());
    }

    /** Sigue al jugador mientras avisa y se queda fijo justo antes de pegar: ahí es cuando hay que apartarse. */
    private void apunta(int t, Mov m) {
        if (objetivo == null || enSalto || m.golpes.length == 0 || m.id.equals("onda_morada") || m.id.equals("clavar")) return;
        if (m.id.equals("trono_ataque") && t < 30) return;
        if (t > m.golpes[m.golpes.length - 1]) return;
        float tope = t < m.golpes[0] ? 9 : 5;
        for (int g : m.golpes) if (t >= g - 5 && t <= g + 2) tope = m.id.equals("molinete") ? 2.5f : m.id.equals("frenesi") ? 2 : 0;
        if (tope > 0) mira(objetivo, tope);
    }

    /** Lo que se desplaza este tick. Se estira o se encoge para acabar a la distancia justa del jugador. */
    private Vec3 avanza(int t, Mov m) {
        int i = t + ADELANTO;
        if (i < 1) return Vec3.ZERO;
        float da = m.av(i) - m.av(i - 1), dy = m.alto(i) - m.alto(i - 1);
        boolean salta = m.alto(i) > .001f || m.alto(i - 1) > .001f;
        if (salta && !enSalto) {
            factor = -1;
            desnivel = desnivel(m, i);
        }
        if (salta) dy += desnivel;
        enSalto = salta;
        if (Math.abs(da) < .001f) {
            if (!salta) factor = -1;
            return new Vec3(0, dy, 0);
        }
        if (factor < 0) {
            float queda = m.av(m.dur) - m.av(i - 1);
            float centro = m.area.length > 0 && salta ? m.centro(m.area.length - 1) : m.id.equals("salto_garras") || m.id.equals("molinete") ? 2 : fase() == 1 ? 4.3f : 2.6f;
            float tope = m.id.equals("trono_ataque") ? 2.4f : salta ? 1.8f : 1.15f;
            if (salta && objetivo != null) mira(objetivo, 180);
            factor = m.id.equals("relampago") || objetivo == null || queda < .01f ? 1 : Mth.clamp((float) (lejos(objetivo) - centro) / queda, 0, tope);
        }
        return frente().scale(da * factor).add(0, dy, 0);
    }

    /** Un salto largo acaba a la altura del suelo del jugador: lo que hay que subir o bajar cada tick (desde el estrado, por ejemplo). */
    private float desnivel(Mov m, int i) {
        int n = 1;
        while (m.alto(i + n) > .001f) n++;
        if (n < 8 || objetivo == null) return 0;
        Vec3 a = objetivo.position().add(0, .5, 0);
        HitResult h = level.clip(new ClipContext(a, a.add(0, -24, 0), ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, this));
        return h.getType() == HitResult.Type.MISS ? 0 : (float) Mth.clamp(h.getLocation().y - getY(), -10, 5) / (n + 1);
    }

    @Override
    public void travel(Vec3 v) {
        if (level.isClientSide || accion() == null || isDeadOrDying()) {
            super.travel(v);
            return;
        }
        if (enSalto) {
            setDeltaMovement(Vec3.ZERO);
            move(MoverType.SELF, paso);
            resetFallDistance();
        } else {
            double y = onGround ? -.08 : (getDeltaMovement().y - .08) * .98;
            setDeltaMovement(0, y, 0);
            move(MoverType.SELF, new Vec3(paso.x, y, paso.z));
        }
        calculateEntityAnimation(this, false);
    }

    private void golpea(Mov m, int n) {
        List<Golpe> g = Ataques.golpes(m.id, n);
        boolean fuerte = g.stream().anyMatch(Golpe::fuerte);
        suena(fuerte ? SoundEvents.GENERIC_EXPLODE : SoundEvents.PLAYER_ATTACK_SWEEP, fuerte ? 1.6f : 1.3f, fuerte ? .7f : .65f + random.nextFloat() * .15f);
        if (fuerte) suena(SoundEvents.ANVIL_LAND, .5f, .5f);
        for (Player p : jugadores(9)) {
            for (Golpe x : g) {
                if (!alcanza(x, p)) continue;
                hiere(p, x);
                break;
            }
        }
    }

    boolean alcanza(Golpe g, Player p) {
        Vec3 d = p.position().subtract(position()), f = frente();
        double z = d.x * f.x + d.z * f.z, x = Math.abs(d.x * f.z - d.z * f.x), r = Math.hypot(x, z), medio = p.getBbWidth() / 2;
        if (d.y < -2.5 || d.y > (g.forma() == Forma.CIRCULO && g.fuerte() ? 2.2 : 4.6)) return false;
        if (g.bajo() && d.y > .35) return false;
        return switch (g.forma()) {
            case LINEA -> z > -.5 && z - medio <= g.a() && x - medio <= g.b() / 2;
            case CONO -> r - medio <= g.a() && (r < 1 || Math.toDegrees(Math.atan2(x, z)) <= g.b());
            case CIRCULO -> Math.hypot(x, z - g.b()) - medio <= g.a();
        };
    }

    private void hiere(Player p, Golpe g) {
        hiere(p, g.dano(), g.lado(), g.arriba(), g.fuerte());
    }

    private boolean hiere(Player p, float dano, float lado, float arriba, boolean fuerte) {
        p.invulnerableTime = 0; // en un combo cuentan todos los golpes
        boolean cubierto = p.isBlocking();
        Vec3 v = p.getDeltaMovement();
        boolean dado = p.hurt(DamageSource.mobAttack(this), dano);
        if (!dado && cubierto && fuerte) p.disableShield(true);
        if (dado) {
            Vec3 d = new Vec3(p.getX() - getX(), 0, p.getZ() - getZ()).normalize();
            // Sin el empujón propio de Minecraft (0,4 por golpe): en un combo echaba al jugador antes de acabar
            p.setDeltaMovement(v.x + d.x * lado, Math.max(v.y, arriba), v.z + d.z * lado);
            p.hurtMarked = true;
        }
        return dado;
    }

    /** Lo que no cabe en la tabla: guardia, agarre, lanza arrojada, relámpago, surcos y la carga de la onda. */
    private void especial(int t, Mov m) {
        switch (m.id) {
            case "trono_ataque" -> {
                if (t == 5) suena(SoundEvents.BEACON_ACTIVATE, 2, .6f);
                if (t == Math.round(m.area[0][0] * 20)) {
                    suena(SoundEvents.ANVIL_LAND, 1.2f, .5f);
                    suena(SoundEvents.RAVAGER_ROAR, 1.6f, .6f);
                }
            }
            case "guardia" -> {
                if (t == 4) suena(SoundEvents.SHIELD_BLOCK, 1, .6f);
                if (t == 17 && !contra) termina(m, 8);
            }
            case "agarre" -> {
                if (t >= m.golpes[0] && t <= m.golpes[0] + 3 && getPassengers().isEmpty() && !tocados.contains(-1)) {
                    Golpe g = new Golpe(Forma.LINEA, 4.6f, 1.9f, 0, 0, 0, false, false);
                    for (Player p : jugadores(6)) {
                        if (!alcanza(g, p) || !p.startRiding(this, true)) continue;
                        tocados.add(-1);
                        suena(SoundEvents.PLAYER_ATTACK_STRONG, 1.5f, .5f);
                        break;
                    }
                }
                if (t == m.golpes[1] && getFirstPassenger() instanceof Player p) {
                    sueltaPresa();
                    suena(SoundEvents.GENERIC_EXPLODE, 1.4f, .8f);
                    hiere(p, 16, .3f, .35f, true);
                }
            }
            case "lanza_arrojada" -> {
                if (t == Math.round(m.suelta[0] * 20) && objetivo != null) {
                    suena(SoundEvents.TRIDENT_THROW, 2, .6f);
                    Lanza.lanza((ServerLevel) level, this, enMundo(m.sale[0], m.sale[1], Math.min(2.5, m.sale[2])), objetivo, Math.round((m.suelta[1] - m.suelta[0]) * 20));
                }
            }
            case "relampago" -> {
                if (t == 11) suena(SoundEvents.TRIDENT_RIPTIDE_3, 1.4f, .7f);
                if (t >= 11 && t <= 20) {
                    Golpe g = new Golpe(Forma.LINEA, 4, 2.6f, 12, .6f, .25f, false, false);
                    for (Player p : jugadores(5)) if (!tocados.contains(p.getId()) && alcanza(g, p)) {
                        tocados.add(p.getId());
                        hiere(p, g);
                    }
                }
            }
            case "surcos" -> {
                if (t == m.golpes[0]) {
                    for (int a = -24; a <= 24; a += 24) surcos.add(new Surco(position(), frente().yRot((float) Math.toRadians(a))));
                    tocados.clear();
                    suena(SoundEvents.RAVAGER_STUNNED, 1.4f, .6f);
                }
            }
            case "onda_morada" -> {
                if (t == 6) suena(SoundEvents.ANVIL_LAND, 1, .5f);
                if (t == 12) suena(SoundEvents.BEACON_POWER_SELECT, 2, .5f);
                if (t == 28) suena(SoundEvents.BEACON_ACTIVATE, 2, 1.4f);
            }
            case "clavar" -> {
                if (t == m.golpes[0]) suena(SoundEvents.ANVIL_LAND, 1.3f, .45f);
                if (t == 28) {
                    suena(SoundEvents.ENDER_DRAGON_GROWL, 1.6f, .7f);
                    for (Player p : jugadores(8)) { // el rugido aparta, sin daño
                        Vec3 d = p.position().subtract(position()).multiply(1, 0, 1).normalize();
                        p.push(d.x * 1.3, .4, d.z * 1.3);
                        p.hurtMarked = true;
                    }
                }
            }
            default -> {
            }
        }
    }

    private void avanzaSurcos() {
        surcos.removeIf(s -> ++s.edad > SURCO_DURA);
        for (Surco s : surcos) {
            Vec3 q = s.punto();
            for (Player p : jugadores(18)) {
                if (tocados.contains(p.getId()) || Math.hypot(p.getX() - q.x, p.getZ() - q.z) > 1.1 || p.getY() - q.y > .7 || p.getY() - q.y < -2) continue;
                tocados.add(p.getId());
                hiere(p, 10, .3f, .45f, false);
            }
        }
    }

    private void suena(SoundEvent s, float v, float tono) {
        level.playSound(null, getX(), getY() + 2, getZ(), s, getSoundSource(), v, tono);
    }

    // ---- el agarre: el jugador va «montado» en la mano, así su pantalla lo sigue sin tirones. Se escapa agachándose

    private void sueltaPresa() {
        if (level.isClientSide || getPassengers().isEmpty()) return;
        Vec3 d = enMundo(0, .1, 2.6);
        for (Entity e : new ArrayList<>(getPassengers())) {
            e.stopRiding();
            e.teleportTo(d.x, d.y, d.z);
        }
    }

    @Override
    public void positionRider(Entity e) {
        Mov m = accion();
        if (!hasPassenger(e)) return;
        if (m == null || m.mano.length == 0) {
            super.positionRider(e);
            return;
        }
        float[] p = m.mano[Mth.clamp(reloj(), 0, m.mano.length - 1)];
        Vec3 q = enMundo(p[0], Math.max(0, p[1] - 1.1), p[2]);
        e.setPos(q.x, q.y, q.z);
        e.resetFallDistance();
    }

    @Override
    public boolean canBeControlledByRider() {
        return false;
    }

    // ---------------------------------------------------------------- recibir daño y morir

    @Override
    public boolean hurt(DamageSource f, float d) {
        if (level.isClientSide || muriendo) return false;
        if (f.isBypassInvul()) {
            muriendo = true; // /kill o el vacío: sin segunda mitad
            boolean r = super.hurt(f, d);
            muriendo = isDeadOrDying();
            return r;
        }
        if (f.isFall() || f == DamageSource.IN_WALL || f == DamageSource.DROWN || f == DamageSource.CRAMMING) return false;
        if (sentado()) {
            if (vale(f.getEntity())) despierta((Player) f.getEntity());
            return false;
        }
        Mov m = accion();
        if (m != null) {
            boolean intocable = m.id.equals("clavar") || m.id.equals("trono_ataque") && reloj < m.golpes[0] || m.id.equals("onda_morada") && reloj < m.golpes[0];
            boolean cubierto = m.id.equals("guardia") && reloj >= 2 && reloj <= 16 || m.id.equals("molinete") && reloj > 6 && reloj < 32 && deFrente(f);
            if (cubierto && m.id.equals("guardia") && f.getEntity() != null) {
                contra = true;
                if (vale(f.getEntity())) objetivo = (Player) f.getEntity();
            }
            if (intocable || cubierto) {
                if (f.getEntity() != null) suena(SoundEvents.SHIELD_BLOCK, 1, cubierto ? .8f : 1.3f);
                return false;
            }
            if (m.id.startsWith("cansado")) d *= 2;
        }
        boolean dado = super.hurt(f, d);
        if (dado && f.getEntity() instanceof Player && (m == null || !m.id.startsWith("cansado"))) golpesRecibidos++;
        return dado;
    }

    private boolean deFrente(DamageSource f) {
        Vec3 de = f.getSourcePosition();
        if (de == null) return false;
        Vec3 d = de.subtract(position()).multiply(1, 0, 1).normalize();
        return d.dot(frente()) > .2;
    }

    /** Nadie se salta la segunda mitad: con la lanza en la mano no baja de la mitad de la vida. */
    @Override
    public void setHealth(float v) {
        if (listo && !level.isClientSide && !muriendo && !sentado() && fase() == 1 && v < getMaxHealth() / 2) {
            v = getMaxHealth() / 2;
            pideFase = true;
        }
        super.setHealth(v);
    }

    @Override
    public void die(DamageSource f) {
        super.die(f);
        if (level.isClientSide) return;
        sueltaPresa();
        surcos.clear();
        enSalto = false;
        muriendo = true;
        entityData.set(ACCION, Movimientos.de("morir").num);
        entityData.set(VEZ, entityData.get(VEZ) + 1);
        suena(SoundEvents.RAVAGER_DEATH, 2, .5f);
    }

    /** Cae de rodillas, alarga las garras y se deshace: 4,5 segundos en vez de 1. El premio sale al final. */
    @Override
    protected void tickDeath() {
        ++deathTime;
        if (level.isClientSide) return;
        ServerLevel w = (ServerLevel) level;
        if (deathTime == 56) suena(SoundEvents.GENERIC_EXPLODE, 1, .5f);
        if (deathTime > 66) w.sendParticles(MORADO, getX(), getY() + .8, getZ(), 14, 1.4, .5, 1.4, .02);
        if (deathTime < 90) return;
        w.sendParticles(ParticleTypes.REVERSE_PORTAL, getX(), getY() + 1, getZ(), 160, 1.2, .7, 1.2, .25);
        suena(SoundEvents.BEACON_DEACTIVATE, 2, .6f);
        DamageSource f = getLastDamageSource() == null ? DamageSource.GENERIC : getLastDamageSource();
        super.dropAllDeathLoot(f);
        if (casa != Vec3.ZERO) Sala.abre(w, casa);
        quitaLanza();
        remove(RemovalReason.KILLED);
    }

    @Override
    protected void dropAllDeathLoot(DamageSource f) {
        // se suelta al final de tickDeath
    }

    @Override
    public void remove(RemovalReason r) {
        if (!level.isClientSide && lanzaClavada != null) lanzaClavada.discard();
        super.remove(r);
    }

    // ---------------------------------------------------------------- cliente

    @Override
    public void onSyncedDataUpdated(EntityDataAccessor<?> k) {
        super.onSyncedDataUpdated(k);
        if (VEZ.equals(k) && level.isClientSide) relojCliente = -ESPERA;
    }

    @Override
    public void tick() {
        super.tick();
        if (!level.isClientSide) return;
        relojCliente++;
        rapidez += ((float) Math.hypot(getX() - xo, getZ() - zo) - rapidez) * .4f;
        avanzaSurcosCliente();
        Mov m = accion();
        if (m != null) efectos(m, relojCliente);
        else if (sentado() && random.nextInt(6) == 0) level.addParticle(CLARO, getX() + random.nextGaussian(), getY() + .3 + random.nextFloat() * 2, getZ() + random.nextGaussian(), 0, .02, 0);
    }

    private void avanzaSurcosCliente() {
        surcos.removeIf(s -> ++s.edad > SURCO_DURA);
        for (Surco s : surcos) {
            Vec3 q = s.punto();
            for (int i = 0; i < 9; i++) level.addParticle(i % 3 == 0 ? CLARO : MORADO, q.x + random.nextGaussian() * .25, q.y + random.nextFloat() * 1.3, q.z + random.nextGaussian() * .25, 0, .05, 0);
            suelo(q, 4, .4);
        }
    }

    private void efectos(Mov m, int t) {
        for (float[] e : m.estela) {
            if (e[0] * 20 < t || e[0] * 20 >= t + 1) continue;
            Vec3 p = enMundo(e[1], e[2], e[3]);
            level.addParticle(random.nextInt(3) == 0 ? CLARO : MORADO, p.x, p.y, p.z, 0, 0, 0);
        }
        for (int i = 0; i < m.golpes.length; i++) if (t == m.golpes[i]) {
            for (Golpe g : Ataques.golpes(m.id, i)) if (g.fuerte()) tiembla(m.id.equals("onda_morada") ? 1.6f : 1);
            if (m.id.equals("clavar")) tiembla(.8f);
            if (m.id.equals("surcos")) for (int a = -24; a <= 24; a += 24) surcos.add(new Surco(position(), frente().yRot((float) Math.toRadians(a))));
        }
        // anillos que se abren desde el centro del área
        for (int i = 0; i < m.golpes.length; i++) {
            int u = t - m.golpes[i];
            if (u < 0 || u > 5) continue;
            for (Golpe g : Ataques.golpes(m.id, i)) if (g.forma() == Forma.CIRCULO && g.fuerte()) anillo(enMundo(0, .15, g.b()), g.a() * (u + 1) / 6, u == 0);
        }
        if (m.id.equals("trono_ataque") && t == Math.round(m.area[0][0] * 20)) {
            anillo(enMundo(0, .15, m.centro(0)), 2, true);
            tiembla(.5f);
        }
        if (m.id.equals("onda_morada") && t > 8 && t < m.golpes[0]) { // la energía entra hacia el núcleo
            for (int i = 0; i < 3 + t / 6; i++) {
                double a = random.nextDouble() * Math.PI * 2, r = 2 + random.nextDouble() * 4;
                Vec3 d = position().add(Math.cos(a) * r, random.nextDouble() * 4, Math.sin(a) * r), v = enMundo(0, 2.2, .8).subtract(d).scale(.09);
                level.addParticle(ParticleTypes.WITCH, d.x, d.y, d.z, v.x, v.y, v.z);
                if (i % 2 == 0) level.addParticle(ParticleTypes.REVERSE_PORTAL, d.x, d.y, d.z, v.x, v.y, v.z);
            }
            if (t % 5 == 0) anillo(position().add(0, .1, 0), 6, false); // hasta dónde llega
        }
        if (m.id.equals("relampago") && t > 10 && t < 21) for (int i = 0; i < 10; i++) {
            level.addParticle(MORADO, getRandomX(.6), getY() + random.nextFloat() * 3.5, getRandomZ(.6), 0, 0, 0);
        }
        if (m.alto(t) > .05 && m.alto(t - 1) <= .05) suelo(position(), 30, 1.2);
    }

    private void anillo(Vec3 c, double r, boolean polvo) {
        int n = (int) (10 + r * 9);
        double a0 = random.nextDouble();
        for (int i = 0; i < n; i++) {
            double a = (i + a0) * Math.PI * 2 / n, x = c.x + Math.cos(a) * r, z = c.z + Math.sin(a) * r;
            level.addParticle(i % 4 == 0 ? CLARO : MORADO, x, c.y, z, 0, .05, 0);
        }
        if (polvo) suelo(c, 50, 1.6);
    }

    private void suelo(Vec3 p, int n, double ancho) {
        BlockState b = level.getBlockState(new BlockPos(p.x, p.y - .5, p.z));
        if (b.getRenderShape() == RenderShape.INVISIBLE) return;
        for (int i = 0; i < n; i++) {
            level.addParticle(new BlockParticleOption(ParticleTypes.BLOCK, b), p.x + random.nextGaussian() * ancho, p.y + .1, p.z + random.nextGaussian() * ancho, random.nextGaussian() * .15, .25 + random.nextFloat() * .2, random.nextGaussian() * .15);
        }
    }

    private void tiembla(float f) {
        temblor.accept(f);
    }

    public float brillo(float parcial) {
        if (sentado()) return Movimientos.de("trono").brillo(tickCount % 80);
        Mov m = accion();
        if (m == null) return 1;
        int t = Math.max(0, relojCliente);
        if (m.id.startsWith("cansado")) return t < 86 ? .4f + .08f * Mth.sin((tickCount + parcial) * .28f) : Mth.lerp(Math.min(1, (t - 86) / 14f), .4f, 1);
        return Mth.lerp(parcial, m.brillo(t), m.brillo(t + 1));
    }

    /** La lanza no se ve en la segunda mitad: está clavada en el suelo. */
    public boolean conLanza() {
        return fase() == 1 && !(accion() != null && accion().id.equals("salto_garras"));
    }

    private PlayState anima(AnimationEvent<Guardian> e) {
        // al acabar un giro completo el hueso queda en -360 grados; se le quitan las vueltas o las desharía delante del jugador
        for (var par : animaciones.getOrCreateAnimationData(getId()).getBoneSnapshotCollection().values()) {
            BoneSnapshot b = par.getRight();
            b.rotationValueX = vuelta(b.rotationValueX);
            b.rotationValueY = vuelta(b.rotationValueY);
            b.rotationValueZ = vuelta(b.rotationValueZ);
        }
        AnimationController<Guardian> c = e.getController();
        String g = fase() == 1 ? "" : "_garras";
        Mov m = accion();
        c.setAnimationSpeed(1);
        if (sentado()) c.setAnimation(new AnimationBuilder().addAnimation(PREFIJO + "trono", EDefaultLoopTypes.LOOP));
        else if (m != null) {
            if (vistaVez != entityData.get(VEZ)) {
                vistaVez = entityData.get(VEZ);
                c.markNeedsReload();
            }
            String luego = m.id.equals("morir") ? "muerto" : m.id.equals("clavar") ? "quieto_garras" : m.id.equals("onda_morada") ? "cansado" + g : "quieto" + g;
            c.setAnimation(new AnimationBuilder().addAnimation(PREFIJO + m.id, EDefaultLoopTypes.PLAY_ONCE).addAnimation(PREFIJO + luego, EDefaultLoopTypes.LOOP));
        } else if (rapidez > .03f) {
            boolean corre = rapidez > .24f;
            // el paso va a la velocidad del suelo: bloques por vuelta entre ticks por vuelta
            float natural = corre ? (fase() == 1 ? 6.09f / 12.8f : 6.9f / 11.2f) : fase() == 1 ? 2.73f / 22 : 2.9f / 20;
            c.setAnimation(new AnimationBuilder().addAnimation(PREFIJO + (corre ? "correr" : "andar") + g, EDefaultLoopTypes.LOOP));
            c.setAnimationSpeed(Mth.clamp(rapidez / natural, .5f, 1.6f));
        } else c.setAnimation(new AnimationBuilder().addAnimation(PREFIJO + "quieto" + g, EDefaultLoopTypes.LOOP));
        return PlayState.CONTINUE;
    }

    private static final String PREFIJO = "animation.guardian.";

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

    // ---------------------------------------------------------------- lo demás

    @Override
    public void addAdditionalSaveData(CompoundTag n) {
        super.addAdditionalSaveData(n);
        if (!listo) return;
        n.putBoolean("Sentado", sentado());
        n.putInt("Mitad", fase());
        n.putDouble("CasaX", casa.x);
        n.putDouble("CasaY", casa.y);
        n.putDouble("CasaZ", casa.z);
        n.putFloat("CasaGiro", casaGiro);
        if (clavada != null) {
            n.putDouble("LanzaX", clavada.x);
            n.putDouble("LanzaY", clavada.y);
            n.putDouble("LanzaZ", clavada.z);
        }
    }

    @Override
    public void readAdditionalSaveData(CompoundTag n) {
        super.readAdditionalSaveData(n);
        fijo = n.getBoolean("Fijo"); // puesto por una estructura: mira hacia donde diga ella
        if (!n.contains("CasaX")) return;
        casa = new Vec3(n.getDouble("CasaX"), n.getDouble("CasaY"), n.getDouble("CasaZ"));
        casaGiro = n.getFloat("CasaGiro");
        entityData.set(SENTADO, n.getBoolean("Sentado"));
        entityData.set(FASE, n.getInt("Mitad"));
        if (n.contains("LanzaX")) clavada = new Vec3(n.getDouble("LanzaX"), n.getDouble("LanzaY"), n.getDouble("LanzaZ"));
        barra.setVisible(!sentado());
    }

    @Override
    public void startSeenByPlayer(ServerPlayer p) {
        super.startSeenByPlayer(p);
        barra.addPlayer(p);
    }

    @Override
    public void stopSeenByPlayer(ServerPlayer p) {
        super.stopSeenByPlayer(p);
        barra.removePlayer(p);
    }

    @Override
    protected float tickHeadTurn(float a, float b) {
        yBodyRot = getYRot();
        return b;
    }

    @Override
    public AABB getBoundingBoxForCulling() {
        return getBoundingBox().inflate(6);
    }

    @Override
    public boolean isPushable() {
        return false;
    }

    @Override
    protected void doPush(Entity e) {
        if (!sentado()) super.doPush(e);
    }

    @Override
    public boolean isPushedByFluid() {
        return false;
    }

    @Override
    public boolean causeFallDamage(float a, float b, DamageSource f) {
        return false;
    }

    @Override
    public boolean canChangeDimensions() {
        return false;
    }

    @Override
    public boolean startRiding(Entity e, boolean f) {
        return false;
    }

    @Override
    public boolean removeWhenFarAway(double d) {
        return false;
    }

    @Override
    protected boolean shouldDespawnInPeaceful() {
        return false;
    }

    @Override
    public boolean canBeAffected(MobEffectInstance e) {
        return false;
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource f) {
        return SoundEvents.IRON_GOLEM_HURT;
    }

    @Override
    protected SoundEvent getDeathSound() {
        return null;
    }

    @Override
    protected void playStepSound(BlockPos p, BlockState b) {
        playSound(SoundEvents.IRON_GOLEM_STEP, .7f, .6f);
    }

    // para las pruebas y el comando
    int esperaDe() {
        return pausa;
    }

    void alaMitad() {
        if (sentado() || fase() != 1) return;
        setHealth(getMaxHealth() / 2 - 1);
    }

    void ponObjetivo(Player p) {
        objetivo = p;
    }
}

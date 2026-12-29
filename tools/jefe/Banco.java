package astralplus.jefe.mobs;

import astralplus.jefe.mobs.Especie.Ataque;
import astralplus.jefe.mobs.Especie.Clip;
import com.mojang.authlib.GameProfile;
import java.util.ArrayList;
import java.util.List;
import java.util.Set;
import java.util.TreeMap;
import java.util.TreeSet;
import java.util.UUID;
import java.util.function.BooleanSupplier;
import java.util.function.Consumer;
import java.util.function.Predicate;
import net.fabricmc.api.DedicatedServerModInitializer;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Holder;
import net.minecraft.core.RegistryAccess;
import net.minecraft.data.BuiltinRegistries;
import net.minecraft.server.MinecraftServer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.BlockTags;
import net.minecraft.util.profiling.InactiveProfiler;
import net.minecraft.world.Difficulty;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.crafting.RecipeManager;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.LightLayer;
import net.minecraft.world.level.biome.Biome;
import net.minecraft.world.level.biome.Biomes;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.chunk.ChunkAccess;
import net.minecraft.world.level.chunk.ChunkSource;
import net.minecraft.world.level.chunk.ChunkStatus;
import net.minecraft.world.level.chunk.EmptyLevelChunk;
import net.minecraft.world.level.chunk.LevelChunk;
import net.minecraft.world.level.dimension.DimensionType;
import net.minecraft.world.level.entity.EntityTypeTest;
import net.minecraft.world.level.entity.LevelEntityGetter;
import net.minecraft.world.level.gameevent.GameEvent;
import net.minecraft.world.level.lighting.LevelLightEngine;
import net.minecraft.world.level.material.Fluid;
import net.minecraft.world.level.material.FluidState;
import net.minecraft.world.level.saveddata.maps.MapItemSavedData;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.scores.Scoreboard;
import net.minecraft.world.ticks.BlackholeTickAccess;
import net.minecraft.world.ticks.LevelTickAccess;

/** Banco de pruebas de los mobs: un mundo falso con suelo y un jugador, sin abrir el juego (tools/jefe/banco.py). No va en el mod. */
public class Banco implements DedicatedServerModInitializer {
    static final Holder<Biome> LLANURA = Holder.direct(BuiltinRegistries.BIOME.get(Biomes.PLAINS));

    /** Un servidor hueco: a los mobs solo les hace falta su contador de ticks. */
    static final MinecraftServer SERVIDOR = hueco();

    private static MinecraftServer hueco() {
        try {
            var f = sun.misc.Unsafe.class.getDeclaredField("theUnsafe");
            f.setAccessible(true);
            return (MinecraftServer) ((sun.misc.Unsafe) f.get(null)).allocateInstance(net.minecraft.server.dedicated.DedicatedServer.class);
        } catch (ReflectiveOperationException x) {
            throw new IllegalStateException(x);
        }
    }

    static class Mundo extends Level {
        final List<Entity> todos = new ArrayList<>();
        final Scoreboard puntos = new Scoreboard();
        int borde = 1000; // a partir de esta z no hay suelo
        private int ids = 2; // siempre par: así decide qué hacer en todos los ticks
        private final ChunkSource trozos = new ChunkSource() {
            public ChunkAccess getChunk(int x, int z, ChunkStatus s, boolean b) { return trozo(x, z); }
            public LevelChunk getChunkNow(int x, int z) { return trozo(x, z); }
            public void tick(BooleanSupplier b, boolean c) { }
            public String gatherStats() { return ""; }
            public int getLoadedChunksCount() { return 1; }
            public LevelLightEngine getLightEngine() { return null; }
            public BlockGetter getLevel() { return Mundo.this; }
        };

        Mundo() {
            super(new ClientLevel.ClientLevelData(Difficulty.NORMAL, false, true), Level.OVERWORLD, Holder.direct(DimensionType.create(java.util.OptionalLong.empty(), true, false, false, true, 1, false, false, true, false, false, 0, 256, 256,
                    BlockTags.INFINIBURN_OVERWORLD, DimensionType.OVERWORLD_EFFECTS, 0)), () -> InactiveProfiler.INSTANCE, false, false, 0);
        }

        LevelChunk trozo(int x, int z) {
            return new EmptyLevelChunk(this, new ChunkPos(x, z), LLANURA) {
                @Override
                public BlockState getBlockState(BlockPos p) { return Mundo.this.getBlockState(p); }
            };
        }

        <T extends Entity> T pon(T e, double x, double y, double z) {
            e.setId(ids += 2);
            e.moveTo(x, y, z, 0, 0);
            todos.add(e);
            return e;
        }

        @Override public MinecraftServer getServer() { return SERVIDOR; }
        @Override public boolean addFreshEntity(Entity e) { e.setId(ids += 2); return todos.add(e); }
        @Override public BlockState getBlockState(BlockPos p) { return (p.getY() < 64 && p.getZ() < borde ? Blocks.STONE : Blocks.AIR).defaultBlockState(); }
        @Override public FluidState getFluidState(BlockPos p) { return getBlockState(p).getFluidState(); }
        @Override public BlockGetter getChunkForCollisions(int x, int z) { return this; }
        @Override public boolean hasChunk(int x, int z) { return true; }
        @Override public int getBrightness(LightLayer l, BlockPos p) { return 15; }
        @Override public int getRawBrightness(BlockPos p, int n) { return 15; }
        @Override public int getMaxLocalRawBrightness(BlockPos p) { return 15; }
        @Override public ChunkSource getChunkSource() { return trozos; }
        @Override public RegistryAccess registryAccess() { return RegistryAccess.BUILTIN.get(); }
        @Override public List<? extends Player> players() { return todos.stream().filter(e -> e instanceof Player).map(e -> (Player) e).toList(); }
        @Override public Holder<Biome> getUncachedNoiseBiome(int x, int y, int z) { return LLANURA; }
        @Override public float getShade(net.minecraft.core.Direction d, boolean b) { return 1; }
        @Override public void sendBlockUpdated(BlockPos p, BlockState a, BlockState b, int n) { }
        @Override public void playSound(Player p, double x, double y, double z, SoundEvent s, SoundSource o, float v, float t) { java.util.Objects.requireNonNull(s); }
        @Override public void playSound(Player p, Entity e, SoundEvent s, SoundSource o, float v, float t) { java.util.Objects.requireNonNull(s); }
        @Override public String gatherChunkSourceStats() { return ""; }
        @Override public Entity getEntity(int n) { return todos.stream().filter(e -> e.getId() == n).findFirst().orElse(null); }
        @Override public MapItemSavedData getMapData(String s) { return null; }
        @Override public void setMapData(String s, MapItemSavedData d) { }
        @Override public int getFreeMapId() { return 0; }
        @Override public void destroyBlockProgress(int a, BlockPos p, int b) { }
        @Override public Scoreboard getScoreboard() { return puntos; }
        @Override public RecipeManager getRecipeManager() { return null; }
        @Override public LevelTickAccess<net.minecraft.world.level.block.Block> getBlockTicks() { return BlackholeTickAccess.emptyLevelList(); }
        @Override public LevelTickAccess<Fluid> getFluidTicks() { return BlackholeTickAccess.emptyLevelList(); }
        @Override public void levelEvent(Player p, int a, BlockPos b, int c) { }
        @Override public void gameEvent(Entity e, GameEvent g, BlockPos p) { }

        @Override
        protected LevelEntityGetter<Entity> getEntities() {
            return new LevelEntityGetter<>() {
                public Entity get(int n) { return getEntity(n); }
                public Entity get(UUID u) { return null; }
                public Iterable<Entity> getAll() { return todos; }
                public <U extends Entity> void get(EntityTypeTest<Entity, U> t, Consumer<U> c) { for (Entity e : List.copyOf(todos)) { U u = t.tryCast(e); if (u != null) c.accept(u); } }
                public void get(AABB b, Consumer<Entity> c) { for (Entity e : List.copyOf(todos)) if (e.getBoundingBox().intersects(b)) c.accept(e); }
                public <U extends Entity> void get(EntityTypeTest<Entity, U> t, AABB b, Consumer<U> c) { get(t, u -> { if (u.getBoundingBox().intersects(b)) c.accept(u); }); }
            };
        }
    }

    static class Jugador extends Player {
        boolean creativo;
        float dano;
        int golpes;

        Jugador(Mundo w) { super(w, BlockPos.ZERO, 0, new GameProfile(UUID.randomUUID(), "prueba")); }
        @Override public boolean isSpectator() { return false; }
        @Override public boolean isCreative() { return creativo; }

        @Override
        public boolean hurt(DamageSource f, float d) {
            dano = d;
            golpes++;
            return true;
        }
    }

    static int fallos, bien;

    static void mira(String que, boolean ok, String mas) {
        if (ok) bien++;
        else fallos++;
        System.out.println("BANCO " + (ok ? "bien " : "FALLO ") + que + " " + mas);
    }

    /** Un mob y un jugador a d bloques. En cada tick, el jugador hace lo que diga `hace` (acción, ticks desde que empezó). */
    interface Hace { void va(Jugador j, Criatura c, String accion, int t); }

    record Fin(Criatura c, Jugador j, TreeMap<String, String> golpes, Set<String> acciones, Mundo w) { }

    static Fin pelea(Especie e, double d, double alto, int ticks, int borde, boolean sigue, Hace hace) {
        Mundo w = new Mundo();
        w.borde = borde;
        Criatura c = w.pon(new Criatura(Mobs.TIPOS.get(e), w, e), 0, 64, 0);
        Jugador j = w.pon(new Jugador(w), 0, 64 + alto, d);
        TreeMap<String, String> golpes = new TreeMap<>();
        Set<String> acciones = new TreeSet<>();
        String antes = "";
        int t = 0;
        for (int i = 0; i < ticks; i++) {
            if (sigue) { // el jugador se queda siempre a la misma distancia, delante
                Vec3 q = c.enMundo(0, 0, d);
                j.setPos(q.x, 64 + alto, q.z);
            }
            int n = j.golpes;
            for (Entity x : List.copyOf(w.todos)) if (x != j && !x.isRemoved()) x.tick();
            w.todos.removeIf(Entity::isRemoved);
            Clip a = c.accion();
            String s = a == null ? "" : a.id();
            t = s.equals(antes) ? t + 1 : 0;
            antes = s;
            if (!s.isEmpty()) acciones.add(s);
            if (j.golpes > n) golpes.merge(s, "tick " + t + " daño " + j.dano + " (×" + (j.golpes - n) + ")", (x, y) -> x.contains(y) ? x : x + "; " + y);
            hace.va(j, c, s, t);
        }
        return new Fin(c, j, golpes, acciones, w);
    }

    @Override
    public void onInitializeServer() {
        try {
            prueba();
        } catch (Throwable x) {
            x.printStackTrace(System.out);
            fallos++;
        }
        System.out.println("BANCO RESUMEN bien=" + bien + " fallos=" + fallos);
        System.exit(fallos == 0 ? 0 : 3);
    }

    static void prueba() {
        Hace nada = (j, c, a, t) -> { };
        for (Especie e : Especie.values()) {
            Fin f = pelea(e, 12, 0, 200, 1000, false, nada);
            mira(e.id + ".se_acerca", f.c.distanceTo(f.j) < 12 && !f.acciones.isEmpty(), "queda a " + f.c.distanceTo(f.j) + " " + f.acciones);
            f = pelea(e, 6, 0, 200, 1000, false, (j, c, a, t) -> j.creativo = j.getAbilities().invulnerable = true);
            mira(e.id + ".deja_en_paz_al_creativo", f.j.golpes == 0, "");
            for (Ataque a : e.ataques) {
                String clip = a.id();
                boolean onda = clip.equals("golpe_suelo") || clip.equals("pisada"), lanzado = Set.of("carga", "salto", "picado", "embestida").contains(clip);
                double d = clip.equals("carga") || clip.equals("red") ? 9 : clip.equals("golpe_suelo") ? 4.5 : (Math.max(a.min(), .8) + a.max()) / 2;
                boolean sigue = !lanzado;
                f = pelea(e, d, 0, 600, 1000, sigue, nada);
                String g = String.valueOf(f.golpes);
                if (clip.equals("red")) {
                    Fin v = pelea(e, 9, 7, 300, 1000, true, (j, c, s, t) -> { if (j.hasEffect(Mobs.ENREDO)) j.creativo = false; });
                    mira("anansi.red_alcanza_a_quien_vuela", v.j.hasEffect(Mobs.ENREDO) || v.j.getActiveEffects().size() > 0, v.acciones + " " + v.j.getActiveEffects());
                    mira("anansi.red_no_hace_dano", v.j.golpes == 0, "");
                    continue;
                }
                if (clip.equals("rugido")) {
                    double[] empuje = {0};
                    int[] danos = {0};
                    Fin v = pelea(e, d, 0, 600, 1000, true, (j, c, s, t) -> {
                        if (s.equals("rugido")) empuje[0] = Math.max(empuje[0], j.getDeltaMovement().horizontalDistance());
                        else j.setDeltaMovement(Vec3.ZERO);
                    });
                    mira(e.id + ".rugido_empuja_sin_dano", empuje[0] > .8 && !v.golpes.containsKey("rugido"), empuje[0] + " " + v.golpes);
                    empuje[0] = 0;
                    v = pelea(e, d, 0, 600, 1000, false, (j, c, s, t) -> {
                        if (!s.equals("rugido")) j.setDeltaMovement(Vec3.ZERO);
                        else {
                            if (t == 10) j.setPos(c.enMundo(0, 0, -4));
                            empuje[0] = Math.max(empuje[0], j.getDeltaMovement().horizontalDistance());
                        }
                    });
                    mira(e.id + ".rugido_se_esquiva", v.acciones.contains("rugido") && empuje[0] == 0, empuje[0] + " " + v.acciones);
                    continue;
                }
                Clip c = e.clip(e.numero(clip));
                String cae = f.golpes.getOrDefault(clip, "") + (clip.equals("carga") ? f.golpes.getOrDefault("", "") : "");
                mira(e.id + "." + clip + "_pega_lo_del_diseno", cae.contains("daño " + a.golpe().dano() + " (×1)"), g);
                if (c.golpes().length > 0) {
                    int min = c.golpes()[0];
                    mira(e.id + "." + clip + "_avisa", java.util.regex.Pattern.compile("tick (\\d+)").matcher(cae).results().allMatch(m -> Integer.parseInt(m.group(1)) >= min), "golpe en el tick " + min + " " + cae);
                }
                // quien se aparta a tiempo no recibe nada
                int cuando = c.golpes().length > 0 ? c.golpes()[0] - 2 : 0;
                Fin h = pelea(e, d, 0, 500, 1000, false, (j, m, s, t) -> {
                    if (onda && s.equals(clip)) j.setPos(j.getX(), t >= cuando ? 64.9 : 64, j.getZ());
                    else if (!onda && s.equals(clip) && t == cuando) {
                        Vec3 q = clip.equals("carga") ? m.enMundo(3.5, 0, 7) : e.vuela() ? m.enMundo(5, 0, 5) : m.enMundo(0, 0, -5);
                        j.setPos(q.x, 64, q.z);
                    }
                });
                mira(e.id + "." + clip + "_se_esquiva", h.acciones.contains(clip) && !h.golpes.containsKey(clip), h.acciones + " " + h.golpes);
            }
        }
        Fin b = pelea(Especie.RINOCERONTE, 9, 0, 400, 13, false, (j, c, a, t) -> { if (a.equals("carga") && t == 0) j.setPos(8, 64, 5); });
        mira("rinoceronte.no_se_tira_de_la_isla", b.c.getY() > 63.9 && b.acciones.contains("carga"), b.c.position() + " " + b.acciones);
        // la guardia: no persigue a nadie lejos de su puesto
        Fin g = pelea(Especie.GUARDIA, 20, 0, 900, 1000, false, (j, c, a, t) -> j.setPos(0, 64, Math.min(60, c.getZ() + 6)));
        mira("guardia.no_se_aleja_de_su_puesto", g.c.getZ() < Criatura.PUESTO + 4, "acaba en z=" + g.c.getZ());
        // la pantera tampoco salta al vacío, y los que vuelan no se caen ni se van solos
        b = pelea(Especie.PANTERA, 5, 0, 400, 3, false, nada);
        mira("pantera.no_salta_al_vacio", b.c.getY() > 63.9 && b.acciones.contains("salto"), b.c.position() + " " + b.acciones);
        for (Especie e : new Especie[]{Especie.ENJAMBRE, Especie.AEREA}) {
            b = pelea(e, 8, 9, 400, 1000, false, nada);
            mira(e.id + ".alcanza_a_quien_vuela", b.j.golpes > 0, b.golpes + " " + b.c.position());
            b = pelea(e, 200, 0, 900, 1000, false, nada);
            mira(e.id + ".vuela_solo_sin_caerse", b.c.getY() > 45 && b.c.getY() < 90 && (e == Especie.ENJAMBRE || Math.hypot(b.c.getX(), b.c.getZ()) < 24) && b.c.position().distanceTo(new Vec3(0, 64, 0)) > .5, String.valueOf(b.c.position()));
        }
        g = pelea(Especie.AEREA, 14, 4, 1500, 1000, false, (j, c, a, t) -> j.setPos(0, 68, Math.min(90, c.getZ() + 9)));
        mira("guardia_aerea.no_se_aleja_de_su_puesto", g.c.getZ() < Criatura.PUESTO_AIRE + 14, "acaba en z=" + g.c.getZ());
        reparto(Especie.RINOCERONTE, 25);
        reparto(Especie.PANTERA, 25);
        reparto(Especie.COCODRILO, 25);
        reparto(Especie.SIMBI, 20);
        reparto(Especie.ELEFANTE, 8);
        reparto(Especie.ENJAMBRE, 12);
        reparto(Especie.ANANSI, 25);
        reparto(Especie.GORILA, 8);
        // un compañero no recibe daño
        Mundo w = new Mundo();
        Criatura x = w.pon(new Criatura(Mobs.TIPOS.get(Especie.GORILA), w, Especie.GORILA), 0, 64, 0), y = w.pon(new Criatura(Mobs.TIPOS.get(Especie.DEMONIO), w, Especie.DEMONIO), 1.5, 64, 2);
        w.pon(new Jugador(w), 0, 64, 2.5);
        for (int i = 0; i < 300; i++) { x.tick(); y.tick(); }
        mira("no_se_pegan_entre_ellos", x.getHealth() == 160 && y.getHealth() == 40, x.getHealth() + " " + y.getHealth());
    }

    /** Diez minutos de apariciones en un bioma con espíritus demonio (peso 40) y otro mob: nadie debe llenar el sitio de los demás. */
    static void reparto(Especie otro, int peso) {
        java.util.Random r = new java.util.Random(7);
        Mundo w = new Mundo();
        int pareja = 0, maxDemonios = 0, maxTodos = 0, sumaDemonios = 0, sumaOtros = 0, conOtro = 0, veces = 0;
        for (int i = 0; i < 12000; i++) {
            Especie e = r.nextInt(40 + peso) < 40 ? Especie.DEMONIO : otro;
            BlockPos p = new BlockPos(r.nextInt(240) - 120, 64 + 40 * r.nextInt(3), r.nextInt(240) - 120);
            for (int n = e == Especie.DEMONIO ? 1 + r.nextInt(2) : 1; n > 0; n--) {
                BlockPos q = p.offset(r.nextInt(6), 0, r.nextInt(6));
                if (Mobs.hayHueco(e, w, q)) w.pon(new Criatura(Mobs.TIPOS.get(e), w, e), q.getX(), q.getY(), q.getZ());
            }
            if (i % 40 == 0 && !w.todos.isEmpty()) w.todos.remove(r.nextInt(w.todos.size())); // los que mueren o se van
            if (i % 200 != 199) continue;
            veces++;
            int otros = 0;
            for (Entity x : w.todos) {
                List<Criatura> cerca = w.getEntitiesOfClass(Criatura.class, new AABB(x.blockPosition()).inflate(48));
                maxTodos = Math.max(maxTodos, cerca.size());
                int demonios = (int) cerca.stream().filter(c -> c.especie == Especie.DEMONIO).count();
                maxDemonios = Math.max(maxDemonios, demonios);
                if (((Criatura) x).especie == Especie.DEMONIO) pareja = Math.max(pareja, demonios);
                if (((Criatura) x).especie == otro) otros++;
            }
            sumaOtros += otros;
            sumaDemonios += w.todos.size() - otros;
            if (otros > 0) conOtro++;
        }
        String mas = "de media " + sumaDemonios / veces + " demonios y " + sumaOtros * 10 / veces / 10f + " de " + otro.id + "; grupos de " + pareja + " demonios; junto a cualquier mob, como mucho " + maxDemonios + " demonios y " + maxTodos + " en total";
        mira("reparto." + otro.id + "_tiene_sitio", conOtro >= veces * .9, mas);
        mira("reparto." + otro.id + "_demonios_de_dos_en_dos", pareja <= 2 && maxDemonios <= 4, mas);
        mira("reparto." + otro.id + "_nunca_mas_de_5", maxTodos <= 5, mas);
    }
}

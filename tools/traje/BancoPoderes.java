package astralplus.traje;

import com.github.alexnijjar.ad_astra.items.OxygenTankItem;
import com.github.alexnijjar.ad_astra.items.armour.JetSuit;
import com.github.alexnijjar.ad_astra.items.armour.NetheriteSpaceSuit;
import com.github.alexnijjar.ad_astra.items.armour.SpaceSuit;
import com.github.alexnijjar.ad_astra.registry.ModFluids;
import com.github.alexnijjar.ad_astra.registry.ModItems;
import com.github.alexnijjar.ad_astra.util.ModKeyBindings;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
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
import net.fabricmc.fabric.api.transfer.v1.context.ContainerItemContext;
import net.fabricmc.fabric.api.transfer.v1.fluid.FluidVariant;
import net.fabricmc.fabric.api.transfer.v1.transaction.Transaction;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Holder;
import net.minecraft.core.Registry;
import net.minecraft.core.RegistryAccess;
import net.minecraft.data.BuiltinRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.TranslatableComponent;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.MinecraftServer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.BlockTags;
import net.minecraft.util.profiling.InactiveProfiler;
import net.minecraft.world.Difficulty;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.animal.IronGolem;
import net.minecraft.world.entity.animal.Wolf;
import net.minecraft.world.entity.monster.Zombie;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.AbstractContainerMenu;
import net.minecraft.world.inventory.CraftingContainer;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.crafting.ArmorDyeRecipe;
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
import net.minecraft.world.scores.PlayerTeam;
import net.minecraft.world.scores.Scoreboard;
import net.minecraft.world.ticks.BlackholeTickAccess;
import net.minecraft.world.ticks.LevelTickAccess;
import team.reborn.energy.api.EnergyStorage;

/** Banco de pruebas de los poderes y el vuelo: un mundo falso, jugadores de mentira y Ad Astra y Per Aspera de verdad, sin
 *  abrir el juego (tools/traje/banco.py). No va en el mod. */
public class BancoPoderes implements DedicatedServerModInitializer {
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
        final java.util.Map<BlockPos, BlockState> cambiados = new java.util.HashMap<>();
        final RecipeManager libro = new RecipeManager();
        final List<String> sonidos = new ArrayList<>();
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
        @Override public BlockState getBlockState(BlockPos p) { return cambiados.getOrDefault(p, (p.getY() < 64 && p.getZ() < borde ? Blocks.STONE : Blocks.AIR).defaultBlockState()); }
        @Override public boolean setBlock(BlockPos p, BlockState b, int a, int n) { cambiados.put(p.immutable(), b); return true; }
        void hora(long t) { ((ClientLevel.ClientLevelData) levelData).setGameTime(t); }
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
        @Override public void playSound(Player p, double x, double y, double z, SoundEvent s, SoundSource o, float v, float t) { sonidos.add(s.getLocation().getPath()); }
        @Override public void playSound(Player p, Entity e, SoundEvent s, SoundSource o, float v, float t) { java.util.Objects.requireNonNull(s); }
        @Override public String gatherChunkSourceStats() { return ""; }
        @Override public Entity getEntity(int n) { return todos.stream().filter(e -> e.getId() == n).findFirst().orElse(null); }
        @Override public MapItemSavedData getMapData(String s) { return null; }
        @Override public void setMapData(String s, MapItemSavedData d) { }
        @Override public int getFreeMapId() { return 0; }
        @Override public void destroyBlockProgress(int a, BlockPos p, int b) { }
        @Override public Scoreboard getScoreboard() { return puntos; }
        @Override public RecipeManager getRecipeManager() { return libro; }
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
        String aviso = "";
        boolean creativo;

        Jugador(Mundo w, double x, double z) {
            super(w, BlockPos.ZERO, 0, new GameProfile(UUID.randomUUID(), "prueba"));
            w.pon(this, x, 64, z);
            setOnGround(true);
        }

        @Override public boolean isSpectator() { return false; }
        @Override public boolean isCreative() { return creativo; }
        @Override public void displayClientMessage(Component c, boolean arriba) { aviso = ((TranslatableComponent) c).getKey(); }

        Jugador viste(String... piezas) {
            for (String n : piezas) {
                PiezaTraje p = TrajeMod.PIEZAS.get("vibranium_" + n);
                setItemSlot(p.getSlot(), n.equals("chestplate") ? p.cargada() : new ItemStack(p));
            }
            return this;
        }

        Jugador entero() { return viste("helmet", "chestplate", "leggings", "boots"); }
        ItemStack pecho() { return getItemBySlot(EquipmentSlot.CHEST); }
        void tecla(ModKeyBindings.Key k, boolean si) { ModKeyBindings.pressedKeyOnServer(getUUID(), k, si); }

        float recibe(DamageSource s, float d) {
            setHealth(getMaxHealth());
            invulnerableTime = 0;
            float antes = getHealth();
            hurt(s, d);
            return antes - getHealth();
        }
    }

    static int fallos, bien;

    static void mira(String que, boolean ok, Object mas) {
        if (ok) bien++;
        else fallos++;
        System.out.println("BANCO " + (ok ? "bien " : "FALLO ") + que + " " + mas);
    }

    @Override
    public void onInitializeServer() {
        try {
            if (System.getProperty("recetas") != null) recetas();
            else prueba();
        } catch (Throwable x) {
            x.printStackTrace(System.out);
            mira("sin_errores", false, x);
        }
        System.out.println("BANCO RESUMEN bien=" + bien + " fallos=" + fallos);
        System.out.flush();
        Runtime.getRuntime().halt(0);
    }

    /** Create, Tinkers y Minecraft leen las recetas con sus propios lectores. Lo que en el pack crean sus scripts u otros mods
     *  (test_traje comprueba que existe) se sustituye por un objeto vacío. */
    static void recetas() throws Exception {
        for (String n : new String[] {"createastral:navigation_mechanism", "createastral:subatomic_ingot", "createastral:pure_star_shard", "techreborn:industrial_circuit"})
            if (!Registry.ITEM.containsKey(new ResourceLocation(n))) Registry.register(Registry.ITEM, new ResourceLocation(n), new Item(new Item.Properties()));
        List<net.minecraft.world.item.crafting.Recipe<?>> todas = new ArrayList<>();
        for (String n : System.getProperty("recetas").split(",")) {
            JsonObject r;
            try (var i = new java.io.InputStreamReader(BancoPoderes.class.getResourceAsStream("/data/astralplus_traje/recipes/" + n + ".json"), "UTF-8")) {
                r = JsonParser.parseReader(i).getAsJsonObject();
            }
            try {
                var lector = Registry.RECIPE_SERIALIZER.get(new ResourceLocation(r.get("type").getAsString()));
                var x = lector.fromJson(TrajeMod.id(n), r);
                ItemStack sale = x.getResultItem();
                todas.add(x);
                mira("receta." + n, sale.getItem() instanceof PiezaTraje || sale.getItem() instanceof Material, sale + " " + x.getClass().getSimpleName());
            } catch (Exception e) {
                mira("receta." + n, false, e);
            }
        }
        BancoDespertar.prueba(todas);
    }

    static void prueba() {
        Mundo w = new Mundo();
        Jugador j = new Jugador(w, 0, 0).entero();
        PiezaTraje pechera = (PiezaTraje) j.pecho().getItem();

        // ---------- Energía y vuelo ----------
        mira("energia.triple", pechera.getEnergyCapacity() == 1_050_000, pechera.getEnergyCapacity());
        mira("energia.solo_en_la_pechera", TrajeMod.PIEZAS.values().stream().filter(p -> p.getEnergyCapacity() > 0).count() == 1, "");
        EnergyStorage bateria = ContainerItemContext.withInitial(new ItemStack(pechera)).find(EnergyStorage.ITEM);
        try (Transaction t = Transaction.openOuter()) {
            mira("energia.se_carga_en_las_maquinas", bateria != null && bateria.getCapacity() == 1_050_000 && bateria.insert(100_000, t) == 512, bateria);
        }
        mira("vuelo.conjunto_completo", JetSuit.hasFullSet(j) && NetheriteSpaceSuit.hasFullSet(j), "");
        Jugador mezcla = new Jugador(w, 40, 0).viste("chestplate", "leggings", "boots");
        mira("vuelo.sin_casco_no", !JetSuit.hasFullSet(mezcla), "");
        mezcla.setItemSlot(EquipmentSlot.HEAD, new ItemStack(ModItems.JET_SUIT_HELMET));
        mira("vuelo.mezclado_con_jet_suit", JetSuit.hasFullSet(mezcla), "");

        j.setOnGround(false);
        j.setPos(0, 90, 0);
        j.tecla(ModKeyBindings.Key.JUMP, true);
        long e0 = pechera.getStoredEnergy(j.pecho());
        pechera.fly(j, j.pecho());
        mira("vuelo.apagado_no_vuela", j.getDeltaMovement().y <= 0 && pechera.getStoredEnergy(j.pecho()) == e0, j.getDeltaMovement());
        j.pecho().getOrCreateTag().putBoolean("toggle_on", true);
        for (int i = 0; i < 100; i++) pechera.fly(j, j.pecho());
        double gasto = (e0 - pechera.getStoredEnergy(j.pecho())) / 100.;
        mira("vuelo.sube", j.getDeltaMovement().y > .1, j.getDeltaMovement());
        mira("vuelo.quieto_43_min", Math.abs(pechera.getEnergyCapacity() / gasto / 1200 - 43.75) < .1, pechera.getEnergyCapacity() / gasto / 1200);
        mira("vuelo.sin_correr_no_planea", !pechera.useCustomElytra(j, j.pecho(), false), "");
        j.tecla(ModKeyBindings.Key.SPRINT, true);
        long e1 = pechera.getStoredEnergy(j.pecho());
        for (int i = 0; i < 100; i++) pechera.fly(j, j.pecho());
        gasto = (e1 - pechera.getStoredEnergy(j.pecho())) / 100.;
        mira("vuelo.rapido_21_min", Math.abs(pechera.getEnergyCapacity() / gasto / 1200 - 21.875) < .1, pechera.getEnergyCapacity() / gasto / 1200);
        mira("vuelo.rapido_planea", pechera.useCustomElytra(j, j.pecho(), false) && j.isFallFlying(), "");
        Jugador amigo = new Jugador(w, 60, 0).entero();
        amigo.pecho().getOrCreateTag().putBoolean("toggle_on", true);
        amigo.setOnGround(false);
        amigo.tecla(ModKeyBindings.Key.JUMP, true);
        pechera.fly(amigo, amigo.pecho()); // un amigo quieto en el aire
        mira("vuelo.un_amigo_no_te_lo_corta", pechera.useCustomElytra(j, j.pecho(), false) && !pechera.useCustomElytra(amigo, amigo.pecho(), false), "");
        pechera.setStoredEnergy(j.pecho(), 0);
        mira("vuelo.sin_energia_no", !pechera.useCustomElytra(j, j.pecho(), false), "");

        // ---------- Oxígeno ----------
        mira("oxigeno.pechera_cargada", SpaceSuit.hasOxygenatedSpaceSuit(j) && pechera.getAmount(j.pecho()) == 405_000, pechera.getAmount(j.pecho()));
        j.setItemSlot(EquipmentSlot.CHEST, new ItemStack(pechera));
        mira("oxigeno.vacia_no", !SpaceSuit.hasOxygenatedSpaceSuit(j), "");
        ItemStack botella = new ItemStack(ModItems.OXYGEN_TANK);
        OxygenTankItem tipo = (OxygenTankItem) botella.getItem();
        tipo.setFluid(botella, FluidVariant.of(ModFluids.OXYGEN_STILL));
        tipo.setAmount(botella, tipo.getTankSize());
        j.setItemInHand(InteractionHand.MAIN_HAND, botella);
        var r = TrajeMod.botella(j, w, InteractionHand.MAIN_HAND);
        mira("oxigeno.botella", r.getResult().consumesAction() && pechera.getAmount(j.pecho()) == tipo.getTankSize() && tipo.getAmount(j.getMainHandItem()) == 0, pechera.getAmount(j.pecho()));
        j.setItemInHand(InteractionHand.MAIN_HAND, ItemStack.EMPTY);
        mira("temperatura.como_el_jet_suit", pechera.getTemperatureThreshold().equals(ModItems.JET_SUIT.getTemperatureThreshold()), pechera.getTemperatureThreshold());

        // ---------- Daño ----------
        Jugador desnudo = new Jugador(w, 80, 0), entero = new Jugador(w, 90, 0).entero(), una = new Jugador(w, 95, 0).viste("leggings");
        mira("dano.sin_traje", desnudo.recibe(DamageSource.MAGIC, 8) == 8, "");
        mira("dano.la_mitad_con_las_cuatro", Math.abs(entero.recibe(DamageSource.MAGIC, 8) - 4) < .01, "");
        mira("dano.12_5_por_pieza", Math.abs(una.recibe(DamageSource.MAGIC, 8) - 7) < .01, "");
        float vacio = entero.recibe(DamageSource.OUT_OF_WORLD, 8);
        mira("dano.el_vacio_no", Math.abs(vacio - 8) < .01, vacio);
        entero.setHealth(20);
        entero.invulnerableTime = 0;
        mira("botas.sin_dano_de_caida", !entero.causeFallDamage(30, 1, DamageSource.FALL) && entero.getHealth() == 20, entero.getHealth());
        desnudo.invulnerableTime = 0;
        desnudo.setHealth(20);
        mira("botas.sin_ellas_si", desnudo.causeFallDamage(12, 1, DamageSource.FALL) && desnudo.getHealth() < 20, desnudo.getHealth());

        // ---------- Energía y fuerza con los golpes ----------
        Zombie z = w.pon(new Zombie(EntityType.ZOMBIE, w), 91, 64, 0);
        entero.setItemSlot(EquipmentSlot.CHEST, new ItemStack(pechera));
        entero.recibe(DamageSource.mobAttack(z), 6);
        mira("golpes.cargan_500_por_punto", pechera.getStoredEnergy(entero.pecho()) == 3000, pechera.getStoredEnergy(entero.pecho()));
        mira("golpes.guardan_la_mitad", Math.abs(Poderes.fuerza(entero.pecho()) - 3) < .01, Poderes.fuerza(entero.pecho()));
        z.hurt(DamageSource.playerAttack(entero), 4);
        mira("golpes.dados_tambien", Math.abs(Poderes.fuerza(entero.pecho()) - 5) < .01, Poderes.fuerza(entero.pecho()));
        entero.recibe(DamageSource.MAGIC, 8);
        mira("golpes.solo_de_alguien", Math.abs(Poderes.fuerza(entero.pecho()) - 5) < .01, "");
        pechera.setStoredEnergy(entero.pecho(), 1_049_999);
        for (int i = 0; i < 12; i++) entero.recibe(DamageSource.mobAttack(z), 6);
        mira("golpes.no_pasan_del_tope", pechera.getStoredEnergy(entero.pecho()) == 1_050_000 && Poderes.fuerza(entero.pecho()) == 20 && entero.aviso.endsWith(".cargada"), entero.aviso);

        // ---------- La onda ----------
        w.todos.clear();
        Jugador p = new Jugador(w, 200, 0).entero();
        p.setShiftKeyDown(true);
        p.pecho().getOrCreateTag().putFloat(Poderes.FUERZA, 20);
        for (int i = 0; i < 40; i++) Poderes.tick(p);
        mira("onda.sin_enemigos_no_se_gasta", Poderes.fuerza(p.pecho()) == 20, "");
        IronGolem cerca = w.pon(new IronGolem(EntityType.IRON_GOLEM, w), 203, 64, 0), tranquilo = w.pon(new IronGolem(EntityType.IRON_GOLEM, w), 200, 64, 2);
        cerca.setTarget(p);
        Zombie empujado = w.pon(new Zombie(EntityType.ZOMBIE, w), 203, 64, 1);
        empujado.getAttribute(Attributes.MAX_HEALTH).setBaseValue(100);
        empujado.setHealth(100);
        Zombie lejos = w.pon(new Zombie(EntityType.ZOMBIE, w), 206, 64, 0), equipo = w.pon(new Zombie(EntityType.ZOMBIE, w), 198, 64, 0);
        Jugador otro = new Jugador(w, 201, 1);
        Wolf perro = w.pon(new Wolf(EntityType.WOLF, w), 199, 64, 1);
        perro.setTame(true);
        perro.setTarget(p);
        PlayerTeam q = w.puntos.addPlayerTeam("wakanda");
        w.puntos.addPlayerToTeam(p.getScoreboardName(), q);
        w.puntos.addPlayerToTeam(equipo.getScoreboardName(), q);
        p.setShiftKeyDown(false);
        Poderes.tick(p);
        p.setShiftKeyDown(true);
        for (int i = 0; i < 19; i++) Poderes.tick(p);
        mira("onda.antes_de_1_segundo_no", cerca.getHealth() == cerca.getMaxHealth(), "");
        Poderes.tick(p);
        mira("onda.20_de_dano", Math.abs(cerca.getMaxHealth() - cerca.getHealth() - 20) < .01, cerca.getHealth());
        mira("onda.empuja", empujado.getDeltaMovement().x > .2, empujado.getDeltaMovement());
        mira("onda.lejos_no", lejos.getHealth() == lejos.getMaxHealth(), "");
        mira("onda.ni_equipo_ni_jugadores_ni_mascotas", equipo.getHealth() == equipo.getMaxHealth() && otro.getHealth() == otro.getMaxHealth()
                && perro.getHealth() == perro.getMaxHealth() && tranquilo.getHealth() == tranquilo.getMaxHealth(), "");
        mira("onda.se_gasta_y_no_se_recarga_sola", Poderes.fuerza(p.pecho()) == 0, Poderes.fuerza(p.pecho()));

        // ---------- Pantalones y casco ----------
        double paso = p.getAttributeValue(Attributes.MOVEMENT_SPEED);
        p.setShiftKeyDown(false);
        p.setSprinting(true);
        double corre = p.getAttributeValue(Attributes.MOVEMENT_SPEED);
        Poderes.tick(p);
        Poderes.tick(p);
        mira("pantalones.30_mas_rapido", Math.abs(p.getAttributeValue(Attributes.MOVEMENT_SPEED) / corre - 1.3) < .001, p.getAttributeValue(Attributes.MOVEMENT_SPEED) / corre);
        p.setSprinting(false);
        Poderes.tick(p);
        mira("pantalones.solo_al_correr", Math.abs(p.getAttributeValue(Attributes.MOVEMENT_SPEED) - paso) < 1e-6, "");
        p.setSprinting(true);
        Poderes.tick(p);
        p.setItemSlot(EquipmentSlot.LEGS, ItemStack.EMPTY);
        Poderes.tick(p);
        mira("pantalones.al_quitarlos_se_va", Math.abs(p.getAttributeValue(Attributes.MOVEMENT_SPEED) - corre) < 1e-6, "");
        mira("casco.ve_de_noche", p.hasEffect(MobEffects.NIGHT_VISION) && Poderes.modo(p) == 1, "");
        p.getItemBySlot(EquipmentSlot.HEAD).getOrCreateTag().putInt(Poderes.MODO, 2);
        mira("casco.uno_de_la_0_2_0_sigue_valiendo", Poderes.modo(p) == 1, Poderes.modo(p));
        Poderes.cambiaModo(p);
        Poderes.tick(p);
        mira("casco.apagado", Poderes.modo(p) == 0 && p.aviso.endsWith("casco.0") && !p.hasEffect(MobEffects.NIGHT_VISION), "");
        p.addEffect(new MobEffectInstance(MobEffects.NIGHT_VISION, 300));
        Poderes.tick(p);
        mira("casco.no_quita_una_pocion", p.hasEffect(MobEffects.NIGHT_VISION), "");
        Poderes.cambiaModo(p);
        mira("casco.la_tecla_lo_vuelve_a_encender", Poderes.modo(p) == 1 && p.aviso.endsWith("casco.1"), p.aviso);

        // ---------- Detalles ----------
        CraftingContainer mesa = new CraftingContainer(new AbstractContainerMenu(null, 0) { @Override public boolean stillValid(Player x) { return true; } }, 2, 1);
        mesa.setItem(0, new ItemStack(pechera));
        mesa.setItem(1, new ItemStack(Items.RED_DYE));
        ArmorDyeRecipe tinte = new ArmorDyeRecipe(TrajeMod.id("tinte"));
        mira("tinte.no_se_gasta", !tinte.matches(mesa, w), "");
        mesa.setItem(0, new ItemStack(Items.LEATHER_CHESTPLATE));
        mira("tinte.el_cuero_si", tinte.matches(mesa, w), "");
        List<Component> texto = new ArrayList<>();
        for (PiezaTraje x : TrajeMod.PIEZAS.values()) x.appendHoverText(new ItemStack(x), w, texto, TooltipFlag.Default.NORMAL);
        mira("textos.descripcion", texto.size() == 10, texto.size());
        mira("material.se_repara_con_lingotes", pechera.isValidRepairItem(new ItemStack(pechera), new ItemStack(TrajeMod.MATERIALES.get("vibranium_ingot"))), "");
        mira("material.el_circuito_brilla", new ItemStack(TrajeMod.MATERIALES.get("quantum_circuit")).hasFoil() && !new ItemStack(TrajeMod.MATERIALES.get("vibranium_plate")).hasFoil(), "");
    }
}

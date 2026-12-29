package astralplus.jefe.mobs;

import astralplus.jefe.JefeMod;
import astralplus.jefe.Trono;
import java.util.EnumMap;
import java.util.List;
import java.util.Map;
import java.util.Random;
import java.util.stream.Stream;
import net.fabricmc.fabric.api.biome.v1.BiomeModifications;
import net.fabricmc.fabric.api.biome.v1.BiomeSelectors;
import net.fabricmc.fabric.api.object.builder.v1.entity.FabricEntityTypeBuilder;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Registry;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.tags.FluidTags;
import net.minecraft.world.Difficulty;
import net.minecraft.world.effect.MobEffect;
import net.minecraft.world.effect.MobEffectCategory;
import net.minecraft.world.entity.EntityDimensions;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.entity.SpawnPlacements;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.SpawnEggItem;
import net.minecraft.world.level.EntityGetter;
import net.minecraft.world.level.ServerLevelAccessor;
import net.minecraft.world.level.biome.Biome;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.AABB;

/** Registro de los mobs de Wakanda y dónde aparecen. Sin Eden Ring instalado no aparecen solos: quedan sus huevos. */
public final class Mobs {
    public static final Map<Especie, EntityType<Criatura>> TIPOS = new EnumMap<>(Especie.class);
    public static final EntityType<Red> RED = FabricEntityTypeBuilder.<Red>create(MobCategory.MISC, Red::new)
            .dimensions(EntityDimensions.fixed(.8f, .8f)).disableSaving().disableSummon().trackRangeBlocks(64).trackedUpdateRate(1).forceTrackedVelocityUpdates(true).build();
    /** Enredado: anda más lento; en el aire, el lado del cliente frena el vuelo sin cortarlo (JefeCliente). */
    public static final MobEffect ENREDO = new MobEffect(MobEffectCategory.HARMFUL, 0xb27bff) {
    }.addAttributeModifier(Attributes.MOVEMENT_SPEED, "5b0f0b6e-3f0a-4f7e-9d3c-6a2f8f1c7e21", -.6, AttributeModifier.Operation.MULTIPLY_TOTAL);
    private static final int[][] HUEVOS = {{0x241a3a, 0xb04bff}, {0x55555c, 0x1f4fa8}, {0x1d1730, 0xd09a35}, {0x7a1420, 0xe0ae45}, {0xe9e6ee, 0x7a4a22},
            {0x1d1929, 0xc468ff}, {0x20423a, 0x1fac99}, {0x8a292b, 0xe6bb58}, {0x1e7f70, 0xf1dfbd}, {0xa07124, 0x17161d}, {0xaaa2b3, 0xa855ff}, {0x5c102e, 0xfa2838}};
    private static final String[] TIERRA = {"stone_garden", "golden_forest", "mycotic_forest", "old_mycotic_forest", "pulse_forest", "brainstorm", "lakeside_desert", "wind_valley"};
    private static final String[] CIELO = {"air_ocean", "sky_colony"};

    private Mobs() {
    }

    public static void registra() {
        Registry.register(Registry.ENTITY_TYPE, JefeMod.id("web"), RED);
        Registry.register(Registry.MOB_EFFECT, JefeMod.id("tangled"), ENREDO);
        for (Especie e : Especie.values()) {
            EntityType<Criatura> t = FabricEntityTypeBuilder.<Criatura>createMob().spawnGroup(MobCategory.MONSTER).entityFactory((EntityType<Criatura> tipo, net.minecraft.world.level.Level w) -> new Criatura(tipo, w, e))
                    .dimensions(EntityDimensions.scalable(e.ancho, e.alto)).trackRangeBlocks(80).defaultAttributes(() -> Criatura.atributos(e))
                    .spawnRestriction(e.vuela() ? SpawnPlacements.Type.NO_RESTRICTIONS : SpawnPlacements.Type.ON_GROUND, Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, (tipo, w, motivo, p, r) -> cabe(e, tipo, w, motivo, p, r)).build();
            TIPOS.put(e, t);
            Registry.register(Registry.ENTITY_TYPE, JefeMod.id(e.id), t);
            int[] c = HUEVOS[e.ordinal()];
            Registry.register(Registry.ITEM, JefeMod.id(e.id + "_spawn_egg"), new SpawnEggItem(t, c[0], c[1], new Item.Properties().tab(CreativeModeTab.TAB_MISC)));
        }
        aparece(Especie.DEMONIO, 40, 1, 2, TIERRA);
        aparece(Especie.RINOCERONTE, 25, 1, 1, "golden_forest");
        aparece(Especie.ANANSI, 25, 1, 1, "mycotic_forest", "old_mycotic_forest");
        aparece(Especie.GORILA, 8, 1, 1, "brainstorm");
        aparece(Especie.PANTERA, 25, 1, 2, "pulse_forest");
        aparece(Especie.COCODRILO, 25, 1, 1, "lakeside_desert");
        aparece(Especie.LEONA, 20, 2, 2, "golden_forest");
        aparece(Especie.SIMBI, 20, 1, 1, "mycotic_forest", "old_mycotic_forest");
        aparece(Especie.ELEFANTE, 8, 1, 1, "brainstorm");
        aparece(Especie.ENJAMBRE, 12, 1, 1, Stream.concat(Stream.of(TIERRA), Stream.of(CIELO)).toArray(String[]::new));
    }

    private static void aparece(Especie e, int peso, int min, int max, String... biomas) {
        List<ResourceKey<Biome>> l = Stream.of(biomas).map(b -> ResourceKey.create(Registry.BIOME_REGISTRY, new ResourceLocation("edenring", b))).toList();
        BiomeModifications.addSpawn(BiomeSelectors.includeByKey(l), MobCategory.MONSTER, TIPOS.get(e), peso, min, max);
    }

    /** En Wakanda no hay otros monstruos: sin este límite, el juego llenaría las islas con 70. Tampoco salen junto al trono. */
    private static boolean cabe(Especie e, EntityType<Criatura> t, ServerLevelAccessor w, MobSpawnType motivo, BlockPos p, Random r) {
        if (w.getDifficulty() == Difficulty.PEACEFUL || !e.vuela() && !Mob.checkMobSpawnRules(t, w, motivo, p, r)) return false;
        if (motivo != MobSpawnType.NATURAL) return true;
        if (r.nextInt(3) != 0 || !hayHueco(e, w, p)) return false;
        // los cocodrilos, casi siempre junto al agua; el enjambre, en el aire pero cerca de una isla
        if (e == Especie.COCODRILO) return r.nextInt(5) == 0 || BlockPos.findClosestMatch(p, 9, 3, q -> w.getFluidState(q).is(FluidTags.WATER)).isPresent();
        return !e.vuela() || cercaDeIsla(w, p);
    }

    private static boolean cercaDeIsla(ServerLevelAccessor w, BlockPos p) {
        if (!w.getBlockState(p).isAir() || !w.getBlockState(p.above(2)).isAir()) return false;
        for (int i = 3; i < 40; i++) if (!w.getBlockState(p.below(i)).isAir() || !w.getBlockState(p.above(i)).isAir()) return true;
        return false;
    }

    /** Cuántos caben a 48 bloques: 5 en total y, de cada especie, 1 o 2. Los espíritus demonio salen en todas partes y no dejaban sitio a los demás. */
    private static final int JUNTOS = 5;

    /** Si cabe uno más de esa especie en p sin llenar tampoco la zona de los que ya están cerca. */
    static boolean hayHueco(Especie e, EntityGetter w, BlockPos p) {
        if (!w.getEntitiesOfClass(Trono.class, new AABB(p).inflate(140)).isEmpty()) return false;
        if (e.juntos() == 1 && !cerca(w, p, e == Especie.GORILA || e == Especie.ELEFANTE ? 96 : 40, e).isEmpty()) return false;
        return cabeUnoMas(w, p, null, JUNTOS) && (e.juntos() == 1 || cabeUnoMas(w, p, e, e.juntos()));
    }

    private static boolean cabeUnoMas(EntityGetter w, BlockPos p, Especie e, int max) {
        List<Criatura> l = cerca(w, p, 50, e);
        return l.size() < max && l.stream().allMatch(c -> cerca(w, c.blockPosition(), 50, e).size() < max);
    }

    /** Los mobs vivos a esa distancia; con e, solo los de su especie. */
    private static List<Criatura> cerca(EntityGetter w, BlockPos p, double d, Especie e) {
        return w.getEntitiesOfClass(Criatura.class, new AABB(p).inflate(d), c -> c.isAlive() && (e == null || c.especie == e));
    }
}

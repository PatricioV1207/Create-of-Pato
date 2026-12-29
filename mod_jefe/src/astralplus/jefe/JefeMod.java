package astralplus.jefe;

import astralplus.jefe.mobs.Mobs;
import com.mojang.brigadier.arguments.StringArgumentType;
import com.mojang.brigadier.context.CommandContext;
import com.mojang.brigadier.exceptions.CommandSyntaxException;
import java.util.Comparator;
import java.util.List;
import java.util.function.BiConsumer;
import net.fabricmc.api.ModInitializer;
import net.fabricmc.fabric.api.command.v1.CommandRegistrationCallback;
import net.fabricmc.fabric.api.object.builder.v1.entity.FabricDefaultAttributeRegistry;
import net.fabricmc.fabric.api.object.builder.v1.entity.FabricEntityTypeBuilder;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.commands.SharedSuggestionProvider;
import net.minecraft.core.Registry;
import net.minecraft.network.chat.TranslatableComponent;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.effect.MobEffect;
import net.minecraft.world.entity.EntityDimensions;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.Rarity;
import net.minecraft.world.item.SpawnEggItem;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.material.Material;
import net.minecraft.world.level.material.MaterialColor;

public class JefeMod implements ModInitializer {
    public static final String ID = "astralplus_jefe";
    public static final EntityType<Guardian> GUARDIAN = FabricEntityTypeBuilder.<Guardian>create(MobCategory.MONSTER, Guardian::new)
            .dimensions(EntityDimensions.fixed(1.9f, 4.4f)).fireImmune().trackRangeBlocks(96).trackedUpdateRate(1).build();
    public static final EntityType<Lanza> LANZA = FabricEntityTypeBuilder.<Lanza>create(MobCategory.MISC, Lanza::new)
            .dimensions(EntityDimensions.fixed(.6f, .6f)).fireImmune().disableSaving().disableSummon().trackRangeBlocks(96).trackedUpdateRate(1).build();
    public static final EntityType<Trono> TRONO = FabricEntityTypeBuilder.<Trono>create(MobCategory.MISC, Trono::new)
            .dimensions(EntityDimensions.fixed(.5f, .5f)).fireImmune().trackRangeBlocks(128).build();
    /** La piedra que brilla en su palacio, como las líneas del traje. */
    public static final Block LUZ = new Block(BlockBehaviour.Properties.of(Material.STONE, MaterialColor.COLOR_PURPLE).strength(1.5f, 6).sound(SoundType.AMETHYST)
            .lightLevel(e -> 14).emissiveRendering((e, w, p) -> true));
    /** El tesoro del palacio, tan duro como la roca madre: la puerta y la capa que rodea la cámara. */
    public static final Block SELLO = new Sello(BlockBehaviour.Properties.of(Material.STONE, MaterialColor.COLOR_PURPLE).strength(-1, 3600000).noDrops().sound(SoundType.AMETHYST)
            .lightLevel(e -> 10).emissiveRendering((e, w, p) -> true));
    public static final Block SELLADA = new Block(BlockBehaviour.Properties.of(Material.STONE, MaterialColor.COLOR_BLACK).strength(-1, 3600000).noDrops().sound(SoundType.STONE));
    public static final MobEffect SIN_VUELO = new SinVuelo();

    public static ResourceLocation id(String n) {
        return new ResourceLocation(ID, n);
    }

    @Override
    public void onInitialize() {
        Registry.register(Registry.ENTITY_TYPE, id("guardian"), GUARDIAN);
        Registry.register(Registry.ENTITY_TYPE, id("spear"), LANZA);
        Registry.register(Registry.ENTITY_TYPE, id("throne"), TRONO);
        FabricDefaultAttributeRegistry.register(GUARDIAN, Guardian.atributos());
        Registry.register(Registry.MOB_EFFECT, id("grounded"), SIN_VUELO);
        Registry.register(Registry.ITEM, id("golden_fang"), new Item(new Item.Properties().tab(CreativeModeTab.TAB_MISC).rarity(Rarity.EPIC).fireResistant()));
        Registry.register(Registry.ITEM, id("guardian_spawn_egg"), new SpawnEggItem(GUARDIAN, 0x1b1a24, 0x9a3dff, new Item.Properties().tab(CreativeModeTab.TAB_MISC)));
        Registry.register(Registry.BLOCK, id("throne_light"), LUZ);
        Registry.register(Registry.BLOCK, id("throne_seal"), SELLO);
        Registry.register(Registry.BLOCK, id("sealed_bricks"), SELLADA);
        Registry.register(Registry.ITEM, id("throne_light"), new BlockItem(LUZ, new Item.Properties().tab(CreativeModeTab.TAB_BUILDING_BLOCKS)));
        Mobs.registra();
        CommandRegistrationCallback.EVENT.register((d, dedicado) -> d.register(Commands.literal("guardian").requires(s -> s.hasPermission(2))
                .then(Commands.literal("ataque").then(Commands.argument("nombre", StringArgumentType.word())
                        .suggests((c, b) -> SharedSuggestionProvider.suggest(Movimientos.LISTA.stream().filter(m -> m.golpes.length > 0).map(m -> m.id), b))
                        .executes(c -> con(c, (g, p) -> {
                            if (g.sentado()) g.despierta(p);
                            g.ponObjetivo(p);
                            g.empieza(StringArgumentType.getString(c, "nombre"));
                        }))))
                .then(Commands.literal("sala").executes(c -> {
                    ServerPlayer p = c.getSource().getPlayerOrException();
                    Sala.construye(p.getLevel(), p.blockPosition().relative(p.getDirection(), 3), p.getDirection());
                    c.getSource().sendSuccess(new TranslatableComponent("commands.astralplus_jefe.palace"), true);
                    return 1;
                }))
                .then(Commands.literal("mitad").executes(c -> con(c, (g, p) -> g.alaMitad())))
                .then(Commands.literal("despierta").executes(c -> con(c, (g, p) -> g.despierta(p))))));
    }

    /** Hace algo con el guardián más cercano, para verlo ataque a ataque. */
    private static int con(CommandContext<CommandSourceStack> c, BiConsumer<Guardian, Player> f) throws CommandSyntaxException {
        Player p = c.getSource().getPlayerOrException();
        List<Guardian> g = p.level.getEntitiesOfClass(Guardian.class, p.getBoundingBox().inflate(64), Guardian::isAlive);
        if (g.isEmpty()) {
            c.getSource().sendFailure(new TranslatableComponent("commands.astralplus_jefe.none"));
            return 0;
        }
        f.accept(g.stream().min(Comparator.comparingDouble(p::distanceToSqr)).get(), p);
        return 1;
    }

    /**
     * ServerCore, que viene en el pack, congela a los monstruos a más de 32 bloques del jugador, y el salón mide 65: el guardián se
     * paraba a mitad de un ataque. Esta criatura queda activa siempre, sin cambiar la configuración del servidor.
     */
    static void siempreActivo(Entity e) {
        try {
            e.getClass().getMethod("setActivatedTick", int.class).invoke(e, Integer.MAX_VALUE);
        } catch (ReflectiveOperationException x) {
            // no está ServerCore: no hace falta
        }
    }
}

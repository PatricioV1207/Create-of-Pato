package astralplus.refineria;

import java.util.List;
import net.fabricmc.api.ModInitializer;
import net.fabricmc.fabric.api.object.builder.v1.block.entity.FabricBlockEntityTypeBuilder;
import net.fabricmc.fabric.api.screenhandler.v1.ScreenHandlerRegistry;
import net.fabricmc.fabric.api.transfer.v1.fluid.FluidStorage;
import net.minecraft.core.Registry;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.inventory.MenuType;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.Item;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.phys.AABB;
import team.reborn.energy.api.EnergyStorage;

public class RefineriaMod implements ModInitializer {
    public static final String ID = "astralplus_refineria";
    private static final double P = 1 / 16.0;
    // Las mismas medidas que tools/refineria/piezas.py, en bloques
    public static final Deposito DEPOSITO = new Deposito(formaDeposito(), Pieza.ocho(false, 1, .5, 13.17 * P, 0, 1, 1));
    public static final Pieza TRAMO = new Pieza(2, 3, 3, formaTramo(5), formaTramo(1));

    public static final Pieza CAMARA = new Camara(formaTramo(5), formaTramo(1));
    public static final Pieza TAPA = new Pieza(1, 3, 3, formaTapa(5), formaTapa(1));
    public static final Pieza SOPORTE = new Pieza(2, 1, 1, formaSoporte(5), Pieza.ocho(false, 1, .5, 12.07 * P, 0, 1, 1));
    public static final Ducto DUCTO = new Ducto();
    public static final Block PUPITRE = new Pupitre();
    public static final Block PLACA = new Block(Pieza.metal());
    /** Cuatro lingotes subatómicos. Solo sirve para fabricar las piezas. */
    public static final Block SUBATOMICO = new Block(Pieza.metal());

    public static final Item MINERAL = new Item(new Item.Properties().tab(CreativeModeTab.TAB_MISC));
    public static final Tarjeta[] TARJETAS = {new Tarjeta(1), new Tarjeta(2), new Tarjeta(3)};
    public static final Liquido.Familia SILICIO = new Liquido.Familia("molten_refined_silicon"), VIBRANIUM = new Liquido.Familia("molten_dormant_vibranium");
    public static final MenuType<PupitreMenu> MENU = ScreenHandlerRegistry.registerSimple(new ResourceLocation(ID, "refinery"), PupitreMenu::new);

    public static final BlockEntityType<PupitreEntidad> PUPITRE_ENTIDAD = FabricBlockEntityTypeBuilder.create(PupitreEntidad::new, PUPITRE).build();
    public static final BlockEntityType<DuctoEntidad> DUCTO_ENTIDAD = FabricBlockEntityTypeBuilder.create(DuctoEntidad::new, DUCTO).build();
    public static final BlockEntityType<CamaraEntidad> CAMARA_ENTIDAD = FabricBlockEntityTypeBuilder.create(CamaraEntidad::new, CAMARA).build();
    public static final BlockEntityType<DepositoEntidad> DEPOSITO_ENTIDAD = FabricBlockEntityTypeBuilder.create(DepositoEntidad::new, DEPOSITO).build();

    private static List<AABB> formaDeposito() {
        List<AABB> f = Pieza.ocho(false, 1, .5, 12.07 * P, 0, 1, 5);
        f.addAll(Pieza.ocho(false, 1, .5, 13.17 * P, 0, 3 * P, 5));
        f.addAll(Pieza.ocho(false, 1, .5, 13.17 * P, 13 * P, 1, 5));
        return f;
    }

    private static List<AABB> formaTramo(int pasos) {
        List<AABB> f = Pieza.ocho(true, 1.5, 1.5, 19.31 * P, 0, 2, pasos);
        f.addAll(Pieza.ocho(false, 1, 1.5, 12.07 * P, 0, 5 * P, pasos)); // el asiento
        return f;
    }

    private static List<AABB> formaTapa(int pasos) {
        List<AABB> f = Pieza.ocho(true, 1.5, 1.5, 19.31 * P, 0, 2.56 * P, pasos);
        f.addAll(Pieza.ocho(true, 1.5, 1.5, 15.83 * P, 2.56 * P, 5.12 * P, pasos));
        f.addAll(Pieza.ocho(true, 1.5, 1.5, 11.97 * P, 5.12 * P, 7.36 * P, pasos));
        return f;
    }

    private static List<AABB> formaSoporte(int pasos) {
        List<AABB> f = Pieza.ocho(false, 1, .5, 7.24 * P, 0, 1, pasos);
        for (double[] d : new double[][] {{0, 2.2, 12.07}, {2.2, 4.8, 9.66}, {11.2, 13.8, 9.66}, {13.8, 16, 12.07}})
            f.addAll(Pieza.ocho(false, 1, .5, d[2] * P, d[0] * P, d[1] * P, pasos));
        return f;
    }

    @Override
    public void onInitialize() {
        SOPORTE.sostiene = true;
        registra("subatomic_block", SUBATOMICO);
        registra("base_plate", PLACA);
        registra("port", DUCTO);
        registra("control_desk", PUPITRE);
        registra("support", SOPORTE);
        registra("tank", DEPOSITO);
        registra("core_chamber", CAMARA);
        registra("drum_section", TRAMO);
        registra("end_cap", TAPA);
        Registry.register(Registry.ITEM, new ResourceLocation(ID, "impure_mineral"), MINERAL);
        for (Tarjeta t : TARJETAS) Registry.register(Registry.ITEM, new ResourceLocation(ID, "upgrade_tier_" + t.nivel), t);
        Registry.register(Registry.BLOCK_ENTITY_TYPE, new ResourceLocation(ID, "control_desk"), PUPITRE_ENTIDAD);
        EnergyStorage.SIDED.registerForBlockEntity((e, lado) -> e.energia, PUPITRE_ENTIDAD); // los cables van al pupitre
        Registry.register(Registry.BLOCK_ENTITY_TYPE, new ResourceLocation(ID, "port"), DUCTO_ENTIDAD);
        Registry.register(Registry.BLOCK_ENTITY_TYPE, new ResourceLocation(ID, "core_chamber"), CAMARA_ENTIDAD);
        Registry.register(Registry.BLOCK_ENTITY_TYPE, new ResourceLocation(ID, "tank"), DEPOSITO_ENTIDAD);
        // Las tuberías pueden conectarse a cualquiera de sus dos celdas
        FluidStorage.SIDED.registerForBlocks((m, p, s, e, lado) -> {
            DepositoEntidad d = DEPOSITO.entidad(m, p, s);
            return d == null ? null : d.tanque;
        }, DEPOSITO);
        // Por el ducto se llega al depósito que tiene detrás y encima
        FluidStorage.SIDED.registerForBlocks((m, p, s, e, lado) -> {
            DepositoEntidad d = DUCTO.deposito(m, p, s);
            return d == null ? null : d.tanque;
        }, DUCTO);
    }

    private static void registra(String n, Block p) {
        ResourceLocation id = new ResourceLocation(ID, n);
        Registry.register(Registry.BLOCK, id, p);
        Registry.register(Registry.ITEM, id, new BlockItem(p, new Item.Properties().tab(CreativeModeTab.TAB_MISC)));
    }
}

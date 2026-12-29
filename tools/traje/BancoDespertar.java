package astralplus.traje;

import static astralplus.traje.BancoPoderes.mira;

import com.simibubi.create.AllBlockEntityTypes;
import com.simibubi.create.AllBlocks;
import com.simibubi.create.AllRecipeTypes;
import com.simibubi.create.content.fluids.spout.FillingBySpout;
import com.simibubi.create.content.fluids.transfer.FillingRecipe;
import com.simibubi.create.content.kinetics.belt.BeltBlockEntity;
import com.simibubi.create.content.kinetics.belt.behaviour.TransportedItemStackHandlerBehaviour;
import com.simibubi.create.content.kinetics.belt.behaviour.TransportedItemStackHandlerBehaviour.TransportedResult;
import com.simibubi.create.content.kinetics.belt.transport.BeltInventory;
import com.simibubi.create.content.kinetics.belt.transport.TransportedItemStack;
import com.simibubi.create.content.kinetics.deployer.DeployerApplicationRecipe;
import com.simibubi.create.content.kinetics.press.PressingRecipe;
import com.simibubi.create.content.logistics.depot.DepotBehaviour;
import com.simibubi.create.content.logistics.depot.DepotBlockEntity;
import com.simibubi.create.content.processing.recipe.ProcessingRecipe;
import com.simibubi.create.content.processing.sequenced.SequencedAssemblyRecipe;
import io.github.fabricators_of_create.porting_lib.util.FluidStack;
import java.util.ArrayList;
import java.util.List;
import net.fabricmc.fabric.api.transfer.v1.transaction.Transaction;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.monster.Zombie;
import net.minecraft.world.entity.projectile.FireworkRocketEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.crafting.Recipe;
import net.minecraft.world.item.crafting.RecipeType;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.material.Fluids;

/** Despertar el Vibranium con las recetas, el depósito y la cinta de Create de verdad (tools/traje/banco.py --recetas). */
final class BancoDespertar {
    static BancoPoderes.Mundo w;

    static ItemStack pila(String n) { return new ItemStack(TrajeMod.MATERIALES.get(n)); }
    static boolean es(ItemStack s, String n) { return s.is(TrajeMod.MATERIALES.get(n)); }
    static long limite(ItemStack s) { return s.hasTag() ? s.getTag().getLong(Despertar.EXPLOTA) : 0; }

    @SuppressWarnings({"unchecked", "rawtypes"})
    static ItemStack trabaja(ItemStack s, AllRecipeTypes t, Class c) {
        var r = SequencedAssemblyRecipe.getRecipe(w, s, (RecipeType) t.getType(), c);
        return r.isEmpty() ? ItemStack.EMPTY : (ItemStack) ((ProcessingRecipe) r.get()).rollResults().get(0);
    }
    static ItemStack amatista(ItemStack s) { return trabaja(s, AllRecipeTypes.DEPLOYING, DeployerApplicationRecipe.class); }
    static ItemStack golpe(ItemStack s) { return trabaja(s, AllRecipeTypes.PRESSING, PressingRecipe.class); }
    static ItemStack cubo(ItemStack s) { return FillingBySpout.fillItem(w, 81000, s, new FluidStack(Fluids.WATER, 81000)); }

    static DepotBlockEntity deposito(BlockPos p) {
        DepotBlockEntity d = new DepotBlockEntity(AllBlockEntityTypes.DEPOT.get(), p, AllBlocks.DEPOT.getDefaultState());
        ((BlockEntity) d).setLevel(w); // por la clase de Minecraft: el traductor de nombres no conoce las de Create
        w.cambiados.put(p, AllBlocks.DEPOT.getDefaultState());
        return d;
    }
    static Zombie zombi(double x, double y, double z) { return w.pon(new Zombie(EntityType.ZOMBIE, w), x, y, z); }

    static void prueba(List<Recipe<?>> todas) {
        w = new BancoPoderes.Mundo();
        w.libro.replaceRecipes(todas);
        w.hora(1000);
        w.getGameRules().getRule(net.minecraft.world.level.GameRules.RULE_DOMOBLOOT).set(false, null); // no hay tablas de botín

        // ---------- La receta: amatista, golpe y cubo, 100 veces ----------
        ItemStack s = pila("dormant_vibranium_ingot");
        mira("despertar.empieza_con_la_amatista", golpe(s).isEmpty() && !FillingBySpout.canItemBeFilled(w, s), "");
        s = amatista(s);
        ItemStack inestable = s.copy();
        mira("despertar.con_la_primera_queda_inestable", es(s, Despertar.INESTABLE) && s.getTag().contains(Despertar.NUEVO), s + " " + s.getTag());
        mira("despertar.despues_solo_vale_la_prensa", amatista(s).isEmpty() && !FillingBySpout.canItemBeFilled(w, s), "");
        s = golpe(s);
        mira("despertar.despues_solo_vale_el_agua", amatista(s).isEmpty() && golpe(s).isEmpty() && FillingBySpout.getRequiredAmountForItem(w, s, new FluidStack(Fluids.WATER, 81000)) == 81000
                && FillingBySpout.getRequiredAmountForItem(w, s, new FluidStack(Fluids.LAVA, 81000)) == -1, "");
        s = cubo(s);
        mira("despertar.y_vuelta_a_empezar", golpe(s).isEmpty() && es(amatista(s), Despertar.INESTABLE), s.getTag());

        // ---------- El depósito ----------
        BlockPos p = new BlockPos(0, 64, 0);
        DepotBlockEntity d = deposito(p);
        DepotBehaviour b = d.getBehaviour(DepotBehaviour.TYPE);
        TransportedItemStackHandlerBehaviour manos = d.getBehaviour(TransportedItemStackHandlerBehaviour.TYPE);
        b.setHeldItem(new TransportedItemStack(dormido()));
        { TransportedResult sale = TransportedResult.convertTo(new TransportedItemStack(inestable.copy())); manos.handleCenteredProcessingOnAllItems(.51f, t -> sale); }
        mira("despertar.en_el_deposito_empieza_la_cuenta", limite(d.getHeldItem()) == 13000 && !d.getHeldItem().getTag().contains(Despertar.NUEVO), d.getHeldItem().getTag());
        w.hora(3000);
        b.tick();
        mira("despertar.la_cuenta_no_se_mueve", limite(d.getHeldItem()) == 13000, "");
        List<Component> texto = new ArrayList<>();
        d.getHeldItem().getItem().appendHoverText(d.getHeldItem(), w, texto, TooltipFlag.Default.NORMAL);
        mira("despertar.se_ve_el_tiempo", texto.size() == 2 && ((net.minecraft.network.chat.TranslatableComponent) texto.get(1)).getArgs()[0].equals("8:20"), texto);
        s = d.getHeldItem().copy();
        s = cubo(golpe(s));
        for (int i = 1; i < 99; i++) s = cubo(golpe(amatista(s)));
        mira("despertar.con_99_vueltas_aun_no", es(s, Despertar.INESTABLE) && limite(s) == 13000, s + " " + s.getTag());
        s = golpe(amatista(s));
        mira("despertar.sin_el_ultimo_cubo_aun_no", es(s, Despertar.INESTABLE) && limite(s) == 13000, s + " " + s.getTag());
        w.sonidos.clear();
        s = cubo(s);
        { TransportedResult sale = TransportedResult.convertTo(new TransportedItemStack(s)); manos.handleCenteredProcessingOnAllItems(.51f, t -> sale); }
        s = d.getHeldItem();
        mira("despertar.con_100_vueltas_despierta", es(s, Despertar.LINGOTE) && !s.hasTag(), s + " " + s.getTag());
        mira("despertar.suena_a_forja_encantada", w.sonidos.contains("block.anvil.use") && w.sonidos.contains("block.enchantment_table.use"), w.sonidos);
        w.hora(20000);
        b.tick();
        Despertar.tick(w);
        mira("despertar.frio_ya_no_explota", es(d.getHeldItem(), Despertar.LINGOTE) && w.getBlockState(p.below()).is(Blocks.STONE), "");

        // ---------- La explosión ----------
        w.hora(1000);
        b.setHeldItem(new TransportedItemStack(inestable.copy()));
        b.tick();
        w.cambiados.put(new BlockPos(2, 63, 0), Blocks.OBSIDIAN.defaultBlockState());
        w.cambiados.put(new BlockPos(3, 63, 0), Blocks.CHEST.defaultBlockState());
        Zombie cerca = zombi(9, 64, 0), lejos = zombi(13, 64, 0);
        var armado = new BancoPoderes.Jugador(w, 0, 6).entero();
        var creativo = new BancoPoderes.Jugador(w, 0, 5);
        creativo.creativo = true;
        creativo.getAbilities().invulnerable = true;
        w.hora(12999);
        b.tick();
        Despertar.tick(w);
        mira("despertar.un_tick_antes_no_explota", es(d.getHeldItem(), Despertar.INESTABLE) && cerca.isAlive(), "");
        w.hora(13000);
        b.tick();
        mira("despertar.a_los_10_minutos_desaparece", d.getHeldItem().isEmpty(), d.getHeldItem());
        Despertar.tick(w);
        mira("despertar.rompe_10_bloques", w.getBlockState(p).isAir() && w.getBlockState(new BlockPos(0, 56, 0)).isAir() && w.getBlockState(new BlockPos(9, 63, 0)).isAir() && w.getBlockState(new BlockPos(3, 63, 0)).isAir(), "");
        mira("despertar.mas_alla_no", w.getBlockState(new BlockPos(12, 63, 0)).is(Blocks.STONE) && w.getBlockState(new BlockPos(0, 53, 0)).is(Blocks.STONE), "");
        mira("despertar.la_obsidiana_aguanta", w.getBlockState(new BlockPos(2, 63, 0)).is(Blocks.OBSIDIAN), "");
        mira("despertar.mata_a_10_bloques", !cerca.isAlive() && !armado.isAlive(), cerca.getHealth() + " " + armado.getHealth());
        mira("despertar.lejos_y_en_creativo_no", lejos.isAlive() && creativo.isAlive(), "");

        // ---------- Un montón de lingotes: Create aparta el que ha trabajado ----------
        w.todos.clear();
        w.cambiados.clear();
        w.hora(1000);
        d = deposito(p);
        b = d.getBehaviour(DepotBehaviour.TYPE);
        ItemStack monton = dormido();
        monton.setCount(2);
        b.setHeldItem(new TransportedItemStack(monton.copy()));
        { TransportedResult sale = TransportedResult.convertToAndLeaveHeld(List.of(new TransportedItemStack(inestable.copy())), new TransportedItemStack(monton)); d.getBehaviour(TransportedItemStackHandlerBehaviour.TYPE).handleCenteredProcessingOnAllItems(.51f, t -> sale); }
        b.tick();
        mira("despertar.apartado_tambien_cuenta", limite(apartado(d)) == 13000, apartado(d) + " " + apartado(d).getTag());
        w.hora(13000);
        b.tick();
        Despertar.tick(w);
        mira("despertar.apartado_tambien_explota", apartado(d).isEmpty() && w.getBlockState(p.below()).isAir(), "");

        // ---------- En la cinta, en el suelo y en la mochila ----------
        w.todos.clear();
        w.cambiados.clear();
        w.hora(1000);
        BlockPos q = new BlockPos(100, 64, 0);
        BeltBlockEntity cinta = new BeltBlockEntity(AllBlockEntityTypes.BELT.get(), q, AllBlocks.BELT.getDefaultState());
        ((BlockEntity) cinta).setLevel(w);
        cinta.beltLength = 3;
        BeltInventory va = new BeltInventory(cinta);
        va.addItem(new TransportedItemStack(dormido()));
        va.tick();
        va.getTransportedItems().get(0).beltPosition = .5f;
        va.applyToEachWithin(.5f, .4f, t -> TransportedResult.convertTo(new TransportedItemStack(inestable.copy())));
        va.tick();
        mira("despertar.cinta_empieza_la_cuenta", va.getTransportedItems().size() == 1 && limite(va.getTransportedItems().get(0).stack) == 13000, va.getTransportedItems().size());
        Zombie junto = zombi(101, 64, 3);
        w.hora(13000);
        va.tick();
        Despertar.tick(w);
        mira("despertar.cinta_explota", va.getTransportedItems().isEmpty() && !junto.isAlive() && w.getBlockState(q.below()).isAir(), "");

        w.hora(1000);
        ItemEntity suelto = w.pon(new ItemEntity(w, 200, 64, 0, inestable.copy()), 200, 64, 0);
        for (int i = 0; i < 6100; i++) suelto.tick();
        mira("despertar.en_el_suelo_no_desaparece", suelto.isAlive() && limite(suelto.getItem()) == 13000, "");
        w.hora(13000);
        suelto.tick();
        Despertar.tick(w);
        mira("despertar.en_el_suelo_explota", !suelto.isAlive() && w.getBlockState(new BlockPos(200, 63, 0)).isAir(), "");

        w.hora(1000);
        var j = new BancoPoderes.Jugador(w, 300, 0);
        j.getInventory().setItem(3, inestable.copy());
        j.getInventory().tick();
        w.hora(13000);
        j.getInventory().tick();
        Despertar.tick(w);
        mira("despertar.en_la_mochila_explota", j.getInventory().getItem(3).isEmpty() && !j.isAlive(), "");
        ItemStack deCreativo = pila(Despertar.INESTABLE);
        mira("despertar.sacado_del_creativo_no", !Despertar.revisa(w, j.position(), deCreativo) && !deCreativo.hasTag(), "");

        // ---------- La placa ----------
        w.todos.clear();
        w.cambiados.clear();
        s = pila(Despertar.LINGOTE);
        for (int i = 0; i < 50; i++) s = golpe(s);
        mira("despertar.placa_con_50_golpes", es(s, Despertar.PLACA) && s.getTag().contains(Despertar.NUEVO), s);
        Zombie a5 = zombi(4.8, 65, 0), a7 = zombi(8, 65, 0);
        d = deposito(p);
        b = d.getBehaviour(DepotBehaviour.TYPE);
        b.setHeldItem(new TransportedItemStack(s));
        b.tick();
        Despertar.tick(w);
        mira("despertar.placa_mata_a_5_bloques", !a5.isAlive() && a7.isAlive(), a5.getHealth() + " " + a7.getHealth());
        mira("despertar.placa_estalla_en_azul", w.todos.stream().filter(e -> e instanceof FireworkRocketEntity).count() == 1, "");
        mira("despertar.placa_no_rompe_nada_y_queda_limpia", w.cambiados.size() == 1 && es(d.getHeldItem(), Despertar.PLACA) && !d.getHeldItem().hasTag(), w.cambiados.size());
        b.tick();
        Despertar.tick(w);
        mira("despertar.placa_solo_una_vez", w.todos.stream().filter(e -> e instanceof FireworkRocketEntity).count() == 1, "");
    }

    /** El inestable que hay en el depósito fuera de su sitio de trabajo. */
    static ItemStack apartado(DepotBlockEntity d) {
        try (Transaction q = Transaction.openOuter()) {
            for (var v : d.getItemStorage(null).iterable(q)) if (!v.isResourceBlank() && v.getResource().getItem() == TrajeMod.MATERIALES.get(Despertar.INESTABLE)) return v.getResource().toStack(1);
        }
        return ItemStack.EMPTY;
    }

    static ItemStack dormido() { return pila("dormant_vibranium_ingot"); }

    private BancoDespertar() { }
}

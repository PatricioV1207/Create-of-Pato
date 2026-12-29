package astralplus.refineria;

import java.util.List;
import net.fabricmc.fabric.api.transfer.v1.fluid.FluidVariant;
import net.fabricmc.fabric.api.transfer.v1.transaction.Transaction;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.NonNullList;
import net.minecraft.core.Registry;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.TranslatableComponent;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.ContainerHelper;
import net.minecraft.world.MenuProvider;
import net.minecraft.world.WorldlyContainer;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.AbstractContainerMenu;
import net.minecraft.world.inventory.ContainerData;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.material.Fluid;
import net.minecraft.world.level.material.Fluids;
import team.reborn.energy.api.base.SimpleEnergyStorage;

/** El cerebro de la refinería: comprueba que la máquina está completa, gasta mineral y energía y llena los depósitos. */
public class PupitreEntidad extends BlockEntity implements WorldlyContainer, MenuProvider {
    static final int MINERAL = 0, TARJETA = 1;
    static final int INCOMPLETA = 0, SIN_MINERAL = 1, SIN_ENERGIA = 2, SIN_SITIO = 3, TRABAJA = 4;
    static final long CAPACIDAD = 1_000_000, ENTRADA = 50_000; // como la refinería de Shimmer

    final NonNullList<ItemStack> objetos = NonNullList.withSize(2, ItemStack.EMPTY);
    public final SimpleEnergyStorage energia = new SimpleEnergyStorage(CAPACIDAD, ENTRADA, 0) {
        @Override
        protected void onFinalCommit() {
            setChanged();
        }
    };
    int avance, estado, revisa, guia;
    List<Estructura.Sitio> faltan = Estructura.SITIOS;

    public PupitreEntidad(BlockPos p, BlockState s) {
        super(RefineriaMod.PUPITRE_ENTIDAD, p, s);
    }

    /** El líquido que va en cada depósito. El itrio es el que ya tiene el pack. */
    static Fluid liquido(int i) {
        return i == 0 ? RefineriaMod.SILICIO.quieto : i == 2 ? RefineriaMod.VIBRANIUM.quieto : Registry.FLUID.get(new ResourceLocation("kubejs", "molten_yttrium"));
    }

    // ---------- Trabajo, 20 veces por segundo ----------

    static void tick(Level m, BlockPos p, BlockState s, PupitreEntidad e) {
        Direction frente = s.getValue(Pupitre.FACING);
        int nivel = Tarjeta.nivel(e.objetos.get(TARJETA));
        if (s.getValue(Pupitre.TARJETA) != nivel) m.setBlock(p, s.setValue(Pupitre.TARJETA, nivel), 3);
        if (--e.revisa <= 0) {
            e.revisa = 20;
            e.faltan = Estructura.faltan(m, p, frente);
            if (e.guia > 0) {
                e.guia -= 20;
                if (!e.faltan.isEmpty()) for (BlockPos q : Estructura.celdas(e.faltan.get(0), p, frente)) // chispas donde va la siguiente pieza
                    ((ServerLevel) m).sendParticles(ParticleTypes.END_ROD, q.getX() + .5, q.getY() + .5, q.getZ() + .5, 2, .25, .25, .25, 0);
            }
        }
        if (e.objetos.get(MINERAL).isEmpty()) e.avance = 0;
        e.estado = e.trabaja(m, p, frente, nivel);
        CamaraEntidad c = Estructura.camara(m, p, frente);
        if (c != null) c.pon(e.estado == INCOMPLETA ? 0 : nivel, e.estado == TRABAJA);
    }

    private int trabaja(Level m, BlockPos p, Direction frente, int nivel) {
        if (!faltan.isEmpty()) return INCOMPLETA;
        DepositoEntidad[] d = new DepositoEntidad[3];
        for (int i = 0; i < 3; i++) if ((d[i] = Estructura.deposito(m, p, frente, i)) == null) return INCOMPLETA;
        if (objetos.get(MINERAL).isEmpty()) return SIN_MINERAL;
        for (int i = 0; i < 3; i++) {
            Fluid f = liquido(i);
            boolean suyo = d[i].tanque.variant.isBlank() || d[i].tanque.variant.equals(FluidVariant.of(f));
            if (f == Fluids.EMPTY || !suyo || DepositoEntidad.CAPACIDAD - d[i].tanque.amount < Reparto.MAXIMO[nivel][i] * Reparto.RACION) return SIN_SITIO;
        }
        if (energia.amount < Reparto.ENERGIA[nivel]) return SIN_ENERGIA;
        energia.amount -= Reparto.ENERGIA[nivel];
        avance += Reparto.PASO[nivel];
        if (avance >= Reparto.TOTAL) {
            avance = 0;
            objetos.get(MINERAL).shrink(1);
            int[] sale = Reparto.tira(nivel, m.random);
            try (Transaction t = Transaction.openOuter()) {
                for (int i = 0; i < 3; i++) d[i].tanque.insert(FluidVariant.of(liquido(i)), sale[i] * Reparto.RACION, t);
                t.commit();
            }
        }
        setChanged();
        return TRABAJA;
    }

    /** Lo que ve el menú. Minecraft lo manda en números de 16 bits, así que la energía va en dos trozos. */
    final ContainerData datos = new ContainerData() {
        @Override
        public int get(int i) {
            return switch (i) {
                case 0 -> estado;
                case 1 -> avance;
                case 2 -> (int) energia.amount & 0xFFFF;
                case 3 -> (int) energia.amount >>> 16;
                case 4 -> faltan.size();
                case 5 -> faltan.isEmpty() ? -1 : Estructura.SITIOS.indexOf(faltan.get(0));
                default -> {
                    DepositoEntidad d = level == null ? null : Estructura.deposito(level, worldPosition, getBlockState().getValue(Pupitre.FACING), (i - 6) % 3);
                    if (d == null) yield i < 9 ? 0 : -1;
                    yield i < 9 ? (int) (d.tanque.amount / 81) : d.tanque.variant.isBlank() ? -1 : Registry.FLUID.getId(d.tanque.variant.getFluid());
                }
            };
        }

        @Override
        public void set(int i, int v) {
        }

        @Override
        public int getCount() {
            return PupitreMenu.DATOS;
        }
    };

    // ---------- Guardar ----------

    @Override
    protected void saveAdditional(CompoundTag n) {
        super.saveAdditional(n);
        ContainerHelper.saveAllItems(n, objetos);
        n.putLong("energy", energia.amount);
        n.putInt("progress", avance);
    }

    @Override
    public void load(CompoundTag n) {
        super.load(n);
        objetos.clear();
        ContainerHelper.loadAllItems(n, objetos);
        energia.amount = Math.max(0, Math.min(CAPACIDAD, n.getLong("energy")));
        avance = Math.max(0, Math.min(Reparto.TOTAL, n.getInt("progress")));
    }

    // ---------- Menú ----------

    @Override
    public Component getDisplayName() {
        return new TranslatableComponent("gui.astralplus_refineria.title");
    }

    @Override
    public AbstractContainerMenu createMenu(int id, Inventory i, Player j) {
        revisa = 0;
        guia = 600; // medio minuto de chispas, si falta algo
        return new PupitreMenu(id, i, this, datos);
    }

    // ---------- Ranuras: por los tubos solo entra mineral, y nada sale ----------

    @Override
    public int[] getSlotsForFace(Direction d) {
        return new int[] {MINERAL};
    }

    @Override
    public boolean canPlaceItemThroughFace(int i, ItemStack o, Direction d) {
        return canPlaceItem(i, o);
    }

    @Override
    public boolean canTakeItemThroughFace(int i, ItemStack o, Direction d) {
        return false;
    }

    @Override
    public boolean canPlaceItem(int i, ItemStack o) {
        return i == MINERAL ? o.is(RefineriaMod.MINERAL) : o.getItem() instanceof Tarjeta;
    }

    @Override
    public int getContainerSize() {
        return 2;
    }

    @Override
    public boolean isEmpty() {
        return objetos.stream().allMatch(ItemStack::isEmpty);
    }

    @Override
    public ItemStack getItem(int i) {
        return objetos.get(i);
    }

    @Override
    public ItemStack removeItem(int i, int n) {
        ItemStack o = ContainerHelper.removeItem(objetos, i, n);
        if (!o.isEmpty()) setChanged();
        return o;
    }

    @Override
    public ItemStack removeItemNoUpdate(int i) {
        return ContainerHelper.takeItem(objetos, i);
    }

    @Override
    public void setItem(int i, ItemStack o) {
        objetos.set(i, o);
        if (o.getCount() > getMaxStackSize()) o.setCount(getMaxStackSize());
        setChanged();
    }

    @Override
    public boolean stillValid(Player j) {
        return level.getBlockEntity(worldPosition) == this && j.distanceToSqr(worldPosition.getX() + .5, worldPosition.getY() + .5, worldPosition.getZ() + .5) <= 64;
    }

    @Override
    public void clearContent() {
        objetos.clear();
    }
}

package astralplus.refineria;

import net.minecraft.world.Container;
import net.minecraft.world.SimpleContainer;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.AbstractContainerMenu;
import net.minecraft.world.inventory.ContainerData;
import net.minecraft.world.inventory.SimpleContainerData;
import net.minecraft.world.inventory.Slot;
import net.minecraft.world.item.ItemStack;

/** El menú del pupitre: dos ranuras y lo que enseña la pantalla. */
public class PupitreMenu extends AbstractContainerMenu {
    /** Estado, avance, energía (2), piezas que faltan, cuál es la primera, mB de cada depósito (3) y su líquido (3). */
    static final int DATOS = 12;
    final Container caja;
    final ContainerData datos;

    public PupitreMenu(int id, Inventory i) {
        this(id, i, new SimpleContainer(2), new SimpleContainerData(DATOS));
    }

    PupitreMenu(int id, Inventory i, Container caja, ContainerData datos) {
        super(RefineriaMod.MENU, id);
        this.caja = caja;
        this.datos = datos;
        addSlot(new Ranura(caja, PupitreEntidad.MINERAL, 34, 24));
        addSlot(new Ranura(caja, PupitreEntidad.TARJETA, 34, 54));
        for (int y = 0; y < 3; y++) for (int x = 0; x < 9; x++) addSlot(new Slot(i, x + y * 9 + 9, 8 + x * 18, 106 + y * 18));
        for (int x = 0; x < 9; x++) addSlot(new Slot(i, x, 8 + x * 18, 164));
        addDataSlots(datos);
    }

    int energia() {
        return datos.get(2) & 0xFFFF | datos.get(3) << 16;
    }

    int nivel() {
        return Tarjeta.nivel(caja.getItem(PupitreEntidad.TARJETA));
    }

    @Override
    public ItemStack quickMoveStack(Player j, int n) {
        Slot r = slots.get(n);
        if (!r.hasItem()) return ItemStack.EMPTY;
        ItemStack o = r.getItem(), antes = o.copy();
        if (n < 2 ? !moveItemStackTo(o, 2, slots.size(), true) : !moveItemStackTo(o, 0, 2, false)) return ItemStack.EMPTY;
        if (o.isEmpty()) r.set(ItemStack.EMPTY);
        else r.setChanged();
        if (o.getCount() == antes.getCount()) return ItemStack.EMPTY;
        r.onTake(j, o);
        return antes;
    }

    @Override
    public boolean stillValid(Player j) {
        return caja.stillValid(j);
    }

    private static final class Ranura extends Slot {
        private final int cual;

        Ranura(Container c, int i, int x, int y) {
            super(c, i, x, y);
            cual = i;
        }

        @Override
        public boolean mayPlace(ItemStack o) {
            return cual == PupitreEntidad.MINERAL ? o.is(RefineriaMod.MINERAL) : o.getItem() instanceof Tarjeta;
        }
    }
}

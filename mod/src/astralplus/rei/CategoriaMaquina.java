package astralplus.rei;

import dev.architectury.fluid.FluidStack;
import fr.frinn.custommachinery.common.init.CustomMachineItem;
import java.util.ArrayList;
import java.util.List;
import me.shedaniel.math.Point;
import me.shedaniel.math.Rectangle;
import me.shedaniel.rei.api.client.gui.Renderer;
import me.shedaniel.rei.api.client.gui.widgets.Slot;
import me.shedaniel.rei.api.client.gui.widgets.Tooltip;
import me.shedaniel.rei.api.client.gui.widgets.Widget;
import me.shedaniel.rei.api.client.gui.widgets.Widgets;
import me.shedaniel.rei.api.client.registry.display.DisplayCategory;
import me.shedaniel.rei.api.common.category.CategoryIdentifier;
import me.shedaniel.rei.api.common.entry.EntryIngredient;
import me.shedaniel.rei.api.common.entry.EntryStack;
import me.shedaniel.rei.api.common.util.EntryStacks;
import net.minecraft.class_124; // ChatFormatting
import net.minecraft.class_1799; // ItemStack
import net.minecraft.class_2561; // Component
import net.minecraft.class_2585; // TextComponent
import net.minecraft.class_2960; // ResourceLocation
import net.minecraft.class_310; // Minecraft
import net.minecraft.class_327; // Font
import techreborn.compat.rei.ReiPlugin;

/**
 * Una pestaña de REI por máquina. Dibuja cada receta como las máquinas de TechReborn y las del pack:
 * barra de energía, tanques de líquido, casillas de objetos, la flecha y, debajo, el texto con el tiempo,
 * la energía y las condiciones (dimensión, cielo, estructura, eje).
 */
final class CategoriaMaquina implements DisplayCategory<PantallaMaquina> {
    private static final int MARGEN = 6;
    private static final int ALTO = 50; // tanques y barras de energía, como en TechReborn
    private static final int LINEA = 10;
    private static final long ANIMACION_MS = 5000;

    private final CategoryIdentifier<PantallaMaquina> id;
    private final class_1799 maquina;
    private final int lineas;

    CategoriaMaquina(class_2960 maquina, List<PantallaMaquina> pantallas) {
        this.id = idDe(maquina);
        this.maquina = CustomMachineItem.makeMachineItem(maquina);
        int maximo = 0;
        for (PantallaMaquina p : pantallas) {
            maximo = Math.max(maximo, p.numeroDeLineas());
        }
        this.lineas = maximo;
    }

    static CategoryIdentifier<PantallaMaquina> idDe(class_2960 maquina) {
        return CategoryIdentifier.of("astralplus_rei", maquina.method_12836() + "/" + maquina.method_12832());
    }

    /** El objeto de la máquina: icono de la pestaña y «estación de trabajo» (U sobre él enseña sus recetas). */
    class_1799 objetoMaquina() {
        return maquina;
    }

    @Override
    public CategoryIdentifier<? extends PantallaMaquina> getCategoryIdentifier() {
        return id;
    }

    @Override
    public class_2561 getTitle() {
        return maquina.method_7964();
    }

    @Override
    public Renderer getIcon() {
        return EntryStacks.of(maquina);
    }

    @Override
    public int getDisplayHeight() {
        return Math.max(66, MARGEN + ALTO + 4 + lineas * LINEA + MARGEN);
    }

    @Override
    public int getDisplayWidth(PantallaMaquina p) {
        int ancho = fila(p, 0, 0, null) + 2 * MARGEN;
        class_327 letra = class_310.method_1551().field_1772;
        for (class_2561 linea : p.lineas()) {
            ancho = Math.max(ancho, letra.method_27525(linea) + 2 * MARGEN);
        }
        return ancho;
    }

    @Override
    public List<Widget> setupDisplay(PantallaMaquina p, Rectangle b) {
        List<Widget> w = new ArrayList<>();
        w.add(Widgets.createRecipeBase(b));
        int ancho = fila(p, 0, 0, null);
        fila(p, b.x + (b.width - ancho) / 2, b.y + MARGEN, w);
        int y = b.y + MARGEN + ALTO + 4;
        for (class_2561 linea : p.lineas()) {
            w.add(Widgets.createLabel(new Point(b.getCenterX(), y), linea).centered().noShadow()
                    .color(0xFF404040, 0xFFBBBBBB));
            y += LINEA;
        }
        return w;
    }

    /**
     * Coloca la fila de la máquina a partir de (x, y): energía que gasta, líquidos y objetos que entran, flecha,
     * objetos y líquidos que salen, energía que produce. Si w es null solo mide. Devuelve el ancho de la fila.
     */
    private static int fila(PantallaMaquina p, int x0, int y, List<Widget> w) {
        Receta r = p.receta;
        int x = x0;
        if (r.feEntra + r.feTickEntra > 0) {
            if (w != null) {
                w.add(energia(new Rectangle(x, y, 14, ALTO), Math.max(r.feEntra, r.feTickEntra), true, p.energiaEntra()));
            }
            x += 18;
        }
        for (EntryIngredient f : r.fluidosEntran) {
            if (w != null) {
                w.add(tanque(new Rectangle(x, y, 16, ALTO), f, true));
            }
            x += 20;
        }
        x = casillas(r.objetosEntran, x, y, true, w);
        if (w != null) {
            w.add(Widgets.createArrow(new Point(x, y + 17)).animationDurationTicks(Math.max(1, r.ticks())));
        }
        x += 28;
        x = casillas(r.objetosSalen, x, y, false, w);
        for (EntryIngredient f : r.fluidosSalen) {
            if (w != null) {
                w.add(tanque(new Rectangle(x, y, 16, ALTO), f, false));
            }
            x += 20;
        }
        if (r.feSale + r.feTickSale > 0) {
            if (w != null) {
                w.add(energia(new Rectangle(x, y, 14, ALTO), Math.max(r.feSale, r.feTickSale), false, p.energiaSale()));
            }
            x += 18;
        }
        return x - x0 - 4;
    }

    /** Objetos en columnas de dos, centrados en la altura de los tanques. */
    private static int casillas(List<EntryIngredient> objetos, int x, int y, boolean entran, List<Widget> w) {
        int n = objetos.size();
        if (n == 0) {
            return x;
        }
        for (int i = 0; i < n; i++) {
            int columna = n == 1 ? 0 : i / 2;
            int filaY = n == 1 ? y + 16 : y + 7 + (i % 2) * 18;
            if (w != null) {
                Slot casilla = Widgets.createSlot(new Point(x + columna * 18, filaY)).entries(objetos.get(i));
                w.add(entran ? casilla.markInput() : casilla.markOutput());
            }
        }
        return x + ((n + 1) / 2) * 18 + 4;
    }

    /**
     * El tanque de TechReborn y, encima, su texto (nombre y mB). El tanque de TechReborn 5.2.1 ya no da texto
     * con el REI del pack (pide el texto a REI de una forma que esta versión ya no usa), así que se pone aparte.
     */
    private static Widget tanque(Rectangle r, EntryIngredient fluido, boolean entra) {
        EntryStack<FluidStack> pila = fluido.get(0).cast();
        Widget dibujo = ReiPlugin.createFluidDisplay(r, pila, entra
                ? ReiPlugin.EntryAnimation.downwards(ANIMACION_MS)
                : ReiPlugin.EntryAnimation.upwards(ANIMACION_MS));
        FluidStack liquido = pila.getValue();
        class_2561 cantidad = new class_2585(Textos.numero(Textos.milicubos(liquido.getAmount())) + " mB")
                .method_27692(class_124.field_1080);
        return Widgets.concat(dibujo, Widgets.createTooltip(r, liquido.getName(), cantidad));
    }

    private static Widget energia(Rectangle r, long fe, boolean entra, List<class_2561> texto) {
        return ReiPlugin.createEnergyDisplay(r, fe, entra
                ? ReiPlugin.EntryAnimation.downwards(ANIMACION_MS)
                : ReiPlugin.EntryAnimation.upwards(ANIMACION_MS), punto -> Tooltip.create(punto, texto));
    }
}

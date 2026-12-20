package astralplus.rei;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import me.shedaniel.rei.api.common.category.CategoryIdentifier;
import me.shedaniel.rei.api.common.display.basic.BasicDisplay;
import me.shedaniel.rei.api.common.entry.EntryIngredient;
import net.minecraft.class_1074; // I18n
import net.minecraft.class_2561; // Component
import net.minecraft.class_2588; // TranslatableComponent
import net.minecraft.class_2960; // ResourceLocation

/** Una receta (o un grupo de recetas que solo cambian en la velocidad del eje) tal como la enseña REI. */
final class PantallaMaquina extends BasicDisplay {
    final Receta receta;
    private final CategoryIdentifier<PantallaMaquina> categoria;

    PantallaMaquina(Receta receta) {
        super(juntar(receta.objetosEntran, receta.fluidosEntran), juntar(receta.objetosSalen, receta.fluidosSalen),
                Optional.of(receta.id));
        this.receta = receta;
        this.categoria = CategoriaMaquina.idDe(receta.maquina);
    }

    private static List<EntryIngredient> juntar(List<EntryIngredient> objetos, List<EntryIngredient> fluidos) {
        List<EntryIngredient> todo = new ArrayList<>(objetos);
        todo.addAll(fluidos);
        return todo;
    }

    @Override
    public CategoryIdentifier<?> getCategoryIdentifier() {
        return categoria;
    }

    /** Cuántas líneas de texto lleva debajo (no depende del idioma). */
    int numeroDeLineas() {
        return lineas().size();
    }

    /** La energía que gasta, para la barra de la izquierda y el texto. */
    List<class_2561> energiaEntra() {
        List<class_2561> l = new ArrayList<>();
        if (receta.feEntra > 0) {
            l.add(texto("astralplus_rei.gasta_al_empezar", Textos.numero(receta.feEntra)));
        }
        if (receta.feTickEntra > 0) {
            l.add(texto("astralplus_rei.gasta_por_tick", Textos.numero(receta.feTickEntra)));
        }
        return l;
    }

    /** La energía que produce, para la barra de la derecha y el texto. */
    List<class_2561> energiaSale() {
        List<class_2561> l = new ArrayList<>();
        if (receta.feTickSale > 0) {
            l.add(texto("astralplus_rei.produce_por_tick", Textos.numero(receta.feTickSale)));
        }
        if (receta.feSale > 0) {
            l.add(texto("astralplus_rei.produce_al_acabar", Textos.numero(receta.feSale)));
        }
        return l;
    }

    /** El texto de debajo: tiempo, eje, energía y condiciones. Se escribe al abrir REI, en el idioma de ese momento. */
    List<class_2561> lineas() {
        List<class_2561> l = new ArrayList<>();
        String decimal = class_1074.method_4662("astralplus_rei.decimal");
        if (receta.ticksPorVelocidad.size() > 1) {
            Map.Entry<Integer, Integer> lenta = receta.ticksPorVelocidad.firstEntry();
            Map.Entry<Integer, Integer> rapida = receta.ticksPorVelocidad.lastEntry();
            l.add(texto("astralplus_rei.tiempo_eje",
                    Textos.segundos(lenta.getValue(), decimal), Textos.numero(lenta.getKey()),
                    Textos.segundos(rapida.getValue(), decimal), Textos.numero(rapida.getKey())));
        } else if (receta.ticks() > 0) {
            l.add(texto("astralplus_rei.tiempo", Textos.segundos(receta.ticks(), decimal)));
        }
        if (receta.necesitaEje()) {
            l.add(texto("astralplus_rei.eje", Textos.numero(Math.round(receta.estres))));
        }
        l.addAll(energiaEntra());
        l.addAll(energiaSale());
        if (!receta.dimensiones.isEmpty()) {
            List<String> nombres = new ArrayList<>();
            for (class_2960 d : receta.dimensiones) {
                nombres.add(nombreDimension(d));
            }
            l.add(texto(receta.dimensionesProhibidas ? "astralplus_rei.no_en" : "astralplus_rei.solo_en",
                    String.join(", ", nombres)));
        }
        if (receta.cielo) {
            l.add(texto("astralplus_rei.cielo"));
        }
        if (receta.estructura) {
            l.add(texto("astralplus_rei.estructura"));
        }
        return l;
    }

    private static String nombreDimension(class_2960 d) {
        String clave = "astralplus_rei.dimension." + d.method_12836() + "." + d.method_12832();
        return class_1074.method_4663(clave) ? class_1074.method_4662(clave) : d.method_12832();
    }

    private static class_2561 texto(String clave, Object... argumentos) {
        return new class_2588(clave, argumentos);
    }
}

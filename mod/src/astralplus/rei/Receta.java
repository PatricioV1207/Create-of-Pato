package astralplus.rei;

import java.util.ArrayList;
import java.util.List;
import java.util.TreeMap;
import me.shedaniel.rei.api.common.entry.EntryIngredient;
import net.minecraft.class_2960; // ResourceLocation

/**
 * Lo que pide y da una receta de Custom Machinery, ya leído. Las recetas que solo cambian en la velocidad
 * del eje y el tiempo (como el tritio del Gas Mixer, una por cada RPM de 1 a 256) se juntan en una sola.
 */
final class Receta {
    final class_2960 id;
    final class_2960 maquina;
    final List<EntryIngredient> objetosEntran = new ArrayList<>();
    final List<EntryIngredient> objetosSalen = new ArrayList<>();
    final List<EntryIngredient> fluidosEntran = new ArrayList<>();
    final List<EntryIngredient> fluidosSalen = new ArrayList<>();
    long feEntra;
    long feSale;
    long feTickEntra;
    long feTickSale;
    final List<class_2960> dimensiones = new ArrayList<>();
    boolean dimensionesProhibidas;
    boolean cielo;
    boolean estructura;
    /** Impacto de estrés que pide al eje, o -1 si no necesita eje. */
    float estres = -1;
    /** Velocidad del eje en RPM (0 si no necesita eje) → duración en ticks. */
    final TreeMap<Integer, Integer> ticksPorVelocidad = new TreeMap<>();
    /** Todo lo que pide y da, salvo el tiempo y la velocidad: dos recetas con la misma firma se juntan. */
    final StringBuilder firma = new StringBuilder();

    Receta(class_2960 id, class_2960 maquina) {
        this.id = id;
        this.maquina = maquina;
    }

    /** Junta otra receta con la misma firma: solo añade su velocidad y su tiempo. */
    Receta juntar(Receta otra) {
        otra.ticksPorVelocidad.forEach(ticksPorVelocidad::putIfAbsent);
        return this;
    }

    /** El tiempo que muestra la flecha: el de la velocidad más alta (el más corto). */
    int ticks() {
        return ticksPorVelocidad.isEmpty() ? 0 : ticksPorVelocidad.lastEntry().getValue();
    }

    boolean necesitaEje() {
        return estres >= 0;
    }
}

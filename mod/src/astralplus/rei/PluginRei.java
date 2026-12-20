package astralplus.rei;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import me.shedaniel.rei.api.client.plugins.REIClientPlugin;
import me.shedaniel.rei.api.client.registry.category.CategoryRegistry;
import me.shedaniel.rei.api.client.registry.display.DisplayRegistry;
import me.shedaniel.rei.api.common.util.EntryStacks;
import net.minecraft.class_1863; // RecipeManager
import net.minecraft.class_2960; // ResourceLocation
import net.minecraft.class_310; // Minecraft
import net.minecraft.class_634; // ClientPacketListener
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * Plugin de REI del capítulo 7. Custom Machinery solo sabe enseñar sus recetas en JEI, que este pack no usa,
 * y StarEI (el de Create: Astral) solo trae las del pack escritas a mano. Este lee las nuestras del juego.
 * REI lo vuelve a llamar cada vez que llegan las recetas (al entrar en un mundo o tras /reload).
 */
public class PluginRei implements REIClientPlugin {
    static final Logger LOG = LoggerFactory.getLogger("astralplus_rei");

    private final Map<class_2960, List<PantallaMaquina>> pantallas = new LinkedHashMap<>();

    @Override
    public void registerCategories(CategoryRegistry registro) {
        pantallas.clear();
        LectorRecetas.leer(gestorDeRecetas()).forEach((maquina, recetas) -> {
            List<PantallaMaquina> lista = new ArrayList<>();
            for (Receta r : recetas) {
                lista.add(new PantallaMaquina(r));
            }
            pantallas.put(maquina, lista);
            CategoriaMaquina categoria = new CategoriaMaquina(maquina, lista);
            registro.add(categoria);
            registro.addWorkstations(CategoriaMaquina.idDe(maquina), EntryStacks.of(categoria.objetoMaquina()));
            // Sin el botón «+» de REI: estas recetas no se pueden pasar a una mesa de crafteo
            registro.removePlusButton(CategoriaMaquina.idDe(maquina));
        });
    }

    @Override
    public void registerDisplays(DisplayRegistry registro) {
        int n = 0;
        for (List<PantallaMaquina> lista : pantallas.values()) {
            for (PantallaMaquina p : lista) {
                registro.add(p);
                n++;
            }
        }
        LOG.info("[ASTRALPLUS-REI] pantallas={} maquinas={}", n, pantallas.size());
    }

    /** Las recetas que el servidor mandó a este cliente (null en el menú principal). */
    private static class_1863 gestorDeRecetas() {
        class_634 conexion = class_310.method_1551().method_1562();
        return conexion == null ? null : conexion.method_2877();
    }
}

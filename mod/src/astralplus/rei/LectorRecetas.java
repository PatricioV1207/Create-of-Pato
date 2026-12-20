package astralplus.rei;

import dev.architectury.fluid.FluidStack;
import fr.frinn.custommachinery.api.requirement.IRequirement;
import fr.frinn.custommachinery.api.requirement.RequirementIOMode;
import fr.frinn.custommachinery.common.crafting.machine.CustomMachineRecipe;
import fr.frinn.custommachinery.common.requirement.DimensionRequirement;
import fr.frinn.custommachinery.common.requirement.EnergyPerTickRequirement;
import fr.frinn.custommachinery.common.requirement.EnergyRequirement;
import fr.frinn.custommachinery.common.requirement.FluidRequirement;
import fr.frinn.custommachinery.common.requirement.ItemRequirement;
import fr.frinn.custommachinery.common.requirement.SkyRequirement;
import fr.frinn.custommachinery.common.requirement.StructureRequirement;
import fr.frinn.custommachinery.common.util.ingredient.IIngredient;
import fr.frinn.custommachinery.impl.requirement.AbstractChanceableRequirement;
import fr.frinn.custommachinery.impl.requirement.AbstractRequirement;
import java.lang.reflect.Field;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;
import me.shedaniel.rei.api.common.entry.EntryIngredient;
import me.shedaniel.rei.api.common.entry.EntryStack;
import me.shedaniel.rei.api.common.util.EntryStacks;
import net.minecraft.class_1074; // I18n
import net.minecraft.class_1792; // Item
import net.minecraft.class_1799; // ItemStack
import net.minecraft.class_1860; // Recipe
import net.minecraft.class_1863; // RecipeManager
import net.minecraft.class_2378; // Registry
import net.minecraft.class_2487; // CompoundTag
import net.minecraft.class_2561; // Component
import net.minecraft.class_2588; // TranslatableComponent
import net.minecraft.class_2960; // ResourceLocation
import net.minecraft.class_3611; // Fluid

/**
 * Lee del juego las recetas de Custom Machinery del capítulo 7: las de nuestras máquinas («astralplus:…»)
 * y las nuestras en máquinas del pack (las recetas «astralplus:…», como el tritio del Gas Mixer).
 * No hay ninguna receta escrita aquí: si una receta cambia en los scripts, REI la enseña cambiada.
 */
final class LectorRecetas {
    static final String NUESTRO = "astralplus";

    private LectorRecetas() {
    }

    /** Máquina → sus recetas, en orden de id. Las que solo cambian en la velocidad del eje van juntas. */
    static Map<class_2960, List<Receta>> leer(class_1863 gestor) {
        Map<class_2960, List<Receta>> salida = new TreeMap<>(Comparator.comparing(class_2960::toString));
        if (gestor == null) {
            return salida;
        }
        List<CustomMachineRecipe> nuestras = new ArrayList<>();
        for (class_1860<?> receta : gestor.method_8126()) {
            if (receta instanceof CustomMachineRecipe r
                    && (NUESTRO.equals(r.getRecipeId().method_12836()) || NUESTRO.equals(r.getMachineId().method_12836()))) {
                nuestras.add(r);
            }
        }
        nuestras.sort(Comparator.comparing(r -> r.getRecipeId().toString()));
        Map<class_2960, Map<String, Receta>> grupos = new LinkedHashMap<>();
        for (CustomMachineRecipe r : nuestras) {
            Receta leida;
            try {
                leida = leer(r);
            } catch (RuntimeException e) {
                PluginRei.LOG.warn("[ASTRALPLUS-REI] no se pudo leer la receta {}", r.getRecipeId(), e);
                continue;
            }
            grupos.computeIfAbsent(leida.maquina, k -> new LinkedHashMap<>())
                    .merge(leida.firma.toString(), leida, Receta::juntar);
        }
        grupos.forEach((maquina, porFirma) -> salida.put(maquina, new ArrayList<>(porFirma.values())));
        return salida;
    }

    private static Receta leer(CustomMachineRecipe r) {
        Receta receta = new Receta(r.getRecipeId(), r.getMachineId());
        int velocidad = 0;
        for (IRequirement<?> q : r.getRequirements()) {
            boolean entra = !(q instanceof AbstractRequirement<?> a) || a.getMode() == RequirementIOMode.INPUT;
            double probabilidad = q instanceof AbstractChanceableRequirement<?> c ? c.getChance() : 1;
            String modo = entra ? "<" : ">";
            if (q instanceof ItemRequirement) {
                IIngredient<class_1792> objeto = campo(q, "item");
                int cantidad = campo(q, "amount");
                class_2487 nbt = campo(q, "nbt");
                List<EntryStack<class_1799>> pilas = new ArrayList<>();
                for (class_1792 o : objeto.getAll()) {
                    class_1799 pila = new class_1799(o, cantidad);
                    if (nbt != null && !nbt.method_33133()) {
                        pila.method_7980(nbt.method_10553());
                        receta.firma.append(nbt);
                    }
                    pilas.add(conProbabilidad(EntryStacks.of(pila), probabilidad));
                    receta.firma.append("i").append(modo).append(class_2378.field_11142.method_10221(o)).append(cantidad);
                }
                (entra ? receta.objetosEntran : receta.objetosSalen).add(EntryIngredient.of(pilas));
            } else if (q instanceof FluidRequirement) {
                IIngredient<class_3611> fluido = campo(q, "fluid");
                long gotas = campo(q, "amount");
                List<EntryStack<FluidStack>> pilas = new ArrayList<>();
                for (class_3611 f : fluido.getAll()) {
                    pilas.add(conProbabilidad(EntryStacks.of(f, gotas), probabilidad));
                    receta.firma.append("f").append(modo).append(class_2378.field_11154.method_10221(f)).append(gotas);
                }
                (entra ? receta.fluidosEntran : receta.fluidosSalen).add(EntryIngredient.of(pilas));
            } else if (q instanceof EnergyPerTickRequirement) {
                int fe = campo(q, "amount");
                if (entra) {
                    receta.feTickEntra += fe;
                } else {
                    receta.feTickSale += fe;
                }
                receta.firma.append("et").append(modo).append(fe);
            } else if (q instanceof EnergyRequirement) {
                int fe = campo(q, "amount");
                if (entra) {
                    receta.feEntra += fe;
                } else {
                    receta.feSale += fe;
                }
                receta.firma.append("e").append(modo).append(fe);
            } else if (q instanceof DimensionRequirement) {
                List<class_2960> filtro = campo(q, "filter");
                receta.dimensiones.addAll(filtro);
                receta.dimensionesProhibidas = campo(q, "blacklist");
                receta.firma.append("d").append(filtro).append(receta.dimensionesProhibidas);
            } else if (q instanceof SkyRequirement) {
                receta.cielo = true;
                receta.firma.append("s");
            } else if (q instanceof StructureRequirement) {
                receta.estructura = true;
                receta.firma.append("st");
            } else if (q.getClass().getSimpleName().equals("ContraptionRequirement")) {
                // De Custom Machinery Create: la máquina necesita un eje que gire a esta velocidad
                velocidad = Math.round((Float) campo(q, "speed"));
                receta.estres = campo(q, "stress");
                receta.firma.append("c").append(receta.estres);
            }
        }
        receta.ticksPorVelocidad.put(velocidad, r.getRecipeTime());
        return receta;
    }

    /** Si la probabilidad no es del 100 %, lo dice al pasar el ratón por encima. */
    private static <T> EntryStack<T> conProbabilidad(EntryStack<T> pila, double probabilidad) {
        if (probabilidad >= 1) {
            return pila;
        }
        class_2561 texto = probabilidad <= 0
                ? new class_2588("astralplus_rei.no_se_gasta")
                : new class_2588("astralplus_rei.probabilidad",
                        Textos.porcentaje(probabilidad, class_1074.method_4662("astralplus_rei.decimal")));
        return pila.tooltip(texto);
    }

    /** Lee un campo privado de un requisito: Custom Machinery no los enseña de otra forma. */
    @SuppressWarnings("unchecked")
    static <T> T campo(Object objeto, String nombre) {
        for (Class<?> c = objeto.getClass(); c != null; c = c.getSuperclass()) {
            try {
                Field f = c.getDeclaredField(nombre);
                f.setAccessible(true);
                return (T) f.get(objeto);
            } catch (NoSuchFieldException e) {
                // sigue buscando en la clase madre
            } catch (IllegalAccessException e) {
                throw new IllegalStateException(e);
            }
        }
        throw new IllegalStateException("Custom Machinery cambió: " + objeto.getClass().getName() + " ya no tiene " + nombre);
    }
}

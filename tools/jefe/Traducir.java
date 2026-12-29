import java.io.*; import java.nio.file.*; import java.util.*;
import net.fabricmc.loader.impl.lib.mappingio.format.tiny.Tiny2FileReader;
import net.fabricmc.loader.impl.lib.mappingio.tree.MemoryMappingTree;
import net.fabricmc.loader.impl.lib.tinyremapper.*;

/** Cambia los nombres de Minecraft de un jar o carpeta: Traducir <nombres.tiny> <de> <a> <salida.jar> <biblioteca.jar o -> <entrada>… */
public class Traducir {
    public static void main(String[] a) throws Exception {
        MemoryMappingTree m = new MemoryMappingTree();
        try (Reader r = Files.newBufferedReader(Path.of(a[0]))) { Tiny2FileReader.read(r, m); }
        TinyRemapper t = TinyRemapper.newRemapper((nivel, texto) -> System.err.println(texto)).withMappings(TinyUtils.createMappingProvider(m, a[1], a[2])).build();
        Files.deleteIfExists(Path.of(a[3]));
        try (OutputConsumerPath s = new OutputConsumerPath.Builder(Path.of(a[3])).build()) {
            if (!a[4].equals("-")) t.readClassPathAsync(Path.of(a[4])).join();
            for (int i = 5; i < a.length; i++) t.readInputsAsync(null, Path.of(a[i])).join();
            t.apply(s);
        } finally { t.finish(); }
    }
}

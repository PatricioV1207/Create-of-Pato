// Revisa la sintaxis de scripts de KubeJS con el mismo analizador Rhino que usa el pack.
// Uso: java -cp <rhino.jar> tools/RevisarJs.java archivo1.js archivo2.js ...
import dev.latvian.mods.rhino.CompilerEnvirons;
import dev.latvian.mods.rhino.EvaluatorException;
import dev.latvian.mods.rhino.Parser;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;

public class RevisarJs {
    public static void main(String[] args) throws Exception {
        int errores = 0;
        for (String nombre : args) {
            String texto = Files.readString(Path.of(nombre), StandardCharsets.UTF_8);
            try {
                new Parser(new CompilerEnvirons()).parse(texto, nombre, 1);
            } catch (EvaluatorException e) {
                errores++;
                System.out.println("ERROR " + nombre + ":" + e.lineNumber() + ": " + e.details());
            } catch (RuntimeException e) {
                errores++;
                System.out.println("ERROR " + nombre + ": " + e);
            }
        }
        System.exit(errores == 0 ? 0 : 1);
    }
}

// Revisa los scripts de KubeJS con el mismo analizador Rhino que usa el pack.
// Uso: java -cp <rhino.jar> tools/RevisarJs.java archivo1.js archivo2.js ...
//
// Además de la sintaxis, busca un fallo de este Rhino (visto en la partida de prueba del 2026-12-18):
// un const dentro de un bloque (if, else, for o { }) lanza «redeclaration of var» al ejecutarse si la
// función que lo contiene crea otra función, o si el bloque está al nivel principal del script.
import dev.latvian.mods.rhino.CompilerEnvirons;
import dev.latvian.mods.rhino.EvaluatorException;
import dev.latvian.mods.rhino.Parser;
import dev.latvian.mods.rhino.ast.AstNode;
import dev.latvian.mods.rhino.ast.AstRoot;
import dev.latvian.mods.rhino.ast.FunctionNode;
import dev.latvian.mods.rhino.ast.VariableDeclaration;
import java.lang.reflect.Field;
import java.lang.reflect.Modifier;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Collection;
import java.util.Collections;
import java.util.IdentityHashMap;
import java.util.List;
import java.util.Set;

public class RevisarJs {
    public static void main(String[] args) throws Exception {
        int errores = 0;
        for (String nombre : args) {
            String texto = Files.readString(Path.of(nombre), StandardCharsets.UTF_8);
            AstRoot raiz;
            try {
                raiz = new Parser(new CompilerEnvirons()).parse(texto, nombre, 1);
            } catch (EvaluatorException e) {
                errores++;
                System.out.println("ERROR " + nombre + ":" + e.lineNumber() + ": " + e.details());
                continue;
            } catch (RuntimeException e) {
                errores++;
                System.out.println("ERROR " + nombre + ": " + e);
                continue;
            }
            for (int linea : constEnBloquePeligroso(raiz)) {
                errores++;
                System.out.println("ERROR " + nombre + ":" + linea
                        + ": const dentro de un bloque: este Rhino falla al ejecutarlo; usa let");
            }
        }
        System.exit(errores == 0 ? 0 : 1);
    }

    static List<Integer> constEnBloquePeligroso(AstRoot raiz) throws IllegalAccessException {
        List<AstNode> nodos = new ArrayList<>();
        recorrer(raiz, Collections.newSetFromMap(new IdentityHashMap<>()), nodos);
        // Funciones (o el script, null) que crean otra función dentro
        Set<FunctionNode> conFuncionInterna = Collections.newSetFromMap(new IdentityHashMap<>());
        boolean scriptConFuncion = false;
        for (AstNode n : nodos) {
            if (n instanceof FunctionNode) {
                FunctionNode madre = n.getEnclosingFunction();
                if (madre == null) scriptConFuncion = true;
                else conFuncionInterna.add(madre);
            }
        }
        List<Integer> lineas = new ArrayList<>();
        for (AstNode n : nodos) {
            if (!(n instanceof VariableDeclaration) || !((VariableDeclaration) n).isConst()) continue;
            FunctionNode madre = n.getEnclosingFunction();
            AstNode padre = n.getParent();
            boolean peligroso;
            if (madre == null) peligroso = !(padre instanceof AstRoot);
            else peligroso = conFuncionInterna.contains(madre) && padre != madre.getBody();
            if (peligroso) lineas.add(n.getLineno());
        }
        Collections.sort(lineas);
        return lineas;
    }

    // Este Rhino no trae visit(): se recorren por reflexión los campos que apuntan a nodos.
    static void recorrer(Object o, Set<Object> vistos, List<AstNode> nodos) throws IllegalAccessException {
        if (!(o instanceof AstNode) || !vistos.add(o)) return;
        nodos.add((AstNode) o);
        for (Class<?> c = o.getClass(); c != null && c != Object.class; c = c.getSuperclass()) {
            for (Field f : c.getDeclaredFields()) {
                if (Modifier.isStatic(f.getModifiers())) continue;
                f.setAccessible(true);
                Object v = f.get(o);
                if (v instanceof AstNode) recorrer(v, vistos, nodos);
                else if (v instanceof Collection) for (Object e : (Collection<?>) v) recorrer(e, vistos, nodos);
            }
        }
    }
}

package astralplus.jefe;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/** Daño, forma y alcance de cada golpe, y cuándo elige el guardián cada ataque. Los daños son la propuesta del diseño. */
public final class Ataques {
    public enum Forma { LINEA, CONO, CIRCULO }

    /**
     * Un golpe. LINEA: a = largo, b = ancho. CONO: a = alcance, b = grados a cada lado. CIRCULO: a = radio, b = centro por delante.
     * lado y arriba = empujón. BAJO se evita saltando; FUERTE hace temblar la cámara y rompe el escudo.
     */
    public record Golpe(Forma forma, float a, float b, float dano, float lado, float arriba, boolean bajo, boolean fuerte) {
    }

    /** Ataque que puede elegir entre min y max bloques. «tarde»: solo tras perder un cuarto de la vida. */
    public record Opcion(String id, int fase, float min, float max, int peso, boolean tarde) {
    }

    private static final Map<String, Map<Integer, List<Golpe>>> GOLPES = new HashMap<>();
    public static final List<Opcion> OPCIONES = new ArrayList<>();

    private Ataques() {
    }

    private static void golpe(String id, int n, Forma f, float a, float b, float dano, float lado, float arriba) {
        golpe(id, n, f, a, b, dano, lado, arriba, false, false);
    }

    private static void golpe(String id, int n, Forma f, float a, float b, float dano, float lado, float arriba, boolean bajo, boolean fuerte) {
        GOLPES.computeIfAbsent(id, k -> new HashMap<>()).computeIfAbsent(n, k -> new ArrayList<>()).add(new Golpe(f, a, b, dano, lado, arriba, bajo, fuerte));
    }

    private static void opcion(String id, int fase, float min, float max, int peso, boolean tarde) {
        OPCIONES.add(new Opcion(id, fase, min, max, peso, tarde));
    }

    public static List<Golpe> golpes(String id, int n) {
        return GOLPES.getOrDefault(id, Map.of()).getOrDefault(n, List.of());
    }

    static {
        // Con lanza
        golpe("estocada", 0, Forma.LINEA, 6.5f, 1.6f, 14, .7f, .1f);
        golpe("tres_colmillos", 0, Forma.LINEA, 6.4f, 1.6f, 5, 0, 0);
        golpe("tres_colmillos", 1, Forma.LINEA, 6.4f, 1.6f, 5, 0, 0);
        golpe("tres_colmillos", 2, Forma.LINEA, 6.6f, 1.6f, 8, .8f, .15f);
        golpe("siega_baja", 0, Forma.CONO, 6.2f, 95, 8, .4f, .1f, true, false);
        golpe("gancho_garras", 0, Forma.CONO, 3.8f, 65, 8, .1f, .95f);
        golpe("patada", 0, Forma.CONO, 3.5f, 45, 4, .45f, .1f);
        golpe("patada", 1, Forma.CONO, 4.5f, 60, 8, 1.1f, .2f);
        golpe("danza_lanza", 0, Forma.CONO, 6.3f, 90, 5, .2f, 0);
        golpe("danza_lanza", 1, Forma.CONO, 6.1f, 90, 5, .2f, 0);
        golpe("danza_lanza", 2, Forma.CIRCULO, 6.3f, 0, 7, .4f, .1f);
        golpe("danza_lanza", 3, Forma.LINEA, 6.8f, 1.8f, 14, .5f, .3f, false, true);
        golpe("danza_lanza", 3, Forma.CIRCULO, 2.5f, 2.9f, 14, .7f, .3f, false, true);
        golpe("ciclon", 0, Forma.CIRCULO, 6.3f, 0, 8, .4f, .1f);
        golpe("ciclon", 1, Forma.CIRCULO, 6.3f, 0, 8, 1.2f, .25f);
        golpe("juicio", 0, Forma.LINEA, 6.8f, 1.8f, 20, .8f, .3f, false, true);
        golpe("juicio", 0, Forma.CIRCULO, 3.5f, 4.5f, 20, .8f, .3f, false, true);
        for (int i = 0; i < 4; i++) golpe("molinete", i, Forma.CONO, 4.3f, 70, 3, .15f, .05f);
        golpe("molinete", 4, Forma.LINEA, 6.8f, 1.6f, 12, .8f, .15f);
        golpe("guardia", 0, Forma.CONO, 4.3f, 75, 8, .1f, .1f);
        golpe("guardia", 1, Forma.LINEA, 6.9f, 1.6f, 12, .8f, .15f);
        golpe("meteoro", 0, Forma.CIRCULO, 4.5f, 1.8f, 18, .8f, .5f, false, true);
        golpe("trono_ataque", 0, Forma.CIRCULO, 4, 4.7f, 16, .8f, .5f, false, true);
        // Con garras
        golpe("salto_garras", 0, Forma.CIRCULO, 3, 2, 14, .4f, .2f, false, true);
        for (int i = 0; i < 3; i++) golpe("zarpazos", i, Forma.CONO, 4.4f, 65, 6, .1f, .05f);
        for (int i = 0; i < 5; i++) golpe("frenesi", i, Forma.CONO, 4.3f, 65, 4, .05f, .03f);
        golpe("frenesi", 5, Forma.CIRCULO, 3.5f, 1.8f, 14, .9f, .4f, false, true);
        golpe("talon", 0, Forma.CIRCULO, 3.5f, 1.7f, 14, .6f, .4f, false, true);
        golpe("caida_rey", 0, Forma.CIRCULO, 5, 0, 18, 1, .5f, false, true);
        golpe("onda_morada", 0, Forma.CIRCULO, 6, 0, 20, 1.3f, .5f, false, true);

        opcion("estocada", 1, 3, 7, 10, false);
        opcion("tres_colmillos", 1, 2, 6.5f, 10, false);
        opcion("siega_baja", 1, 0, 6, 9, false);
        opcion("gancho_garras", 1, 0, 3.6f, 9, false);
        opcion("patada", 1, 0, 3.6f, 9, false);
        opcion("danza_lanza", 1, 2, 7, 9, true);
        opcion("ciclon", 1, 0, 5, 6, false);
        opcion("molinete", 1, 4, 10, 9, false);
        opcion("guardia", 1, 0, 5, 6, false);
        opcion("juicio", 1, 3, 7, 8, true);
        opcion("lanza_arrojada", 1, 8, 26, 8, false);
        opcion("relampago", 1, 5.5f, 13, 9, false);
        opcion("meteoro", 1, 5, 15, 9, false);
        opcion("salto_garras", 2, 5, 14, 10, false);
        opcion("zarpazos", 2, 0, 5.5f, 10, false);
        opcion("frenesi", 2, 0, 5.5f, 9, false);
        opcion("agarre", 2, 2.5f, 7, 8, false);
        opcion("surcos", 2, 4, 14, 8, false);
        opcion("talon", 2, 3.5f, 11, 9, false);
        opcion("caida_rey", 2, 5, 18, 8, false);
    }
}

package astralplus.rei;

/** Números y tiempos tal como se leen en el juego. No usa nada de Minecraft: se prueba solo con Java. */
public final class Textos {
    /** Gotas de Fabric que caben en un mB. */
    public static final long GOTAS_POR_MB = 81;

    private Textos() {
    }

    /** 250 → «250»; 9999 → «9999»; 10000 → «10 000»; 1000000 → «1 000 000», como en las misiones. */
    public static String numero(long n) {
        String cifras = Long.toString(Math.abs(n));
        if (cifras.length() > 4) {
            StringBuilder s = new StringBuilder();
            int primero = cifras.length() % 3 == 0 ? 3 : cifras.length() % 3;
            s.append(cifras, 0, primero);
            for (int i = primero; i < cifras.length(); i += 3) {
                s.append(' ').append(cifras, i, i + 3);
            }
            cifras = s.toString();
        }
        return n < 0 ? "-" + cifras : cifras;
    }

    /** Ticks a segundos (20 por segundo): 200 → «10 s»; 30 → «1,5 s» con el separador decimal que se pase. */
    public static String segundos(int ticks, String decimal) {
        return decimales(ticks / 20.0, decimal) + " s";
    }

    /** Gotas a mB. */
    public static long milicubos(long gotas) {
        return gotas / GOTAS_POR_MB;
    }

    /** 0.25 → «25»; 0.125 → «12,5». */
    public static String porcentaje(double probabilidad, String decimal) {
        return decimales(probabilidad * 100, decimal);
    }

    /** Hasta dos decimales, sin ceros de sobra. */
    private static String decimales(double valor, String decimal) {
        long centesimas = Math.round(valor * 100);
        String entero = Long.toString(centesimas / 100);
        long resto = Math.abs(centesimas % 100);
        if (resto == 0) {
            return entero;
        }
        String fraccion = resto < 10 ? "0" + resto : Long.toString(resto);
        if (fraccion.endsWith("0")) {
            fraccion = fraccion.substring(0, 1);
        }
        return entero + decimal + fraccion;
    }
}

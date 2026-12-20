package astralplus.rei;

/** Prueba de Textos sin Minecraft: la ejecuta tools/test_mod_rei.py. Termina con «OK» o con código 1. */
public final class PruebaTextos {
    private static int fallos = 0;

    private static void igual(String esperado, String real) {
        if (!esperado.equals(real)) {
            System.out.println("FALLO: se esperaba «" + esperado + "» y salió «" + real + "»");
            fallos++;
        }
    }

    public static void main(String[] args) {
        // Números: sin separar hasta 9999 y con espacios de miles desde 10 000, como en las misiones
        igual("0", Textos.numero(0));
        igual("250", Textos.numero(250));
        igual("9999", Textos.numero(9999));
        igual("10 000", Textos.numero(10000));
        igual("1 000 000", Textos.numero(1000000));
        igual("-512", Textos.numero(-512));

        // Tiempos: 20 ticks son 1 segundo; los decimales con el separador del idioma
        igual("10 s", Textos.segundos(200, ","));
        igual("1 s", Textos.segundos(20, ","));
        igual("1,5 s", Textos.segundos(30, ","));
        igual("1.5 s", Textos.segundos(30, "."));
        igual("0,05 s", Textos.segundos(1, ","));
        igual("30 s", Textos.segundos(600, ","));

        // Líquidos: Fabric cuenta en gotas, 81 por mB
        igual("500", Textos.numero(Textos.milicubos(500 * 81)));
        igual("1000", Textos.numero(Textos.milicubos(81000)));

        // Probabilidades
        igual("25", Textos.porcentaje(0.25, ","));
        igual("12,5", Textos.porcentaje(0.125, ","));
        igual("12.5", Textos.porcentaje(0.125, "."));

        if (fallos > 0) {
            System.exit(1);
        }
        System.out.println("OK");
    }
}

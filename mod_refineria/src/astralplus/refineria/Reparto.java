package astralplus.refineria;

import java.util.Random;

/** Los números de la máquina. El orden de los líquidos es el de los depósitos: silicio, itrio y Vibranium. */
final class Reparto {
    /** Un mineral cuesta 2 minutos (2400 ticks). Se cuenta en medios ticks para que 1,5 veces más rápido salga exacto. */
    static final int TOTAL = 4800;
    /** Por nivel de mejora: lo que avanza y la energía que gasta en cada tick. */
    static final int[] PASO = {2, 3, 4, 8}, ENERGIA = {160, 160, 160, 640};
    /** Lo más que puede salir de cada líquido, en raciones. Ese hueco tiene que estar libre para trabajar. */
    static final int[][] MAXIMO = {{1, 1, 1}, {1, 1, 2}, {2, 2, 2}, {2, 2, 3}};
    /** Una ración: 3 pepitas. En el pack, una pepita son 1000 y un lingote 9000. */
    static final long PEPITA = 1000, RACION = 3 * PEPITA;

    private Reparto() {
    }

    /** Cuántas raciones de cada líquido da un mineral. */
    static int[] tira(int nivel, Random r) {
        int[] s = {1, 1, 1};
        switch (nivel) {
            case 1 -> s[2] = r.nextFloat() < .25f ? 2 : 1;
            case 2 -> {
                if (r.nextFloat() < .75f) { // «al menos dos»: el Vibranium y otro al azar, y 1 de cada 4 veces los tres
                    s[2] = 2;
                    if (r.nextInt(4) == 0) s[0] = s[1] = 2;
                    else s[r.nextInt(2)] = 2;
                }
            }
            case 3 -> {
                s[0] = s[1] = 2;
                s[2] = r.nextFloat() < .25f ? 3 : 2;
            }
            default -> { }
        }
        return s;
    }
}

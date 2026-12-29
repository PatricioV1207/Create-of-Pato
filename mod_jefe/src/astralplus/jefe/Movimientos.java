package astralplus.jefe;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import java.io.InputStreamReader;
import java.io.Reader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/** Lo que la pelea necesita saber de cada animación. Sale de las coreografías (exportar_mod.py), así que daño e imagen coinciden. */
public final class Movimientos {
    /** Tiempos en ticks (20 por segundo) y distancias en bloques. x = derecha del guardián, z = hacia delante. */
    public static final class Mov {
        public final String id;
        public final int num, dur;
        public final int[] golpes;
        public final float[] av, alto, brillo;
        public final float[][] estela, mano, area;
        public final float[] suelta, sale, clavada;

        Mov(String id, int num, JsonObject o) {
            this.id = id;
            this.num = num;
            dur = Math.round(o.get("dur").getAsFloat() * 20);
            float[] g = lista(o, "golpes");
            golpes = new int[g.length];
            for (int i = 0; i < g.length; i++) golpes[i] = Math.round(g[i] * 20);
            av = lista(o, "av");
            alto = lista(o, "alto");
            brillo = lista(o, "brillo");
            estela = listas(o, "estela");
            mano = listas(o, "mano");
            area = listas(o, "area");
            suelta = lista(o, "suelta");
            sale = lista(o, "sale");
            clavada = lista(o, "clavada");
        }

        static float en(float[] v, int i) {
            return v.length == 0 ? 0 : v[Math.max(0, Math.min(v.length - 1, i))];
        }

        public float av(int t) {
            return en(av, t);
        }

        public float alto(int t) {
            return en(alto, t);
        }

        public float brillo(int t) {
            return brillo.length == 0 ? 1 : en(brillo, t);
        }

        /** Cuánto por delante del guardián queda el centro del área n en el momento del golpe. */
        public float centro(int n) {
            return n >= area.length ? 0 : area[n][2] - av(Math.round(area[n][0] * 20));
        }
    }

    public static final List<Mov> LISTA = new ArrayList<>();
    private static final Map<String, Mov> POR_ID = new LinkedHashMap<>();

    static {
        try (Reader r = new InputStreamReader(Movimientos.class.getResourceAsStream("/astralplus_jefe_movimientos.json"), StandardCharsets.UTF_8)) {
            for (Map.Entry<String, JsonElement> e : JsonParser.parseReader(r).getAsJsonObject().entrySet()) {
                Mov m = new Mov(e.getKey(), LISTA.size(), e.getValue().getAsJsonObject());
                LISTA.add(m);
                POR_ID.put(m.id, m);
            }
        } catch (java.io.IOException e) {
            throw new java.io.UncheckedIOException(e);
        }
    }

    private Movimientos() {
    }

    public static Mov de(String id) {
        return POR_ID.get(id);
    }

    public static Mov de(int num) {
        return num < 0 || num >= LISTA.size() ? null : LISTA.get(num);
    }

    private static float[] lista(JsonObject o, String n) {
        return o.has(n) ? numeros(o.getAsJsonArray(n)) : new float[0];
    }

    private static float[][] listas(JsonObject o, String n) {
        if (!o.has(n)) return new float[0][];
        JsonArray a = o.getAsJsonArray(n);
        float[][] r = new float[a.size()][];
        for (int i = 0; i < r.length; i++) r[i] = numeros(a.get(i).getAsJsonArray());
        return r;
    }

    private static float[] numeros(JsonArray a) {
        float[] r = new float[a.size()];
        for (int i = 0; i < r.length; i++) r[i] = a.get(i).getAsFloat();
        return r;
    }
}

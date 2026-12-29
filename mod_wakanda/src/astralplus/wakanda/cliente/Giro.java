package astralplus.wakanda.cliente;

import astralplus.wakanda.WakandaMod;
import java.util.Map;
import java.util.WeakHashMap;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;

/** La vuelta de la punta de cada jugador. Arranca al minar, coge velocidad y al parar se frena poco a poco. */
public class Giro {
    private static final Map<LivingEntity, Giro> TODOS = new WeakHashMap<>();
    /** Grados por tick a toda velocidad: unas dos vueltas y media por segundo. */
    static final float TOPE = 46;
    /** Quién lleva lo que se está dibujando ahora. Lo pone ManoMixin. */
    public static LivingEntity quien;

    float angulo, antes, rapidez;

    static void avanza(ClientLevel m) {
        for (Player p : m.players()) {
            boolean lleva = WakandaMod.esTaladro(p.getMainHandItem());
            if (!lleva && !TODOS.containsKey(p)) continue;
            Giro g = TODOS.computeIfAbsent(p, x -> new Giro());
            // Mientras se mina, el juego mueve el brazo sin parar, también el de los demás jugadores
            float meta = lleva && p.swinging ? TOPE : 0;
            g.rapidez += (meta - g.rapidez) * (meta > 0 ? .35f : .12f);
            if (meta == 0 && g.rapidez < .3f) g.rapidez = 0;
            g.antes = g.angulo;
            g.angulo += g.rapidez;
            if (g.angulo > 36000) {
                g.angulo -= 36000;
                g.antes -= 36000;
            }
        }
    }

    static float angulo(float parcial) {
        Giro g = quien == null ? null : TODOS.get(quien);
        return g == null ? 0 : Mth.lerp(parcial, g.antes, g.angulo) % 360;
    }

    static boolean parado() {
        Giro g = quien == null ? null : TODOS.get(quien);
        return g == null || g.rapidez == 0;
    }
}

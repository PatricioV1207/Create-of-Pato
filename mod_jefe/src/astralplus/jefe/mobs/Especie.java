package astralplus.jefe.mobs;

import astralplus.jefe.Ataques.Forma;
import astralplus.jefe.Ataques.Golpe;
import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import java.io.InputStreamReader;
import java.io.Reader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;

/** Los mobs de Wakanda: vida, tamaño y ataques. Los números son la propuesta del diseño («Los mobs»). */
public enum Especie {
    // id de los archivos, id en el juego, vida, armadura, velocidad, ancho, alto, experiencia, tono de voz, sonidos, ataques
    DEMONIO("espiritu_demonio", "demon_spirit", 40, 2, .26f, 1.1f, 2.4f, 8, .75f, SoundEvents.ZOGLIN_ANGRY, SoundEvents.ZOGLIN_HURT, SoundEvents.ZOGLIN_DEATH,
            ataque("zarpazo", 0, 2.4f, 0, Forma.CONO, 2.5f, 60, 8, .4f, .1f)),
    RINOCERONTE("rinoceronte", "war_rhino", 100, 8, .24f, 2.2f, 2.5f, 15, .8f, SoundEvents.RAVAGER_AMBIENT, SoundEvents.RAVAGER_HURT, SoundEvents.RAVAGER_DEATH,
            ataque("carga", 5, 14, 100, Forma.LINEA, 2.6f, 2.4f, 12, 1.1f, .4f),
            ataque("cornada", 0, 3.6f, 0, Forma.LINEA, 3.7f, 1.8f, 8, .3f, .45f)),
    ANANSI("anansi", "anansi", 60, 4, .28f, 1.9f, 1.5f, 15, .6f, SoundEvents.SPIDER_AMBIENT, SoundEvents.SPIDER_HURT, SoundEvents.SPIDER_DEATH,
            ataque("mordisco", 0, 2.1f, 0, Forma.LINEA, 2.0f, 1.6f, 8, .3f, .1f),
            ataque("red", 4, 18, 120, Forma.LINEA, 0, 0, 0, 0, 0)),
    GUARDIA("guardia_real", "royal_guard", 80, 8, .25f, .7f, 2.0f, 15, .9f, null, SoundEvents.PLAYER_HURT, SoundEvents.PLAYER_DEATH,
            ataque("estocada", 1.8f, 3.1f, 0, Forma.LINEA, 3.0f, 1.0f, 10, .5f, .1f),
            ataque("barrido", 0, 2.2f, 0, Forma.CONO, 2.3f, 80, 8, .4f, .1f)),
    GORILA("gorila", "white_gorilla", 160, 6, .25f, 1.9f, 3.1f, 40, .6f, SoundEvents.HOGLIN_AMBIENT, SoundEvents.HOGLIN_HURT, SoundEvents.HOGLIN_DEATH,
            ataque("martillazo", 0, 2.9f, 0, Forma.CIRCULO, 1.5f, 1.4f, 14, .6f, .35f),
            ataque("golpe_suelo", 2, 6, 120, Forma.CIRCULO, 6.5f, 0, 10, .4f, .45f)),
    PANTERA("pantera", "corrupted_panther", 30, 0, .3f, 1.1f, 1.3f, 8, .6f, SoundEvents.CAT_STRAY_AMBIENT, SoundEvents.CAT_HURT, SoundEvents.CAT_DEATH,
            ataque("salto", 0, 7, 0, Forma.LINEA, 0, 0, 8, .4f, .1f)),
    COCODRILO("cocodrilo", "sobek_crocodile", 50, 6, .22f, 1.6f, 1.2f, 8, 1.5f, SoundEvents.RAVAGER_AMBIENT, SoundEvents.RAVAGER_HURT, SoundEvents.RAVAGER_DEATH,
            ataque("mordisco", 0, 2.6f, 0, Forma.LINEA, 2.6f, 1.6f, 10, .3f, .1f)),
    LEONA("leona", "sekhmet_lioness", 50, 4, .28f, 1.3f, 1.9f, 15, 1.2f, SoundEvents.POLAR_BEAR_AMBIENT, SoundEvents.POLAR_BEAR_HURT, SoundEvents.POLAR_BEAR_DEATH,
            ataque("zarpazo", 0, 2.2f, 0, Forma.CONO, 2.2f, 50, 8, .4f, .1f),
            ataque("rugido", 0, 5, 140, Forma.CONO, 6, 45, 0, 1.3f, .35f)),
    SIMBI("simbi", "simbi", 70, 4, .25f, 1.2f, 2.7f, 15, .8f, SoundEvents.CAT_HISS, SoundEvents.HUSK_HURT, SoundEvents.HUSK_DEATH,
            ataque("tajo", 0, 3.1f, 0, Forma.LINEA, 3.2f, 1.4f, 10, .4f, .1f),
            ataque("coletazo", 0, 3.1f, 60, Forma.CONO, 3.4f, 85, 8, .7f, .2f)),
    ENJAMBRE("enjambre", "swarm", 30, 0, .3f, 2.0f, 2.9f, 8, .6f, SoundEvents.BEE_LOOP_AGGRESSIVE, SoundEvents.BEE_HURT, SoundEvents.BEE_DEATH,
            ataque("picado", 2, 9, 0, Forma.LINEA, 0, 0, 6, .4f, .1f)),
    AEREA("guardia_aerea", "winged_guard", 60, 6, .3f, 1.0f, 2.4f, 15, .9f, null, SoundEvents.PLAYER_HURT, SoundEvents.PLAYER_DEATH,
            ataque("embestida", 3, 13, 0, Forma.LINEA, 0, 0, 10, .7f, .2f)),
    ELEFANTE("elefante", "sound_elephant", 180, 8, .21f, 2.4f, 3.4f, 40, .5f, SoundEvents.NOTE_BLOCK_DIDGERIDOO, SoundEvents.AMETHYST_BLOCK_HIT, SoundEvents.AMETHYST_BLOCK_BREAK,
            ataque("pisada", 0, 6, 0, Forma.CIRCULO, 7, 0, 12, .4f, .45f),
            ataque("barrito", 2, 8.5f, 100, Forma.LINEA, 9, 2.4f, 10, .9f, .2f));

    /** Un ataque se elige entre min y max bloques; espera = ticks hasta poder repetirlo, además del descanso normal. */
    public record Ataque(String id, float min, float max, int espera, Golpe golpe) {
    }

    /** Una animación: duración y golpes en ticks; vel = bloques por segundo a los que el paso no resbala. */
    public record Clip(String id, int dur, int[] golpes, float vel) {
    }

    private static final Map<Especie, List<Clip>> CLIPS = lee();

    public final String archivo, id;
    public final int vida, armadura, xp;
    public final float velocidad, ancho, alto, tono;
    public final SoundEvent voz, herida, muerte;
    public final Ataque[] ataques;

    Especie(String archivo, String id, int vida, int armadura, float velocidad, float ancho, float alto, int xp, float tono, SoundEvent voz, SoundEvent herida, SoundEvent muerte, Ataque... ataques) {
        this.archivo = archivo;
        this.id = id;
        this.vida = vida;
        this.armadura = armadura;
        this.velocidad = velocidad;
        this.ancho = ancho;
        this.alto = alto;
        this.xp = xp;
        this.tono = tono;
        this.voz = voz;
        this.herida = herida;
        this.muerte = muerte;
        this.ataques = ataques;
    }

    private static Ataque ataque(String id, float min, float max, int espera, Forma f, float a, float b, float dano, float lado, float arriba) {
        return new Ataque(id, min, max, espera, new Golpe(f, a, b, dano, lado, arriba, false, false));
    }

    /** Los que vuelan no andan ni caen: se mueven a su aire (Criatura.vuelaHacia). */
    public boolean vuela() {
        return this == ENJAMBRE || this == AEREA;
    }

    /** Las dos guardias viven en el palacio: no se alejan de su puesto ni desaparecen. */
    public boolean guarda() {
        return this == GUARDIA || this == AEREA;
    }

    /** Cuántos de los suyos caben cerca: los que cazan en pareja, dos. */
    public int juntos() {
        return this == DEMONIO || this == PANTERA || this == LEONA ? 2 : 1;
    }

    /** Lo más cerca que se pone para pegar cuerpo a cuerpo: la guardia guarda la distancia de su lanza. */
    public float cerca() {
        float m = 0;
        for (Ataque a : ataques) if (a.espera == 0) m = Math.max(m, a.max);
        return m * .85f;
    }

    public Clip clip(int n) {
        List<Clip> l = CLIPS.get(this);
        return n < 0 || n >= l.size() ? null : l.get(n);
    }

    public int numero(String clip) {
        List<Clip> l = CLIPS.get(this);
        for (int i = 0; i < l.size(); i++) if (l.get(i).id.equals(clip)) return i;
        throw new IllegalArgumentException(archivo + "." + clip);
    }

    private static Map<Especie, List<Clip>> lee() {
        Map<Especie, List<Clip>> m = new java.util.EnumMap<>(Especie.class);
        try (Reader r = new InputStreamReader(Especie.class.getResourceAsStream("/astralplus_jefe_mobs.json"), StandardCharsets.UTF_8)) {
            JsonObject todo = JsonParser.parseReader(r).getAsJsonObject();
            for (Especie e : values()) {
                List<Clip> l = new ArrayList<>();
                for (Map.Entry<String, JsonElement> c : todo.getAsJsonObject(e.archivo).entrySet()) {
                    JsonObject o = c.getValue().getAsJsonObject();
                    JsonArray g = o.getAsJsonArray("golpes");
                    int[] golpes = new int[g.size()];
                    for (int i = 0; i < golpes.length; i++) golpes[i] = Math.round(g.get(i).getAsFloat() * 20);
                    l.add(new Clip(c.getKey(), Math.round(o.get("dur").getAsFloat() * 20), golpes, o.get("vel").getAsFloat()));
                }
                m.put(e, l);
            }
        } catch (java.io.IOException x) {
            throw new java.io.UncheckedIOException(x);
        }
        return m;
    }
}

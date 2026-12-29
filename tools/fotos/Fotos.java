package fotos;

import com.google.gson.*;
import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.blaze3d.vertex.PoseStack;
import java.io.File;
import java.lang.reflect.Field;
import java.nio.file.*;
import java.util.*;
import net.fabricmc.api.ClientModInitializer;
import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import net.fabricmc.fabric.api.transfer.v1.fluid.FluidStorage;
import net.fabricmc.fabric.api.transfer.v1.fluid.FluidVariant;
import net.fabricmc.fabric.api.transfer.v1.item.*;
import net.fabricmc.fabric.api.transfer.v1.transaction.Transaction;
import net.minecraft.client.*;
import net.minecraft.client.gui.GuiComponent;
import net.minecraft.client.gui.screens.*;
import net.minecraft.client.gui.screens.worldselection.WorldPreset;
import net.minecraft.core.*;
import net.minecraft.nbt.TagParser;
import net.minecraft.network.chat.TextComponent;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.*;
import net.minecraft.tags.TagKey;
import net.minecraft.world.*;
import net.minecraft.world.entity.*;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.*;
import net.minecraft.world.level.*;
import net.minecraft.world.phys.*;

/** El fotógrafo: un mod que solo carga tools/fotos/fotos.py. Crea un mundo plano, hace lo que diga pasos.json, guarda las fotos y cierra el juego. */
public class Fotos implements ClientModInitializer {
    static final Path SALIDA = Path.of(System.getProperty("fotos.salida"));
    static final int Y = -60, CRAFTEO = 200; // el suelo del mundo plano; ticks que se espera a los ensambladores
    static final String TRAJE = "astralplus_traje:vibranium_";

    record Paso(String que, int espera, Runnable hace) { }
    record Casilla(int x, int y, String hacia, String objeto, String nbt) { }

    final List<Paso> pasos = new ArrayList<>();
    final List<String> notas = Collections.synchronizedList(new ArrayList<>());
    Minecraft c;
    boolean mundo;
    int calma, i, espera = 60;
    float giro = Float.NaN;

    @Override public void onInitializeClient() {
        ClientTickEvents.END_CLIENT_TICK.register(m -> {
            c = m;
            try { tick(); }
            catch (Throwable t) {
                t.printStackTrace();
                mal((i < pasos.size() ? pasos.get(i).que : "al empezar") + ": " + t);
                if (pasos.isEmpty()) fin(); else i++;
            }
        });
    }

    void tick() throws Exception {
        // el puntero del juego, en una esquina: si no, taparía cosas con sus carteles
        int d = 0;
        for (Field f : MouseHandler.class.getDeclaredFields()) if (f.getType() == double.class && d++ < 2) { f.setAccessible(true); f.setDouble(c.mouseHandler, 3); }
        if (!mundo) { if (c.screen instanceof TitleScreen && c.getOverlay() == null && ++calma > 30) { mundo = true; creaMundo(); prepara(); } return; }
        if (c.player == null || c.level == null || sv() == null || sv().getPlayerList().getPlayers().isEmpty()) return;
        c.getToasts().clear();
        if (cadena) sv().execute(() -> { try { transporta(); } catch (Throwable t) { cadena = false; mal("el transporte: " + t); } });
        if (!Float.isNaN(giro)) { float a = c.player.getYRot() + giro; c.player.yBodyRot = c.player.yBodyRotO = c.player.yHeadRot = c.player.yHeadRotO = a; }
        if (--espera > 0) return;
        if (i >= pasos.size()) { fin(); return; }
        if (i == 0 && c.screen != null) c.setScreen(null);
        Paso p = pasos.get(i);
        espera = p.espera;
        p.hace.run();
        i++;
    }

    void creaMundo() throws Exception {
        RegistryAccess r = RegistryAccess.builtinCopy();
        GameRules g = new GameRules();
        for (var x : List.of(GameRules.RULE_DOMOBSPAWNING, GameRules.RULE_DAYLIGHT, GameRules.RULE_WEATHER_CYCLE, GameRules.RULE_SENDCOMMANDFEEDBACK)) g.getRule(x).set(false, null);
        Field f = WorldPreset.class.getDeclaredField("field_25054"); // el mundo plano
        f.setAccessible(true);
        c.createLevel("fotos", new LevelSettings("fotos", GameType.CREATIVE, false, Difficulty.EASY, true, g, DataPackConfig.DEFAULT), r, ((WorldPreset) f.get(null)).create(r, 1, false, false));
    }

    void fin() {
        try { Files.write(SALIDA.resolve("resultado.txt"), notas); } catch (Exception e) { e.printStackTrace(); }
        Runtime.getRuntime().halt(0);
    }

    // --- ayudas ---

    void mal(String s) { notas.add("MAL: " + s); }
    MinecraftServer sv() { return c.getSingleplayerServer(); }
    ServerLevel tierra() { return sv().overworld(); }
    ServerPlayer jugador() { return sv().getPlayerList().getPlayers().get(0); }
    void paso(String que, int espera, Runnable r) { pasos.add(new Paso(que, espera, r)); }
    /** Un paso que hace el servidor del mundo, no la parte que dibuja. */
    void servidor(String que, int espera, Runnable r) { paso(que, espera, () -> sv().execute(() -> { try { r.run(); } catch (Throwable t) { t.printStackTrace(); mal(que + ": " + t); } })); }
    void manda(String s) { sv().getCommands().performCommand(sv().createCommandSourceStack().withLevel(tierra()), s); }

    void foto(String n) {
        paso("foto " + n, 1, () -> {
            try (var im = Screenshot.takeScreenshot(c.getMainRenderTarget())) { im.writeToFile(new File(SALIDA.toFile(), n + ".png")); }
            catch (Exception e) { throw new RuntimeException(e); }
        });
    }

    static Item item(String n) {
        if (n.startsWith("#")) for (var h : Registry.ITEM.getTagOrEmpty(TagKey.create(Registry.ITEM_REGISTRY, new ResourceLocation(n.substring(1))))) return h.value();
        return n.startsWith("#") ? Items.AIR : Registry.ITEM.get(new ResourceLocation(n));
    }
    static ItemStack pila(String n, String nbt) {
        ItemStack s = new ItemStack(item(n));
        if (s.isEmpty()) throw new IllegalArgumentException("no existe " + n);
        if (nbt != null) try { s.setTag(TagParser.parseTag(nbt)); } catch (Exception e) { throw new RuntimeException(e); }
        return s;
    }

    /** Mira al punto desde lejos: ang = grados hacia la derecha, alza = grados por encima, alto = bloques que caben de arriba abajo. */
    void camara(double x, double y, double z, double ang, double alza, double alto) {
        double d = alto / 2 / Math.tan(Math.toRadians(20)), a = Math.toRadians(ang), b = Math.toRadians(alza);
        ServerPlayer p = jugador();
        p.getAbilities().flying = true;
        p.onUpdateAbilities();
        p.teleportTo(tierra(), x + d * Math.cos(b) * Math.sin(a), y + d * Math.sin(b) - 1.62, z + d * Math.cos(b) * Math.cos(a), (float) (180 - ang), (float) alza);
    }
    void aPie(float cabeceo) {
        ServerPlayer p = jugador();
        p.getInventory().clearContent();
        p.getAbilities().flying = false;
        p.onUpdateAbilities();
        p.teleportTo(tierra(), .5, Y, 30.5, 180, cabeceo);
    }
    /** Vuelve a dejar la cámara como al principio: sin barra de vida ni mano, con poco ángulo. */
    void normal() {
        paso("cámara normal", 3, () -> { giro = Float.NaN; c.setScreen(null); c.options.hideGui = true; c.options.fov = 40; c.options.setCameraType(CameraType.FIRST_PERSON); });
    }

    // --- los pedidos ---

    void prepara() throws Exception {
        paso("inicio", 30, () -> { c.options.fovEffectScale = 0; c.options.guiScale = 4; c.resizeDisplay(); });
        servidor("hora", 5, () -> manda("time set 5000"));
        List<JsonObject> crafteos = new ArrayList<>();
        for (JsonElement e : JsonParser.parseString(Files.readString(Path.of(System.getProperty("fotos.pasos")))).getAsJsonArray()) {
            JsonObject p = e.getAsJsonObject();
            List<String> n = new ArrayList<>();
            p.getAsJsonArray("fotos").forEach(x -> n.add(x.getAsString()));
            String objeto = p.has("objeto") ? p.get("objeto").getAsString() : null;
            normal();
            switch (p.get("tipo").getAsString()) {
                case "crafteo" -> { crafteo(p, objeto, crafteos.size(), n); crafteos.add(p); }
                case "rei" -> rei(objeto, n.get(0));
                case "icono" -> { paso("icono " + objeto, 8, () -> c.setScreen(new Icono(pila(objeto, null)))); foto(n.get(0)); }
                case "mano" -> mano(objeto, n);
                case "mob" -> mob(objeto, p.get("alto").getAsDouble(), n.get(0));
                case "traje" -> traje(n);
                case "despertar" -> despertar(n);
            }
        }
        if (crafteos.isEmpty()) return;
        paso("espera a los ensambladores", CRAFTEO, () -> { });
        servidor("recoge", 10, () -> { for (int k = 0; k < crafteos.size(); k++) recoge(crafteos.get(k).get("objeto").getAsString(), k); });
    }

    static int sitio(int k) { return -40 + k * 16; }

    void crafteo(JsonObject p, String objeto, int k, List<String> n) {
        int ancho = p.get("ancho").getAsInt(), alto = p.get("alto").getAsInt(), ox = sitio(k);
        List<Casilla> casillas = new ArrayList<>();
        for (JsonElement e : p.getAsJsonArray("casillas")) {
            JsonArray q = e.getAsJsonArray();
            casillas.add(new Casilla(q.get(0).getAsInt(), q.get(1).getAsInt(), q.get(2).getAsString(), q.get(3).isJsonNull() ? null : q.get(3).getAsString(), q.get(4).isJsonNull() ? null : q.get(4).getAsString()));
        }
        servidor("monta " + objeto, 40, () -> {
            manda("forceload add " + ox + " -8 " + (ox + ancho) + " 0"); // para que siga trabajando cuando la cámara se vaya
            camara(ox + ancho / 2., Y + 1 + alto / 2., -4, 6, 3, Math.max(alto + .7, (ancho + .9) * 9 / 16));
            for (Casilla q : casillas) manda("setblock " + (ox + q.x) + " " + (Y + alto - q.y) + " -5 create:mechanical_crafter[facing=south,pointing=" + q.hacia + "]" + (q.objeto == null ? "{Cover:1b}" : ""));
            for (Casilla q : casillas) if (q.objeto != null) {
                var t = ItemStorage.SIDED.find(tierra(), new BlockPos(ox + q.x, Y + alto - q.y, -5), Direction.SOUTH);
                try (Transaction x = Transaction.openOuter()) {
                    if (t == null || t.insert(ItemVariant.of(pila(q.objeto, q.nbt)), 1, x) != 1) mal("no entra " + q.objeto + " en el crafteo de " + objeto);
                    x.commit();
                }
            }
        });
        paso("asienta", 80, () -> { });
        foto(n.get(0));
        servidor("motor de " + objeto, 2, () -> {
            Casilla a = casillas.stream().min(Comparator.comparingInt(Casilla::y)).orElseThrow();
            String donde = (ox + a.x) + " " + (Y + alto - a.y + 1);
            manda("setblock " + donde + " -5 create:cogwheel[axis=z]");
            manda("setblock " + donde + " -6 create:creative_motor[facing=south]{ScrollValue:256}");
        });
        paso("lista de " + objeto, 8, () -> c.setScreen(new Lista(casillas)));
        foto(n.get(1));
    }

    void recoge(String objeto, int k) {
        int hay = 0;
        Map<String, Integer> todo = new TreeMap<>();
        for (ItemEntity e : tierra().getEntitiesOfClass(ItemEntity.class, new AABB(sitio(k) - 4, Y - 2, -12, sitio(k) + 12, Y + 14, 4))) {
            todo.merge(Registry.ITEM.getKey(e.getItem().getItem()).toString(), e.getItem().getCount(), Integer::sum);
            if (e.getItem().is(item(objeto))) hay += e.getItem().getCount();
        }
        if (hay > 0) notas.add("crafteo de " + objeto + ": sale (" + hay + ")"); else mal("el crafteo de " + objeto + " no da el objeto; ha soltado " + todo);
    }

    void rei(String objeto, String n) {
        paso("rei " + objeto, 20, () -> {
            try { // por su nombre: así compila sin tener REI delante
                Class<?> v = Class.forName("me.shedaniel.rei.api.client.view.ViewSearchBuilder"), pilas = Class.forName("me.shedaniel.rei.api.common.util.EntryStacks"), pila = Class.forName("me.shedaniel.rei.api.common.entry.EntryStack");
                Object b = v.getMethod("builder").invoke(null);
                v.getMethod("addRecipesFor", pila).invoke(b, pilas.getMethod("of", ItemStack.class).invoke(null, pila(objeto, null)));
                if (!(Boolean) v.getMethod("open").invoke(b)) mal("REI no tiene ninguna receta de " + objeto);
            } catch (ReflectiveOperationException e) { throw new RuntimeException(e); }
        });
        foto(n);
    }

    void mano(String objeto, List<String> n) {
        servidor("mano " + objeto, 5, () -> { aPie(5); jugador().setItemInHand(InteractionHand.MAIN_HAND, pila(objeto, null)); });
        paso("primera persona", 50, () -> { c.options.hideGui = false; c.options.fov = 70; }); // sin la barra de vida tampoco se dibuja la mano
        foto(n.get(0));
        paso("de frente", 30, () -> { c.options.hideGui = true; c.options.fov = 54; giro = -30; c.options.setCameraType(CameraType.THIRD_PERSON_FRONT); });
        foto(n.get(1));
        servidor("suelta", 3, () -> jugador().getInventory().clearContent());
    }

    void traje(List<String> n) {
        servidor("traje", 5, () -> {
            aPie(-2);
            EquipmentSlot[] s = {EquipmentSlot.HEAD, EquipmentSlot.CHEST, EquipmentSlot.LEGS, EquipmentSlot.FEET};
            String[] q = {"helmet", "chestplate", "leggings", "boots"};
            for (int k = 0; k < 4; k++) jugador().setItemSlot(s[k], pila(TRAJE + q[k], null));
        });
        paso("de frente", 30, () -> { c.options.fov = 54; c.options.setCameraType(CameraType.THIRD_PERSON_FRONT); });
        float[] g = {0, -40, 180, 145};
        for (int k = 0; k < 4; k++) { float a = g[k]; paso("gira", 30, () -> giro = a); foto(n.get(k)); }
        servidor("quita el traje", 3, () -> jugador().getInventory().clearContent());
    }

    // --- despertar el Vibranium, con las máquinas de Create ---

    /** Pone un objeto en el depósito (o solo mira qué hay, si es null). */
    ItemStack deposito(int x, int z, ItemStack pon) {
        var t = ItemStorage.SIDED.find(tierra(), new BlockPos(x, Y, z), Direction.UP);
        if (t == null) throw new IllegalStateException("no hay depósito en " + x);
        try (Transaction q = Transaction.openOuter()) {
            if (pon != null && t.insert(ItemVariant.of(pon), 1, q) != 1) mal("no entra " + pon);
            q.commit();
        }
        try (Transaction q = Transaction.openOuter()) {
            for (var v : t.iterable(q)) if (!v.isResourceBlank()) return v.getResource().toStack((int) v.getAmount());
        }
        return ItemStack.EMPTY;
    }
    void comprueba(String que, boolean ok, Object mas) { if (ok) notas.add("despertar, " + que + ": bien"); else mal("despertar, " + que + ": " + mas); }
    static boolean es(ItemStack s, String n) { return s.is(item("astralplus_traje:" + n)); }
    void motores(int v) { for (int x : new int[] {58, 61}) manda("setblock " + x + " " + (Y + 2) + " 19 create:creative_motor[facing=south]{ScrollValue:" + v + "}"); }

    volatile boolean cadena;
    /** En qué depósito de los tres está el lingote, o -1. */
    int donde() { for (int x = 58; x <= 64; x += 3) if (!deposito(x, 20, null).isEmpty()) return x; return -1; }
    /** Lleva el lingote a la máquina que le toca y mantiene lleno el surtidor. */
    void transporta() {
        int x = donde();
        var agua = FluidStorage.SIDED.find(tierra(), new BlockPos(64, Y + 2, 20), Direction.UP);
        if (x < 0 || agua == null) return;
        try (Transaction q = Transaction.openOuter()) { if (agua.insert(FluidVariant.of(net.minecraft.world.level.material.Fluids.WATER), 81000, q) == 81000) q.commit(); }
        ItemStack s = deposito(x, 20, null);
        int va = s.hasTag() && s.getTag().contains("SequencedAssembly") ? 58 + 3 * (s.getTag().getCompound("SequencedAssembly").getInt("Step") % 3) : x;
        if (va == x) return;
        try (Transaction q = Transaction.openOuter()) {
            ItemVariant v = ItemVariant.of(s);
            if (ItemStorage.SIDED.find(tierra(), new BlockPos(x, Y, 20), Direction.UP).extract(v, 1, q) == 1 && ItemStorage.SIDED.find(tierra(), new BlockPos(va, Y, 20), Direction.UP).insert(v, 1, q) == 1) q.commit();
        }
    }
    LivingEntity vaca(double x, double z) {
        Entity e = EntityType.COW.create(tierra());
        ((Mob) e).setNoAi(true);
        e.moveTo(x, Y, z, 0, 0);
        tierra().addFreshEntity(e);
        return (LivingEntity) e;
    }
    void suelta(ItemStack s, double x, double z) {
        ItemEntity e = new ItemEntity(tierra(), x, Y, z, s, 0, 0, 0);
        e.setPickUpDelay(32767);
        tierra().addFreshEntity(e);
    }

    void despertar(List<String> n) {
        LivingEntity[] v = new LivingEntity[2];
        String[] maquina = {"create:deployer[facing=down,axis_along_first=false]", "create:mechanical_press[facing=south]", "create:spout"};
        long[] t0 = new long[1];
        servidor("las tres máquinas", 20, () -> {
            for (int k = 0; k < 3; k++) {
                manda("setblock " + (58 + 3 * k) + " " + Y + " 20 create:depot");
                manda("setblock " + (58 + 3 * k) + " " + (Y + 2) + " 20 " + maquina[k]);
            }
            motores(256);
            camara(61, Y + 1.4, 20, 12, 8, 5);
        });
        servidor("empieza dormido", 2, () -> {
            try (Transaction q = Transaction.openOuter()) {
                if (ItemStorage.SIDED.find(tierra(), new BlockPos(58, Y + 2, 20), Direction.UP).insert(ItemVariant.of(Items.AMETHYST_SHARD), 64, q) != 64) mal("no entra la amatista en el desplegador");
                q.commit();
            }
            deposito(58, 20, pila("astralplus_traje:dormant_vibranium_ingot", null));
            t0[0] = tierra().getGameTime();
            cadena = true;
        });
        paso("vueltas", 330, () -> { });
        foto(n.get(0));
        servidor("mide", 2, () -> {
            int donde = donde();
            ItemStack s = donde < 0 ? ItemStack.EMPTY : deposito(donde, 20, null);
            int pasos = s.hasTag() ? s.getTag().getCompound("SequencedAssembly").getInt("Step") : 0;
            long van = tierra().getGameTime() - t0[0], falta = s.hasTag() ? s.getTag().getLong("astralplus_explota") - tierra().getGameTime() : -1;
            comprueba("las tres máquinas trabajan por turnos (" + pasos + " pasos en " + van + " ticks: 100 vueltas serían " + (pasos == 0 ? "?" : 300 * van / pasos / 20) + " s sin contar el transporte)", pasos >= 6 && es(s, "unstable_vibranium_ingot"), s + " " + s.getTag());
            comprueba("los 10 minutos cuentan desde la primera amatista", falta > 12000 - van - 5 && falta < 12000 - van + 120, falta);
            cadena = false;
            for (int k = 0; k < 3; k++) manda("setblock " + (58 + 3 * k) + " " + Y + " 20 air");
            quitaMobs(40, 80, 0, 40);
            for (int k = 0; k < 3; k++) manda("setblock " + (58 + 3 * k) + " " + Y + " 20 create:depot");
        });
        servidor("las dos últimas vueltas", 2, () -> {
            deposito(58, 20, pila("astralplus_traje:unstable_vibranium_ingot", "{SequencedAssembly:{id:\"astralplus_traje:vibranium_ingot\",Step:294,Progress:.98f},astralplus_explota:" + (tierra().getGameTime() + 5000) + "L}"));
            cadena = true;
        });
        paso("trabaja", 30, () -> { });
        foto(n.get(1));
        paso("termina", 250, () -> { });
        servidor("mira el Vibranium", 5, () -> {
            cadena = false;
            int donde = donde();
            ItemStack s = donde < 0 ? ItemStack.EMPTY : deposito(donde, 20, null);
            comprueba("con el cubo 100 despierta en el surtidor", donde == 64 && es(s, "vibranium_ingot") && !s.hasTag(), donde + " " + s + " " + s.getTag());
            for (int k = 0; k < 3; k++) for (int y = 0; y < 3; y++) for (int z = 19; z < 21; z++) manda("setblock " + (58 + 3 * k) + " " + (Y + y) + " " + z + " air");
        });
        servidor("la placa", 1, () -> {
            quitaMobs(40, 80, 0, 40);
            camara(62, Y + 2, 20, 12, 12, 13);
            v[0] = vaca(58.5, 20);
            v[1] = vaca(70, 20);
        });
        paso("carga", 40, () -> { });
        servidor("estalla la placa", 9, () -> suelta(pila("astralplus_traje:vibranium_plate", "{astralplus_nuevo:1b}"), 62.5, 20));
        foto(n.get(2));
        servidor("mira la placa", 30, () -> {
            comprueba("la placa mata a 4 bloques y no a 7", !v[0].isAlive() && v[1].isAlive(), v[0].isAlive() + " " + v[1].isAlive());
            comprueba("la placa no rompe el suelo", !tierra().getBlockState(new BlockPos(62, Y - 1, 20)).isAir(), "");
        });
        servidor("el inestable", 1, () -> {
            quitaMobs(40, 80, 0, 40);
            camara(60, Y + 3, 110, 12, 28, 30);
            v[0] = vaca(68.5, 110);
            v[1] = vaca(74, 110);
        });
        paso("carga", 60, () -> { });
        servidor("explota", 14, () -> suelta(pila("astralplus_traje:unstable_vibranium_ingot", "{astralplus_explota:" + (tierra().getGameTime() + 5) + "L}"), 60, 110));
        foto(n.get(3));
        paso("se va el humo", 100, () -> { });
        foto(n.get(4));
        servidor("mira el cráter", 3, () -> {
            comprueba("la explosión mata a 8 bloques y no a 14", !v[0].isAlive() && v[1].isAlive(), v[0].isAlive() + " " + v[1].isAlive());
            comprueba("rompe el suelo a 8 bloques y no a 12", tierra().getBlockState(new BlockPos(52, Y - 1, 110)).isAir() && !tierra().getBlockState(new BlockPos(47, Y - 1, 110)).isAir(), "");
            comprueba("la piedra base aguanta", !tierra().getBlockState(new BlockPos(60, Y - 4, 110)).isAir(), "");
            quitaMobs(40, 80, 90, 130);
        });
    }
    void quitaMobs(int x0, int x1, int z0, int z1) { tierra().getEntitiesOfClass(Entity.class, new AABB(x0, Y - 5, z0, x1, Y + 30, z1), e -> !(e instanceof Player)).forEach(Entity::discard); }

    void mob(String id, double alto, String n) {
        servidor("mob " + id, 45, () -> {
            var tipo = Registry.ENTITY_TYPE.getOptional(new ResourceLocation(id)).orElseThrow(() -> new IllegalArgumentException("no existe " + id));
            quitaMobs();
            double h = tipo.getHeight(), cabe = alto > 0 ? alto : 1.6 * Math.max(h, tipo.getWidth());
            manda("summon " + id + " 0.5 " + Y + " 60.5 {NoAI:1b,Silent:1b,PersistenceRequired:1b,Invulnerable:1b,NoGravity:1b,Rotation:[-32f,0f]}");
            camara(.5, Y + cabe * .4, 60.5, 0, 6, cabe); // un poco de suelo debajo y sitio encima para cuernos y lanzas
        });
        foto(n);
        servidor("quita el mob", 3, this::quitaMobs);
    }
    void quitaMobs() { tierra().getEntitiesOfClass(Entity.class, new AABB(-40, Y - 5, 40, 40, Y + 30, 90), e -> !(e instanceof Player)).forEach(Entity::discard); }

    // --- hojas ---

    static class Hoja extends Screen {
        Hoja() { super(new TextComponent("")); }
        void icono(ItemStack s, int x, int y, float k) {
            PoseStack m = RenderSystem.getModelViewStack();
            m.pushPose();
            m.translate(x, y, 0);
            m.scale(k, k, 1);
            RenderSystem.applyModelViewMatrix();
            minecraft.getItemRenderer().renderAndDecorateItem(s, 0, 0);
            m.popPose();
            RenderSystem.applyModelViewMatrix();
        }
        @Override public boolean isPauseScreen() { return false; }
    }

    static class Icono extends Hoja {
        final ItemStack s;
        Icono(ItemStack s) { this.s = s; }
        @Override public void render(PoseStack p, int mx, int my, float f) {
            int m = width / 2, k = m / 20;
            GuiComponent.fill(p, 0, 0, m, height, 0xFF000000);
            GuiComponent.fill(p, m, 0, width, height, 0xFFFFFFFF);
            for (int x : new int[] {0, m}) icono(s, x + (m - 16 * k) / 2, (height - 16 * k) / 2, k);
        }
    }

    /** Los materiales de un crafteo, más los ensambladores y las tapas que gasta. */
    static class Lista extends Hoja {
        final Map<String, Integer> n = new LinkedHashMap<>();
        final Map<String, ItemStack> pilas = new HashMap<>();
        Lista(List<Casilla> casillas) {
            for (Casilla q : casillas) if (q.objeto != null) { n.merge(q.objeto + q.nbt, 1, Integer::sum); pilas.putIfAbsent(q.objeto + q.nbt, pila(q.objeto, q.nbt)); }
            bloque("create:mechanical_crafter", casillas.size());
            bloque("create:crafter_slot_cover", (int) casillas.stream().filter(q -> q.objeto == null).count());
        }
        void bloque(String id, int k) { if (k > 0) { n.put(id, k); pilas.put(id, pila(id, null)); } }
        @Override public void render(PoseStack p, int mx, int my, float f) {
            GuiComponent.fill(p, 0, 0, width, height, 0xFF2F2F2F);
            int y = 6;
            for (var e : n.entrySet()) {
                ItemStack s = pilas.get(e.getKey());
                icono(s, 6, y, 1);
                minecraft.font.drawShadow(p, e.getValue() + " x " + s.getHoverName().getString(), 28, y + 4, 0xFFFFFF);
                y += 20;
            }
        }
    }
}

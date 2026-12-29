package astralplus.traje.cliente;

import astralplus.traje.PiezaTraje;
import astralplus.traje.TrajeMod;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import java.io.IOException;
import java.io.InputStream;
import java.lang.reflect.Field;
import java.lang.reflect.Modifier;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Collection;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import java.util.function.Predicate;
import java.util.stream.Stream;
import net.fabricmc.loader.api.entrypoint.PreLaunchEntrypoint;
import net.minecraft.SharedConstants;
import net.minecraft.client.Minecraft;
import net.minecraft.client.Timer;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.client.model.PlayerModel;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.model.geom.builders.CubeDeformation;
import net.minecraft.client.model.geom.builders.LayerDefinition;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.Bootstrap;
import net.minecraft.server.packs.PackResources;
import net.minecraft.server.packs.resources.Resource;
import net.minecraft.server.packs.resources.ResourceManager;
import net.minecraft.server.packs.resources.SimpleResource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.decoration.ArmorStand;
import net.minecraft.world.item.ItemStack;
import software.bernie.geckolib3.file.GeoModelLoader;
import software.bernie.geckolib3.geo.render.built.GeoModel;
import software.bernie.geckolib3.resource.GeckoLibCache;

/** Banco de pruebas del traje: arranca Fabric, viste a un jugador de mentira y anota cada vértice, sin abrir el juego
 *  (tools/traje/banco.py). No va en el mod. */
public class Banco implements PreLaunchEntrypoint {
    @Override
    public void onPreLaunch() {
        try {
            Files.writeString(Path.of("banco.json"), corre());
            System.out.println("BANCO listo");
            System.out.flush();
            Runtime.getRuntime().halt(0);
        } catch (Throwable t) {
            t.printStackTrace();
            System.out.println("BANCO falla");
            Runtime.getRuntime().halt(1);
        }
    }

    static String n(double... v) {
        List<String> l = new ArrayList<>();
        for (double x : v) l.add(String.format(Locale.ROOT, "%.5f", x));
        return "[" + String.join(",", l) + "]";
    }

    static void pon(Object quien, Class<?> donde, Class<?> tipo, Object valor) throws Exception {
        for (Field f : donde.getDeclaredFields()) {
            if (f.getType() != tipo || Modifier.isStatic(f.getModifiers()) != (quien == null)) continue;
            f.setAccessible(true);
            if (Modifier.isFinal(f.getModifiers())) {
                sun.misc.Unsafe u = unsafe();
                u.putObject(quien, u.objectFieldOffset(f), valor);
            } else f.set(quien, valor);
            return;
        }
        throw new IllegalStateException("no hay campo " + tipo);
    }

    static sun.misc.Unsafe unsafe() throws Exception {
        Field f = sun.misc.Unsafe.class.getDeclaredField("theUnsafe");
        f.setAccessible(true);
        return (sun.misc.Unsafe) f.get(null);
    }

    static ArmorStand maniqui;

    static String corre() throws Exception {
        SharedConstants.tryDetectVersion();
        Bootstrap.bootStrap();
        new TrajeMod().onInitialize();
        new TrajeCliente().onInitializeClient();

        // Un «juego» vacío: GeckoLib solo le pregunta la hora
        Minecraft juego = (Minecraft) unsafe().allocateInstance(Minecraft.class);
        pon(juego, Minecraft.class, Timer.class, new Timer(20, 0));
        pon(null, Minecraft.class, Minecraft.class, juego);
        software.bernie.geckolib3.GeckoLib.hasInitialized = true; // en el juego lo hace ella al arrancar
        maniqui = (ArmorStand) unsafe().allocateInstance(ArmorStand.class);
        pon(maniqui, Entity.class, UUID.class, UUID.randomUUID());
        GeoModel modelo = new GeoModelLoader().loadModel(new Recursos(), TrajeModelo.MODELO);
        for (Field f : GeckoLibCache.class.getDeclaredFields()) {
            if (!f.getName().equals("geoModels")) continue;
            f.setAccessible(true);
            f.set(GeckoLibCache.getInstance(), new HashMap<>(Map.of(TrajeModelo.MODELO, modelo)));
        }

        StringBuilder s = new StringBuilder("{\"objetos\":{");
        String coma = "";
        for (var e : TrajeMod.PIEZAS.entrySet()) {
            PiezaTraje p = e.getValue();
            s.append(coma).append(String.format(Locale.ROOT, "\"%s\":{\"casilla\":\"%s\",\"armadura\":%d,\"dureza\":%.1f,\"aguante\":%d,\"resiste_fuego\":%b}", e.getKey(), p.getSlot().getName(), p.getDefense(), p.getToughness(), p.getMaxDamage(), p.isFireResistant()));
            coma = ",";
        }
        s.append("},\"posturas\":[");
        coma = "";
        for (String nombre : List.of("quieto", "agachado", "corriendo")) {
            PlayerModel<LivingEntity> j = new PlayerModel<>(LayerDefinition.create(PlayerModel.createMesh(CubeDeformation.NONE, false), 64, 64).bakeRoot(), false);
            if (nombre.equals("agachado")) { // las cifras de HumanoidModel.setupAnim
                j.body.xRot = .5f; j.rightArm.xRot = .4f; j.leftArm.xRot = .4f;
                j.rightLeg.z = j.leftLeg.z = 4; j.rightLeg.y = j.leftLeg.y = 12.2f; j.head.y = 4.2f;
                j.body.y = 3.2f; j.leftArm.y = j.rightArm.y = 5.2f;
            } else if (nombre.equals("corriendo")) {
                j.head.xRot = .3f; j.head.yRot = -.6f; j.body.yRot = .25f;
                j.rightArm.xRot = -1.1f; j.rightArm.zRot = .1f; j.rightArm.yRot = .25f; j.leftArm.xRot = 1.1f; j.leftArm.zRot = -.1f;
                j.rightLeg.xRot = 1.2f; j.leftLeg.xRot = -1.2f; j.leftLeg.yRot = -.05f; j.rightLeg.zRot = .04f;
            }
            Map<String, ModelPart> partes = new LinkedHashMap<>();
            partes.put("head", j.head); partes.put("body", j.body); partes.put("rightArm", j.rightArm);
            partes.put("leftArm", j.leftArm); partes.put("rightLeg", j.rightLeg); partes.put("leftLeg", j.leftLeg);
            s.append(coma).append("{\"nombre\":\"").append(nombre).append("\",\"partes\":{");
            String c = "";
            for (var e : partes.entrySet()) {
                ModelPart p = e.getValue();
                s.append(c).append('"').append(e.getKey()).append("\":").append(n(p.x, p.y, p.z, p.xRot, p.yRot, p.zRot));
                c = ",";
            }
            s.append("},\"dibujo\":{");
            c = "";
            for (PiezaTraje p : TrajeMod.PIEZAS.values()) {
                Papel papel = new Papel();
                dibuja(p, j, papel);
                if (papel.hojas.size() != 2) throw new IllegalStateException("capas: " + papel.hojas.keySet());
                s.append(c).append('"').append(p.getSlot().getName()).append("\":{");
                s.append(papel.json()).append("}");
                c = ",";
            }
            s.append("}}");
            coma = ",";
        }
        s.append("],\"brazos\":{");
        coma = "";
        PlayerModel<LivingEntity> j = new PlayerModel<>(LayerDefinition.create(PlayerModel.createMesh(CubeDeformation.NONE, false), 64, 64).bakeRoot(), false);
        for (boolean derecho : new boolean[] {true, false}) {
            Papel papel = new Papel();
            TrajeRenderer.brazo(new PoseStack(), papel, new ItemStack(TrajeMod.PIEZAS.get("vibranium_chestplate")), maniqui, 0, j, derecho);
            s.append(coma).append(derecho ? "\"derecho\":{" : "\"izquierdo\":{").append(papel.json()).append("}");
            coma = ",";
        }
        Class.forName(net.minecraft.client.renderer.entity.player.PlayerRenderer.class.getName()); // para que quede escrito con los cambios de todos los mods
        return s.append("}}").toString();
    }

    @SuppressWarnings("unchecked")
    static void dibuja(PiezaTraje p, HumanoidModel<?> j, Papel papel) {
        // El mismo dibujante que se registra para el juego. Los datos para animaciones (hora, vida…) piden un mundo y no se usan.
        var r = software.bernie.geckolib3.renderers.geo.GeoArmorRenderer.getRenderer(PiezaTraje.class);
        r.setModel(new TrajeModelo() {
            @Override
            public void setMolangQueries(software.bernie.geckolib3.core.IAnimatable a, double t) {
            }
        });
        r.render(new PoseStack(), papel, new ItemStack(p), maniqui, p.getSlot(), 0, (HumanoidModel<LivingEntity>) j);
    }

    static class Papel implements MultiBufferSource {
        final Map<RenderType, Hoja> hojas = new LinkedHashMap<>();

        @Override
        public VertexConsumer getBuffer(RenderType t) {
            return hojas.computeIfAbsent(t, k -> new Hoja());
        }

        String json() {
            List<String> l = new ArrayList<>();
            hojas.forEach((t, h) -> l.add((t.toString().contains("brillo") ? "\"brillo\":[" : "\"base\":[") + String.join(",", h.v) + "]"));
            return String.join(",", l);
        }
    }

    /** Cada vértice: x, y, z, u, v, luz. */
    static class Hoja implements VertexConsumer {
        final List<String> v = new ArrayList<>();
        double x, y, z;
        float u, w;
        int luz;

        @Override public VertexConsumer vertex(double a, double b, double c) { x = a; y = b; z = c; return this; }
        @Override public VertexConsumer color(int r, int g, int b, int a) { return this; }
        @Override public VertexConsumer uv(float a, float b) { u = a; w = b; return this; }
        @Override public VertexConsumer overlayCoords(int a, int b) { return this; }
        @Override public VertexConsumer uv2(int a, int b) { luz = a | b << 16; return this; }
        @Override public VertexConsumer normal(float a, float b, float c) { return this; }
        @Override public void endVertex() { v.add(n(x, y, z, u, w, luz)); }
        @Override public void defaultColor(int r, int g, int b, int a) { }
        @Override public void unsetDefaultColor() { }
    }

    static class Recursos implements ResourceManager {
        @Override public Set<String> getNamespaces() { return Set.of(TrajeMod.ID); }
        @Override public boolean hasResource(ResourceLocation r) { return true; }
        @Override public List<Resource> getResources(ResourceLocation r) throws IOException { return List.of(getResource(r)); }
        @Override public Collection<ResourceLocation> listResources(String a, Predicate<String> b) { return List.of(); }
        @Override public Stream<PackResources> listPacks() { return Stream.empty(); }

        @Override
        public Resource getResource(ResourceLocation r) throws IOException {
            InputStream i = Banco.class.getResourceAsStream("/assets/" + r.getNamespace() + "/" + r.getPath());
            if (i == null) throw new IOException("falta " + r);
            return new SimpleResource("banco", r, i, null);
        }
    }
}

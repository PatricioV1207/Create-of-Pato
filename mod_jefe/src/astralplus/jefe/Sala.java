package astralplus.jefe;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import java.io.IOException;
import java.io.InputStreamReader;
import java.io.Reader;
import java.nio.charset.StandardCharsets;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.network.chat.TranslatableComponent;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.Mirror;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.structure.templatesystem.StructurePlaceSettings;
import net.minecraft.world.level.levelgen.structure.templatesystem.StructureTemplate;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

/** El palacio del guardián: varias piezas (tools/jefe/sala.py) que se colocan juntas. */
public final class Sala {
    /** Lo más lejos que hay piedra sellada desde el trono, en cualquier dirección. */
    private static final int LEJOS = 28;

    private Sala() {
    }

    /** Lo construye con el pie de la escalera en «pie» y la puerta en la dirección a la que mira quien lo pide. */
    static void construye(ServerLevel w, BlockPos pie, Direction mira) {
        Rotation g = switch (mira) {
            case EAST -> Rotation.CLOCKWISE_90;
            case SOUTH -> Rotation.CLOCKWISE_180;
            case WEST -> Rotation.COUNTERCLOCKWISE_90;
            default -> Rotation.NONE;
        };
        JsonObject d = datos();
        BlockPos o = pie.subtract(gira(punto(d.getAsJsonArray("entrada"), 0), g));
        for (JsonElement e : d.getAsJsonArray("piezas")) {
            JsonArray a = e.getAsJsonArray();
            StructureTemplate t = w.getStructureManager().getOrCreate(JefeMod.id(a.get(0).getAsString()));
            BlockPos p = o.offset(gira(punto(a, 1), g));
            t.placeInWorld(w, p, p, new StructurePlaceSettings().setRotation(g), w.getRandom(), 2);
        }
    }

    /** Ha muerto el guardián: se deshacen las puertas del tesoro y su piedra pasa a ser normal. */
    static void abre(ServerLevel w, Vec3 trono) {
        BlockPos c = new BlockPos(trono);
        boolean habia = false;
        for (BlockPos p : BlockPos.betweenClosed(c.offset(-LEJOS, -8, -LEJOS), c.offset(LEJOS, 12, LEJOS))) {
            BlockState e = w.getBlockState(p);
            if (e.is(JefeMod.SELLO)) {
                habia = true;
                w.setBlock(p, Blocks.AIR.defaultBlockState(), 3);
                w.sendParticles(Guardian.MORADO, p.getX() + .5, p.getY() + .5, p.getZ() + .5, 8, .3, .3, .3, .02);
                w.playSound(null, p, SoundEvents.AMETHYST_BLOCK_BREAK, SoundSource.BLOCKS, 1, .6f);
            } else if (e.is(JefeMod.SELLADA)) {
                w.setBlock(p, Blocks.POLISHED_BLACKSTONE_BRICKS.defaultBlockState(), 2);
            }
        }
        if (!habia) return;
        for (Player p : w.getEntitiesOfClass(Player.class, new AABB(trono, trono).inflate(96))) {
            p.displayClientMessage(new TranslatableComponent("message.astralplus_jefe.unsealed"), false);
        }
    }

    private static BlockPos gira(BlockPos p, Rotation g) {
        return StructureTemplate.transform(p, Mirror.NONE, g, BlockPos.ZERO);
    }

    private static BlockPos punto(JsonArray a, int i) {
        return new BlockPos(a.get(i).getAsInt(), a.get(i + 1).getAsInt(), a.get(i + 2).getAsInt());
    }

    private static JsonObject datos() {
        try (Reader r = new InputStreamReader(Sala.class.getResourceAsStream("/astralplus_jefe_sala.json"), StandardCharsets.UTF_8)) {
            return JsonParser.parseReader(r).getAsJsonObject();
        } catch (IOException e) {
            throw new IllegalStateException(e);
        }
    }
}

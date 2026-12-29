package astralplus.refineria;

import java.util.ArrayList;
import java.util.List;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;

/**
 * El plano del Tambor: qué pieza va en cada sitio, visto desde el pupitre.
 * x es el largo (0 a 9, de izquierda a derecha), y el alto y z el fondo, con el frente en z = 2.
 */
final class Estructura {
    // P = base_plate
    // D = port
    // C = control_desk
    // S = support
    // T = tank
    // K = core_chamber
    // M = drum_section
    // F = end_cap
    private static final String[][] PLANO = {
            {"P", "0 0 0,1 0 0,2 0 0,3 0 0,4 0 0,5 0 0,6 0 0,7 0 0,8 0 0,9 0 0,0 0 1,1 0 1,2 0 1,3 0 1,4 0 1,5 0 1,6 0 1,7 0 1,8 0 1,9 0 1,0 0 2,1 0 2,2 0 2,9 0 2"},
            {"D", "3 0 2,5 0 2,7 0 2"},
            {"C", "0 1 2"},
            {"S", "1 1 1"},
            {"T", "3 1 1,5 1 1,7 1 1"},
            {"K", "1 2 0"},
            {"M", "3 2 0,5 2 0,7 2 0"},
            {"F", "0 2 0,9 2 0"}};

    record Sitio(Block pieza, int x, int y, int z) { }

    static final List<Sitio> SITIOS = new ArrayList<>();

    static {
        for (String[] f : PLANO) for (String s : f[1].split(",")) {
            String[] n = s.split(" ");
            SITIOS.add(new Sitio(pieza(f[0]), Integer.parseInt(n[0]), Integer.parseInt(n[1]), Integer.parseInt(n[2])));
        }
    }

    private Estructura() {
    }

    private static Block pieza(String k) {
        return switch (k) {
            case "P" -> RefineriaMod.PLACA;
            case "D" -> RefineriaMod.DUCTO;
            case "C" -> RefineriaMod.PUPITRE;
            case "S" -> RefineriaMod.SOPORTE;
            case "T" -> RefineriaMod.DEPOSITO;
            case "K" -> RefineriaMod.CAMARA;
            case "M" -> RefineriaMod.TRAMO;
            case "F" -> RefineriaMod.TAPA;
            default -> throw new IllegalStateException(k);
        };
    }

    /** El bloque del mundo que está en (x, y, z) del plano. pupitre: dónde está el pupitre, que va en (0, 1, 2). */
    static BlockPos lugar(BlockPos pupitre, Direction frente, int x, int y, int z) {
        return Pieza.mueve(pupitre, frente, x, y - 1, z - 2);
    }

    static List<BlockPos> celdas(Sitio s, BlockPos pupitre, Direction frente) {
        List<BlockPos> l = new ArrayList<>();
        if (!(s.pieza instanceof Pieza q)) return List.of(lugar(pupitre, frente, s.x, s.y, s.z));
        for (int k = 0; k < q.fondo; k++) for (int j = 0; j < q.alto; j++) for (int i = 0; i < q.largo; i++) l.add(lugar(pupitre, frente, s.x + i, s.y + j, s.z + k));
        return l;
    }

    /** Las piezas que faltan, en el orden en que conviene ponerlas. Vacía: la máquina está completa. */
    static List<Sitio> faltan(Level m, BlockPos pupitre, Direction frente) {
        List<Sitio> l = new ArrayList<>();
        for (Sitio s : SITIOS) if (!esta(m, s, pupitre, frente)) l.add(s);
        return l;
    }

    private static boolean esta(Level m, Sitio s, BlockPos pupitre, Direction frente) {
        BlockPos una = null;
        for (BlockPos p : celdas(s, pupitre, frente)) {
            if (!m.isLoaded(p)) return false;
            BlockState b = m.getBlockState(p);
            if (!b.is(s.pieza)) return false;
            if (!(s.pieza instanceof Pieza q)) continue;
            BlockPos o = q.origen(p, b); // todas las celdas tienen que ser de la misma pieza, y no trozos de dos
            if (una == null) una = o;
            else if (!una.equals(o)) return false;
            // El ducto y las tapas miran a un lado concreto. Las demás son iguales por delante y por detrás.
            Direction mira = b.getValue(Pieza.FRENTE);
            if (q == RefineriaMod.DUCTO && mira != frente || q == RefineriaMod.TAPA && mira != (s.x == 0 ? frente.getOpposite() : frente)) return false;
        }
        return true;
    }

    /** El depósito i: 0 silicio, 1 itrio, 2 Vibranium. Null si ya no está. */
    static DepositoEntidad deposito(Level m, BlockPos pupitre, Direction frente, int i) {
        BlockPos p = lugar(pupitre, frente, 3 + 2 * i, 1, 1);
        BlockState s = m.isLoaded(p) ? m.getBlockState(p) : null;
        return s != null && s.getBlock() instanceof Deposito d ? d.entidad(m, p, s) : null;
    }

    static CamaraEntidad camara(Level m, BlockPos pupitre, Direction frente) {
        BlockPos p = lugar(pupitre, frente, 1, 2, 0);
        BlockState s = m.isLoaded(p) ? m.getBlockState(p) : null;
        return s != null && s.getBlock() instanceof Camara c ? c.entidad(m, p, s) : null;
    }
}

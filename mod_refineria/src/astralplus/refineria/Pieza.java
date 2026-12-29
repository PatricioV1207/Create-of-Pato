package astralplus.refineria;

import java.util.ArrayList;
import java.util.List;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.HorizontalDirectionalBlock;
import net.minecraft.world.level.block.RenderShape;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.DirectionProperty;
import net.minecraft.world.level.block.state.properties.IntegerProperty;
import net.minecraft.world.level.material.Material;
import net.minecraft.world.level.material.PushReaction;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * Una pieza que ocupa varias celdas, como una puerta: se coloca y se rompe entera.
 * Dentro de la pieza, x es el largo, y el alto y z el fondo, con el frente hacia +z. Mirando al sur no está girada.
 */
public class Pieza extends Block {
    public static final DirectionProperty FRENTE = HorizontalDirectionalBlock.FACING;
    private static IntegerProperty enCurso; // el constructor de Block pide las propiedades antes de que existan los campos
    public final int largo, alto, fondo;
    public final IntegerProperty parte;
    private final VoxelShape[][] formas, contornos;
    /** Las que llevan encima un módulo del tambor, que se centra solo sobre ellas. */
    boolean sostiene;

    /** cajas: con lo que se choca. contorno: lo que se señala con la mira, más simple para que sus líneas no tapen el dibujo. */
    protected Pieza(int largo, int alto, int fondo, List<AABB> cajas, List<AABB> contorno) {
        this(largo, alto, fondo, enCurso = IntegerProperty.create("part", 0, largo * alto * fondo - 1), cajas, contorno);
    }

    private Pieza(int largo, int alto, int fondo, IntegerProperty parte, List<AABB> cajas, List<AABB> contorno) {
        super(metal().noOcclusion()
                .isSuffocating((s, m, p) -> false).isViewBlocking((s, m, p) -> false).isValidSpawn((s, m, p, t) -> false));
        this.largo = largo;
        this.alto = alto;
        this.fondo = fondo;
        this.parte = parte;
        formas = new VoxelShape[4][largo * alto * fondo];
        contornos = new VoxelShape[4][largo * alto * fondo];
        for (int g = 0; g < 4; g++) for (int n = 0; n < formas[g].length; n++) {
            formas[g][n] = recorta(cajas, n, g);
            contornos[g][n] = recorta(contorno, n, g);
        }
        registerDefaultState(defaultBlockState().setValue(FRENTE, Direction.SOUTH).setValue(parte, 0));
    }

    static Properties metal() {
        return Properties.of(Material.METAL).strength(5, 12).sound(SoundType.NETHERITE_BLOCK);
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> b) {
        b.add(FRENTE, enCurso);
    }

    // ---------- Formas ----------

    /** Cilindro de 8 lados hecho de tiras. tumbado: el eje es x y (a, b) son alto y fondo; si no, el eje es y y son largo y fondo. */
    static List<AABB> ocho(boolean tumbado, double a, double b, double r, double desde, double hasta, int pasos) {
        List<AABB> s = new ArrayList<>();
        double m = r * Math.tan(Math.PI / 8);
        double salto = (r - m) / pasos;
        for (int i = 0; i <= pasos; i++) {
            double fuera = m + salto * i, dentro = i == 0 ? r : r - salto * (i - .5); // la tira i llega hasta «fuera» en z y hasta «dentro» en el otro eje
            s.add(tumbado ? new AABB(desde, a - dentro, b - fuera, hasta, a + dentro, b + fuera)
                    : new AABB(a - dentro, desde, b - fuera, a + dentro, hasta, b + fuera));
        }
        return s;
    }

    /** El trozo de la pieza que cae en una celda. Lo que sobresale de la pieza entera se queda con la celda del borde. */
    private VoxelShape recorta(List<AABB> cajas, int n, int giro) {
        int x = n % largo, y = n / largo % alto, z = n / largo / alto;
        VoxelShape f = Shapes.empty();
        for (AABB c : cajas) {
            double x0 = Math.max(c.minX, x == 0 ? -9 : x), x1 = Math.min(c.maxX, x == largo - 1 ? 99 : x + 1);
            double y0 = Math.max(c.minY, y == 0 ? -9 : y), y1 = Math.min(c.maxY, y == alto - 1 ? 99 : y + 1);
            double z0 = Math.max(c.minZ, z == 0 ? -9 : z), z1 = Math.min(c.maxZ, z == fondo - 1 ? 99 : z + 1);
            if (x1 - x0 < 1e-4 || y1 - y0 < 1e-4 || z1 - z0 < 1e-4) continue;
            double a0 = x0 - x, a1 = x1 - x, b0 = z0 - z, b1 = z1 - z;
            for (int i = 0; i < giro; i++) { // un cuarto de vuelta: (x, z) pasa a (1 - z, x)
                double v0 = 1 - b1, v1 = 1 - b0;
                b0 = a0;
                b1 = a1;
                a0 = v0;
                a1 = v1;
            }
            f = Shapes.or(f, Shapes.create(a0, y0 - y, b0, a1, y1 - y, b1));
        }
        return f.optimize();
    }

    @Override
    public VoxelShape getShape(BlockState s, BlockGetter m, BlockPos p, CollisionContext c) {
        return contornos[s.getValue(FRENTE).get2DDataValue()][s.getValue(parte)];
    }

    @Override
    public VoxelShape getCollisionShape(BlockState s, BlockGetter m, BlockPos p, CollisionContext c) {
        return formas[s.getValue(FRENTE).get2DDataValue()][s.getValue(parte)];
    }

    // Una pieza grande se dibuja con la luz de una sola celda. Si se hiciera sombra a sí misma, saldría apagada.

    @Override
    public boolean propagatesSkylightDown(BlockState s, BlockGetter m, BlockPos p) {
        return true;
    }

    @Override
    public int getLightBlock(BlockState s, BlockGetter m, BlockPos p) {
        return 0;
    }

    @Override
    public float getShadeBrightness(BlockState s, BlockGetter m, BlockPos p) {
        return 1;
    }

    @Override
    public RenderShape getRenderShape(BlockState s) {
        return RenderShape.MODEL;
    }

    @Override
    public PushReaction getPistonPushReaction(BlockState s) {
        return PushReaction.BLOCK;
    }

    // ---------- Dónde está cada celda ----------

    static BlockPos mueve(BlockPos p, Direction frente, int x, int y, int z) {
        for (int i = 0; i < frente.get2DDataValue(); i++) {
            int v = -z;
            z = x;
            x = v;
        }
        return p.offset(x, y, z);
    }

    int numero(int x, int y, int z) {
        return x + largo * (y + alto * z);
    }

    /** La celda (0, 0, 0) de la pieza a la que pertenece este bloque. */
    BlockPos origen(BlockPos p, BlockState s) {
        int n = s.getValue(parte);
        return mueve(p, s.getValue(FRENTE), -(n % largo), -(n / largo % alto), -(n / largo / alto));
    }

    BlockPos celda(BlockPos origen, Direction frente, int n) {
        return mueve(origen, frente, n % largo, n / largo % alto, n / largo / alto);
    }

    // ---------- Colocar ----------

    @Override
    public BlockState getStateForPlacement(BlockPlaceContext c) {
        Level m = c.getLevel();
        BlockPos p = c.getClickedPos();
        Direction frente = c.getHorizontalDirection().getOpposite();
        int parteAqui = -1;
        Direction cara = c.getClickedFace();
        BlockState abajo = m.getBlockState(p.below()), tocado = m.getBlockState(p.relative(cara.getOpposite()));
        if (alto == 3 && largo == 2 && abajo.getBlock() instanceof Pieza q && q.sostiene) { // encima de su apoyo: queda centrada sobre él
            frente = abajo.getValue(FRENTE);
            parteAqui = numero(abajo.getValue(q.parte) % largo, 0, fondo / 2);
        } else if (tocado.getBlock() instanceof Pieza q && q.alto == alto && q.fondo == fondo && cara.getAxis() == tocado.getValue(FRENTE).getClockWise().getAxis()) { // pegada a la punta de otra: la sigue
            Direction suyo = tocado.getValue(FRENTE);
            boolean derecha = cara == suyo.getCounterClockWise();
            int n = tocado.getValue(q.parte), y = n / q.largo % alto, z = n / q.largo / alto;
            if (largo == 1 && q.largo == 2) { // una tapa: la misma pieza cierra las dos puntas, dándose la vuelta
                frente = derecha ? suyo : suyo.getOpposite();
                parteAqui = numero(0, y, derecha ? z : fondo - 1 - z);
            } else if (largo == 2 && (q.largo == 2 || !derecha)) {
                frente = suyo;
                parteAqui = numero(derecha ? 0 : largo - 1, y, z);
            }
        }
        if (parteAqui < 0) parteAqui = numero(0, 0, fondo / 2);
        BlockState s = defaultBlockState().setValue(FRENTE, frente).setValue(parte, parteAqui);
        BlockPos o = origen(p, s);
        for (int n = 0; n < largo * alto * fondo; n++) {
            BlockPos q = celda(o, frente, n);
            if (m.isOutsideBuildHeight(q) || !m.getWorldBorder().isWithinBounds(q) || !m.getBlockState(q).canBeReplaced(c)
                    || !m.isUnobstructed(s.setValue(parte, n), q, c.getPlayer() == null ? CollisionContext.empty() : CollisionContext.of(c.getPlayer()))) return null;
        }
        return s;
    }

    @Override
    public void setPlacedBy(Level m, BlockPos p, BlockState s, LivingEntity quien, ItemStack objeto) {
        BlockPos o = origen(p, s);
        for (int n = 0; n < largo * alto * fondo; n++)
            if (n != s.getValue(parte)) m.setBlock(celda(o, s.getValue(FRENTE), n), s.setValue(parte, n), 3);
    }

    // ---------- Romper ----------

    /** Al quitar una celda, por lo que sea, se van las demás sin soltar nada: el objeto lo suelta solo la que se rompió. */
    @Override
    public void onRemove(BlockState s, Level m, BlockPos p, BlockState nuevo, boolean movido) {
        super.onRemove(s, m, p, nuevo, movido);
        if (nuevo.is(this)) return;
        BlockPos o = origen(p, s);
        for (int n = 0; n < largo * alto * fondo; n++) {
            BlockPos q = celda(o, s.getValue(FRENTE), n);
            if (m.getBlockState(q) == s.setValue(parte, n)) m.setBlock(q, Blocks.AIR.defaultBlockState(), 3);
        }
    }
}

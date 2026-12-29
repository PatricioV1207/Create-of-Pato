package astralplus.refineria;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.Containers;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.EntityBlock;
import net.minecraft.world.level.block.HorizontalDirectionalBlock;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.entity.BlockEntityTicker;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.IntegerProperty;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

/** El pupitre de control: un bloque con la pantalla inclinada hacia quien lo coloca. */
public class Pupitre extends HorizontalDirectionalBlock implements EntityBlock {
    /** La mejora que se ve metida en la ranura: 0, ninguna. */
    public static final IntegerProperty TARJETA = IntegerProperty.create("card", 0, 3);
    private static final VoxelShape[] FORMAS = new VoxelShape[4], CONTORNOS = new VoxelShape[4];

    static {
        for (int g = 0; g < 4; g++) {
            FORMAS[g] = escalera(g, 11);
            CONTORNOS[g] = escalera(g, 2);
        }
    }

    public Pupitre() {
        super(Pieza.metal().noOcclusion());
        registerDefaultState(defaultBlockState().setValue(FACING, Direction.SOUTH).setValue(TARJETA, 0));
    }

    /** Frente de 5 píxeles, fondo de 16 y la cuesta entre los dos en escalones. */
    private static VoxelShape escalera(int giro, int pasos) {
        VoxelShape f = Shapes.empty();
        for (int i = 0; i <= pasos; i++) {
            double alto = (5 + 11.0 * i / pasos) / 16, hasta = i == 0 ? 1 : (5 + 11 - 11.0 * (i - .5) / pasos) / 16;
            f = Shapes.or(f, switch (giro) {
                case 0 -> Shapes.box(0, 0, 0, 1, alto, hasta);
                case 1 -> Shapes.box(1 - hasta, 0, 0, 1, alto, 1);
                case 2 -> Shapes.box(0, 0, 1 - hasta, 1, alto, 1);
                default -> Shapes.box(0, 0, 0, hasta, alto, 1);
            });
        }
        return f.optimize();
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> b) {
        b.add(FACING, TARJETA);
    }

    @Override
    public BlockState getStateForPlacement(BlockPlaceContext c) {
        return defaultBlockState().setValue(FACING, c.getHorizontalDirection().getOpposite());
    }

    @Override
    public BlockEntity newBlockEntity(BlockPos p, BlockState s) {
        return new PupitreEntidad(p, s);
    }

    @Override
    @SuppressWarnings("unchecked")
    public <T extends BlockEntity> BlockEntityTicker<T> getTicker(Level m, BlockState s, BlockEntityType<T> t) {
        return m.isClientSide || t != RefineriaMod.PUPITRE_ENTIDAD ? null : (BlockEntityTicker<T>) (BlockEntityTicker<PupitreEntidad>) PupitreEntidad::tick;
    }

    @Override
    public InteractionResult use(BlockState s, Level m, BlockPos p, Player j, InteractionHand mano, BlockHitResult h) {
        if (!m.isClientSide && m.getBlockEntity(p) instanceof PupitreEntidad e) j.openMenu(e);
        return InteractionResult.sidedSuccess(m.isClientSide);
    }

    @Override
    public void onRemove(BlockState s, Level m, BlockPos p, BlockState nuevo, boolean movido) {
        if (!nuevo.is(this) && m.getBlockEntity(p) instanceof PupitreEntidad e) {
            Containers.dropContents(m, p, e);
            CamaraEntidad c = m.isClientSide ? null : Estructura.camara(m, p, s.getValue(FACING));
            if (c != null) c.pon(0, false);
        }
        super.onRemove(s, m, p, nuevo, movido);
    }

    @Override
    public VoxelShape getShape(BlockState s, BlockGetter m, BlockPos p, CollisionContext c) {
        return CONTORNOS[s.getValue(FACING).get2DDataValue()];
    }

    @Override
    public VoxelShape getCollisionShape(BlockState s, BlockGetter m, BlockPos p, CollisionContext c) {
        return FORMAS[s.getValue(FACING).get2DDataValue()];
    }
}

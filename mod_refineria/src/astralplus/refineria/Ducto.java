package astralplus.refineria;

import java.util.List;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.block.EntityBlock;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;

/** La boca de un depósito: va en la base, justo delante y debajo de él. */
public class Ducto extends Pieza implements EntityBlock {
    public Ducto() {
        super(2, 1, 1, List.of(new AABB(0, 0, 0, 2, 1, 1)), List.of(new AABB(0, 0, 0, 2, 1, 1)));
    }

    @Override
    public BlockEntity newBlockEntity(BlockPos p, BlockState s) {
        return s.getValue(parte) == 0 ? new DuctoEntidad(p, s) : null;
    }

    /** El depósito al que sirve este ducto, o null si no hay ninguno en su sitio. */
    public DepositoEntidad deposito(BlockGetter m, BlockPos p, BlockState s) {
        BlockPos q = mueve(origen(p, s), s.getValue(FRENTE), 0, 1, -1);
        BlockState t = m.getBlockState(q);
        return t.getBlock() instanceof Deposito d ? d.entidad(m, q, t) : null;
    }
}

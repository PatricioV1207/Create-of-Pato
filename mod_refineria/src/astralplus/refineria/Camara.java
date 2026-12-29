package astralplus.refineria;

import java.util.List;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.block.EntityBlock;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;

/** La cámara del núcleo: mide lo mismo que un tramo y guarda el cristal que separa el mineral. */
public class Camara extends Pieza implements EntityBlock {
    public Camara(List<AABB> cajas, List<AABB> contorno) {
        super(2, 3, 3, cajas, contorno);
    }

    @Override
    public BlockEntity newBlockEntity(BlockPos p, BlockState s) {
        return s.getValue(parte) == numero(0, 1, 1) ? new CamaraEntidad(p, s) : null;
    }

    CamaraEntidad entidad(BlockGetter m, BlockPos p, BlockState s) {
        return m.getBlockEntity(celda(origen(p, s), s.getValue(FRENTE), numero(0, 1, 1))) instanceof CamaraEntidad c ? c : null;
    }
}

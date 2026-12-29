package astralplus.refineria;

import net.minecraft.core.BlockPos;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;

/** Marca dónde dibujar el aro de color. No guarda nada: el líquido es el de su depósito. */
public class DuctoEntidad extends BlockEntity {
    public DuctoEntidad(BlockPos p, BlockState s) {
        super(RefineriaMod.DUCTO_ENTIDAD, p, s);
    }
}

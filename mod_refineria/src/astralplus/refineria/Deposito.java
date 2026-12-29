package astralplus.refineria;

import java.util.List;
import net.fabricmc.fabric.api.transfer.v1.context.ContainerItemContext;
import net.fabricmc.fabric.api.transfer.v1.fluid.FluidStorage;
import net.fabricmc.fabric.api.transfer.v1.fluid.FluidVariant;
import net.fabricmc.fabric.api.transfer.v1.fluid.FluidVariantAttributes;
import net.fabricmc.fabric.api.transfer.v1.storage.Storage;
import net.fabricmc.fabric.api.transfer.v1.storage.StorageUtil;
import net.minecraft.core.BlockPos;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.EntityBlock;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.BlockHitResult;

/** El depósito: guarda un solo líquido, el que le echen, y lo comparten sus dos celdas. */
public class Deposito extends Pieza implements EntityBlock {
    public Deposito(List<AABB> cajas, List<AABB> contorno) {
        super(2, 1, 1, cajas, contorno);
        sostiene = true;
    }

    @Override
    public BlockEntity newBlockEntity(BlockPos p, BlockState s) {
        return s.getValue(parte) == 0 ? new DepositoEntidad(p, s) : null;
    }

    public DepositoEntidad entidad(BlockGetter m, BlockPos p, BlockState s) {
        return m.getBlockEntity(origen(p, s)) instanceof DepositoEntidad d ? d : null;
    }

    /** Con un cubo, o con cualquier objeto que lleve líquido: primero se intenta vaciar en el depósito y, si no, llenarlo. */
    @Override
    public InteractionResult use(BlockState s, Level m, BlockPos p, Player j, InteractionHand mano, BlockHitResult h) {
        ItemStack o = j.getItemInHand(mano);
        ContainerItemContext c = m.isClientSide || j.getAbilities().instabuild ? ContainerItemContext.withInitial(o) : ContainerItemContext.ofPlayerHand(j, mano);
        Storage<FluidVariant> objeto = o.isEmpty() ? null : c.find(FluidStorage.ITEM);
        if (objeto == null) return InteractionResult.PASS;
        if (m.isClientSide) return InteractionResult.SUCCESS;
        DepositoEntidad d = entidad(m, p, s);
        if (d == null) return InteractionResult.CONSUME;
        FluidVariant antes = d.tanque.variant;
        if (StorageUtil.move(objeto, d.tanque, v -> true, Long.MAX_VALUE, null) > 0)
            m.playSound(null, p, FluidVariantAttributes.getEmptySound(d.tanque.variant), SoundSource.BLOCKS, 1, 1);
        else if (StorageUtil.move(d.tanque, objeto, v -> true, Long.MAX_VALUE, null) > 0)
            m.playSound(null, p, FluidVariantAttributes.getFillSound(antes), SoundSource.BLOCKS, 1, 1);
        return InteractionResult.CONSUME;
    }
}

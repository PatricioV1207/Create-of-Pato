package astralplus.refineria;

import net.fabricmc.fabric.api.transfer.v1.fluid.FluidConstants;
import net.fabricmc.fabric.api.transfer.v1.fluid.FluidVariant;
import net.fabricmc.fabric.api.transfer.v1.storage.base.SingleVariantStorage;
import net.minecraft.core.BlockPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.protocol.Packet;
import net.minecraft.network.protocol.game.ClientGamePacketListener;
import net.minecraft.network.protocol.game.ClientboundBlockEntityDataPacket;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;

/** Lo que hay dentro del depósito. Vive en su celda 0, y el cliente recibe cada cambio para dibujarlo tal cual. */
public class DepositoEntidad extends BlockEntity {
    /** 8 cubos por bloque, como el depósito de fluidos de Create. */
    public static final long CAPACIDAD = 16 * FluidConstants.BUCKET;

    public final SingleVariantStorage<FluidVariant> tanque = new SingleVariantStorage<>() {
        @Override
        protected FluidVariant getBlankVariant() {
            return FluidVariant.blank();
        }

        @Override
        protected long getCapacity(FluidVariant v) {
            return CAPACIDAD;
        }

        @Override
        protected void onFinalCommit() {
            setChanged();
            if (level != null && !level.isClientSide) level.sendBlockUpdated(worldPosition, getBlockState(), getBlockState(), 3);
        }
    };
    /** Solo en el cliente: el nivel dibujado, que sube y baja suave hasta el real. -1: todavía no se ha dibujado. */
    float nivel = -1;
    double visto;
    FluidVariant pintado = FluidVariant.blank();

    public DepositoEntidad(BlockPos p, BlockState s) {
        super(RefineriaMod.DEPOSITO_ENTIDAD, p, s);
    }

    @Override
    protected void saveAdditional(CompoundTag n) {
        super.saveAdditional(n);
        n.put("fluid", tanque.variant.toNbt());
        n.putLong("amount", tanque.amount);
    }

    @Override
    public void load(CompoundTag n) {
        super.load(n);
        tanque.variant = FluidVariant.fromNbt(n.getCompound("fluid"));
        tanque.amount = tanque.variant.isBlank() ? 0 : Math.max(0, Math.min(CAPACIDAD, n.getLong("amount")));
        if (tanque.amount == 0) tanque.variant = FluidVariant.blank();
    }

    @Override
    public CompoundTag getUpdateTag() {
        return saveWithoutMetadata();
    }

    @Override
    public Packet<ClientGamePacketListener> getUpdatePacket() {
        return ClientboundBlockEntityDataPacket.create(this);
    }
}

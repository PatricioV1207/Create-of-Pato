package astralplus.refineria;

import net.minecraft.core.BlockPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.protocol.Packet;
import net.minecraft.network.protocol.game.ClientGamePacketListener;
import net.minecraft.network.protocol.game.ClientboundBlockEntityDataPacket;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;

/** Cómo se ve el cristal: el color de la mejora y si la máquina trabaja. Se lo dice el pupitre, así que no se guarda. */
public class CamaraEntidad extends BlockEntity {
    int nivel;
    boolean trabaja;
    /** Solo en el cliente: lo girado hasta ahora. */
    double giro, visto;

    public CamaraEntidad(BlockPos p, BlockState s) {
        super(RefineriaMod.CAMARA_ENTIDAD, p, s);
    }

    void pon(int nivel, boolean trabaja) {
        if (this.nivel == nivel && this.trabaja == trabaja) return;
        this.nivel = nivel;
        this.trabaja = trabaja;
        level.sendBlockUpdated(worldPosition, getBlockState(), getBlockState(), 3);
    }

    @Override
    public void load(CompoundTag n) {
        super.load(n);
        nivel = Math.max(0, Math.min(3, n.getInt("card")));
        trabaja = n.getBoolean("working");
    }

    @Override
    public CompoundTag getUpdateTag() {
        CompoundTag n = new CompoundTag();
        n.putInt("card", nivel);
        n.putBoolean("working", trabaja);
        return n;
    }

    @Override
    public Packet<ClientGamePacketListener> getUpdatePacket() {
        return ClientboundBlockEntityDataPacket.create(this);
    }
}

package astralplus.jefe;

import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.protocol.Packet;
import net.minecraft.network.protocol.game.ClientboundAddEntityPacket;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;

/** El trono: un decorado que se queda donde el guardián despertó por primera vez. Se quita con /kill. */
public class Trono extends Entity {
    public Trono(EntityType<? extends Trono> tipo, Level nivel) {
        super(tipo, nivel);
        noPhysics = true;
        noCulling = true;
    }

    @Override
    public void tick() {
        // quieto
    }

    @Override
    public boolean hurt(DamageSource f, float d) {
        return false;
    }

    @Override
    protected void defineSynchedData() {
    }

    @Override
    protected void readAdditionalSaveData(CompoundTag n) {
    }

    @Override
    protected void addAdditionalSaveData(CompoundTag n) {
    }

    @Override
    public AABB getBoundingBoxForCulling() {
        return getBoundingBox().inflate(4);
    }

    @Override
    public boolean shouldRenderAtSqrDistance(double d) {
        return d < 128 * 128;
    }

    @Override
    public Packet<?> getAddEntityPacket() {
        return new ClientboundAddEntityPacket(this);
    }
}

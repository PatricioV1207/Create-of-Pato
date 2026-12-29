package astralplus.traje.mixin;

import astralplus.traje.Despertar;
import com.simibubi.create.content.kinetics.belt.BeltBlockEntity;
import com.simibubi.create.content.kinetics.belt.BeltHelper;
import com.simibubi.create.content.kinetics.belt.transport.BeltInventory;
import com.simibubi.create.content.kinetics.belt.transport.TransportedItemStack;
import java.util.List;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.entity.BlockEntity;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** Lo que va por una cinta de Create, y lo que la prensa o el surtidor acaban de dejar en ella. */
@Pseudo
@Mixin(value = BeltInventory.class, remap = false)
public abstract class CintaMixin {
    @Shadow
    @Final
    BeltBlockEntity belt;
    @Shadow
    private List<TransportedItemStack> items;
    @Shadow
    List<TransportedItemStack> toInsert;

    @Inject(method = "tick", at = @At("HEAD"))
    private void astralplus_mira(CallbackInfo ci) {
        astralplus_revisa(items);
    }

    @Inject(method = "applyToEachWithin", at = @At("RETURN"))
    private void astralplus_trabajado(CallbackInfo ci) {
        astralplus_revisa(toInsert);
    }

    private void astralplus_revisa(List<TransportedItemStack> l) {
        if (l.isEmpty()) return;
        Level nivel = ((BlockEntity) (Object) belt).getLevel();
        l.removeIf(t -> t.stack.hasTag() && Despertar.revisa(nivel, BeltHelper.getVectorForOffset(belt, t.beltPosition), t.stack));
    }
}

package astralplus.jefe;

import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.TranslatableComponent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.BlockHitResult;

/** Cierra el tesoro del palacio. No se rompe: desaparece cuando muere el guardián ({@link Sala#abre}). Al tocarlo, lo dice. */
public class Sello extends Block {
    public Sello(Properties p) {
        super(p);
    }

    @Override
    public InteractionResult use(BlockState e, Level w, BlockPos p, Player j, InteractionHand m, BlockHitResult r) {
        if (!w.isClientSide) {
            j.displayClientMessage(new TranslatableComponent("message.astralplus_jefe.sealed"), true);
            w.playSound(null, p, SoundEvents.AMETHYST_BLOCK_HIT, SoundSource.BLOCKS, 1, .6f);
        }
        return InteractionResult.sidedSuccess(w.isClientSide);
    }
}

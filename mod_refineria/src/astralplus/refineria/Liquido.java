package astralplus.refineria;

import java.util.Optional;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.Registry;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.item.BucketItem;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.LevelAccessor;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.LiquidBlock;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.material.FlowingFluid;
import net.minecraft.world.level.material.Fluid;
import net.minecraft.world.level.material.FluidState;
import net.minecraft.world.level.material.Material;

/** Un metal líquido: espeso como la lava, pero sin quemar. */
public class Liquido extends FlowingFluid {
    /** Las cuatro caras de un mismo líquido. */
    public static final class Familia {
        public final Liquido quieto = new Liquido(this, true), corriente = new Corriente(this);
        public final LiquidBlock bloque = new LiquidBlock(quieto, BlockBehaviour.Properties.of(Material.WATER).noCollission().strength(100).noDrops()) { };
        public final Item cubo = new BucketItem(quieto, new Item.Properties().craftRemainder(Items.BUCKET).stacksTo(1).tab(CreativeModeTab.TAB_MISC));

        Familia(String nombre) {
            Registry.register(Registry.FLUID, new ResourceLocation(RefineriaMod.ID, nombre), quieto);
            Registry.register(Registry.FLUID, new ResourceLocation(RefineriaMod.ID, "flowing_" + nombre), corriente);
            Registry.register(Registry.BLOCK, new ResourceLocation(RefineriaMod.ID, nombre), bloque);
            Registry.register(Registry.ITEM, new ResourceLocation(RefineriaMod.ID, nombre + "_bucket"), cubo);
        }
    }

    private static final class Corriente extends Liquido {
        Corriente(Familia f) {
            super(f, false);
        }

        @Override
        protected void createFluidStateDefinition(StateDefinition.Builder<Fluid, FluidState> b) {
            super.createFluidStateDefinition(b);
            b.add(LEVEL);
        }
    }

    private final Familia familia;
    private final boolean fuente;

    Liquido(Familia f, boolean fuente) {
        familia = f;
        this.fuente = fuente;
        if (!fuente) registerDefaultState(getStateDefinition().any().setValue(LEVEL, 7).setValue(FALLING, false));
    }

    @Override
    public Fluid getFlowing() {
        return familia.corriente;
    }

    @Override
    public Fluid getSource() {
        return familia.quieto;
    }

    @Override
    public Item getBucket() {
        return familia.cubo;
    }

    @Override
    public boolean isSame(Fluid f) {
        return f == familia.quieto || f == familia.corriente;
    }

    @Override
    public boolean isSource(FluidState s) {
        return fuente;
    }

    @Override
    public int getAmount(FluidState s) {
        return fuente ? 8 : s.getValue(LEVEL);
    }

    @Override
    protected BlockState createLegacyBlock(FluidState s) {
        return familia.bloque.defaultBlockState().setValue(LiquidBlock.LEVEL, getLegacyLevel(s));
    }

    @Override
    protected boolean canConvertToSource() {
        return false;
    }

    @Override
    protected void beforeDestroyingBlock(LevelAccessor m, BlockPos p, BlockState s) {
        Block.dropResources(s, m, p, s.hasBlockEntity() ? m.getBlockEntity(p) : null);
    }

    @Override
    protected boolean canBeReplacedWith(FluidState s, BlockGetter m, BlockPos p, Fluid f, Direction d) {
        return d == Direction.DOWN && !isSame(f);
    }

    @Override
    protected int getSlopeFindDistance(LevelReader m) {
        return 2;
    }

    @Override
    protected int getDropOff(LevelReader m) {
        return 2;
    }

    @Override
    public int getTickDelay(LevelReader m) {
        return 30;
    }

    @Override
    protected float getExplosionResistance() {
        return 100;
    }

    @Override
    public Optional<SoundEvent> getPickupSound() {
        return Optional.of(SoundEvents.BUCKET_FILL_LAVA);
    }
}

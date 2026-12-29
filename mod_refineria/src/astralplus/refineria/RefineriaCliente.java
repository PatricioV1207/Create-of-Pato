package astralplus.refineria;

import net.fabricmc.api.ClientModInitializer;
import net.fabricmc.fabric.api.client.rendereregistry.v1.BlockEntityRendererRegistry;
import net.fabricmc.fabric.api.blockrenderlayer.v1.BlockRenderLayerMap;
import net.fabricmc.fabric.api.client.render.fluid.v1.FluidRenderHandlerRegistry;
import net.fabricmc.fabric.api.client.render.fluid.v1.SimpleFluidRenderHandler;
import net.fabricmc.fabric.api.client.screenhandler.v1.ScreenRegistry;
import net.fabricmc.fabric.api.event.client.ClientSpriteRegistryCallback;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.texture.TextureAtlas;
import net.minecraft.resources.ResourceLocation;

public class RefineriaCliente implements ClientModInitializer {
    @Override
    public void onInitializeClient() {
        BlockRenderLayerMap.INSTANCE.putBlock(RefineriaMod.DEPOSITO, RenderType.cutout()); // tiene ventanas
        BlockRenderLayerMap.INSTANCE.putBlock(RefineriaMod.DUCTO, RenderType.cutout());
        BlockRenderLayerMap.INSTANCE.putBlock(RefineriaMod.CAMARA, RenderType.cutout());
        ScreenRegistry.register(RefineriaMod.MENU, PupitrePantalla::new);
        liquido("molten_refined_silicon", RefineriaMod.SILICIO);
        liquido("molten_dormant_vibranium", RefineriaMod.VIBRANIUM);
        BlockEntityRendererRegistry.INSTANCE.register(RefineriaMod.DUCTO_ENTIDAD, c -> new AroDibujo());
        BlockEntityRendererRegistry.INSTANCE.register(RefineriaMod.CAMARA_ENTIDAD, c -> new NucleoDibujo());
        BlockEntityRendererRegistry.INSTANCE.register(RefineriaMod.DEPOSITO_ENTIDAD, c -> new DepositoDibujo());
    }

    private static void liquido(String n, Liquido.Familia f) {
        ResourceLocation quieto = new ResourceLocation(RefineriaMod.ID, "block/" + n + "_still"), corre = new ResourceLocation(RefineriaMod.ID, "block/" + n + "_flow");
        ClientSpriteRegistryCallback.event(TextureAtlas.LOCATION_BLOCKS).register((a, r) -> {
            r.register(quieto);
            r.register(corre);
        });
        FluidRenderHandlerRegistry.INSTANCE.register(f.quieto, f.corriente, new SimpleFluidRenderHandler(quieto, corre));
    }
}

package astralplus.refineria;

import com.mojang.blaze3d.platform.NativeImage;
import java.io.IOException;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import net.fabricmc.fabric.api.transfer.v1.client.fluid.FluidVariantRendering;
import net.fabricmc.fabric.api.transfer.v1.fluid.FluidVariant;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.texture.TextureAtlasSprite;
import net.minecraft.core.BlockPos;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.level.BlockAndTintGetter;

/** El color de un líquido, para pintar el aro del ducto. */
final class ColorLiquido {
    private static final Map<ResourceLocation, Integer> MEDIAS = new ConcurrentHashMap<>();

    private ColorLiquido() {
    }

    /** El tinte propio del líquido o, si no lleva (como la lava), el color medio de su textura. */
    static int de(FluidVariant v, BlockAndTintGetter m, BlockPos p) {
        int c = FluidVariantRendering.getColor(v, m, p) & 0xFFFFFF;
        TextureAtlasSprite t = FluidVariantRendering.getSprite(v);
        return c != 0xFFFFFF || t == null ? c : MEDIAS.computeIfAbsent(t.getName(), ColorLiquido::media);
    }

    private static int media(ResourceLocation n) {
        try (var r = Minecraft.getInstance().getResourceManager().getResource(new ResourceLocation(n.getNamespace(), "textures/" + n.getPath() + ".png"));
             NativeImage im = NativeImage.read(r.getInputStream())) {
            long a = 0, b = 0, c = 0, k = 0;
            for (int x = 0; x < im.getWidth(); x++) for (int y = 0; y < im.getWidth(); y++) { // el primer fotograma
                int q = im.getPixelRGBA(x, y); // va al revés: alfa, azul, verde, rojo
                if (q >>> 24 == 0) continue;
                a += q & 255;
                b += q >> 8 & 255;
                c += q >> 16 & 255;
                k++;
            }
            return k == 0 ? 0xFFFFFF : (int) (a / k) << 16 | (int) (b / k) << 8 | (int) (c / k);
        } catch (IOException | RuntimeException e) {
            return 0xFFFFFF;
        }
    }
}

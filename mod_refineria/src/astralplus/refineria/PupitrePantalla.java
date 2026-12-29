package astralplus.refineria;

import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.blaze3d.vertex.PoseStack;
import java.util.ArrayList;
import java.util.List;
import net.fabricmc.fabric.api.transfer.v1.client.fluid.FluidVariantRendering;
import net.fabricmc.fabric.api.transfer.v1.fluid.FluidVariant;
import net.minecraft.client.gui.screens.inventory.AbstractContainerScreen;
import net.minecraft.client.renderer.GameRenderer;
import net.minecraft.client.renderer.texture.TextureAtlas;
import net.minecraft.client.renderer.texture.TextureAtlasSprite;
import net.minecraft.core.Registry;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.TranslatableComponent;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.level.block.Block;

/** La pantalla del pupitre: energía, mineral, mejora, avance y los tres depósitos con su líquido de verdad. */
public class PupitrePantalla extends AbstractContainerScreen<PupitreMenu> {
    private static final ResourceLocation FONDO = new ResourceLocation(RefineriaMod.ID, "textures/gui/refinery.png");
    private static final int TEXTO = 0xEADBFF, SUAVE = 0xC3BDD8;
    // Las mismas medidas que tools/refineria/pintar.py
    private static final int[] ENERGIA = {9, 21, 12, 52}, AVANCE = {58, 28, 40, 9};
    private static final int DEPOSITO_X = 107, DEPOSITO_Y = 21, DEPOSITO_ANCHO = 14, DEPOSITO_ALTO = 52, SALTO = 21;

    public PupitrePantalla(PupitreMenu m, Inventory i, Component t) {
        super(m, i, t);
        imageWidth = 176;
        imageHeight = 188;
    }

    private static Component texto(String k, Object... a) {
        return new TranslatableComponent("gui.astralplus_refineria." + k, a);
    }

    static Component falta(Block pieza, int mas) {
        Component n = texto("piece." + Registry.BLOCK.getKey(pieza).getPath());
        return mas > 0 ? texto("missing_more", n, mas) : texto("missing", n);
    }

    @Override
    public void render(PoseStack p, int x, int y, float parcial) {
        renderBackground(p);
        super.render(p, x, y, parcial);
        renderTooltip(p, x, y);
    }

    @Override
    protected void renderBg(PoseStack p, float parcial, int x, int y) {
        dibuja(FONDO);
        blit(p, leftPos, topPos, 0, 0, imageWidth, imageHeight);
        int e = Math.round(ENERGIA[3] * (menu.energia() / (float) PupitreEntidad.CAPACIDAD));
        if (menu.energia() > 0) e = Math.max(1, e);
        blit(p, leftPos + ENERGIA[0], topPos + ENERGIA[1] + ENERGIA[3] - e, 176, ENERGIA[3] - e, ENERGIA[2], e);
        int a = AVANCE[2] * menu.datos.get(1) / Reparto.TOTAL;
        blit(p, leftPos + AVANCE[0], topPos + AVANCE[1], 176, 56 + 12 * menu.nivel(), a, AVANCE[3]);
        for (int i = 0; i < 3; i++) liquido(p, i);
    }

    private static void dibuja(ResourceLocation t) {
        RenderSystem.setShader(GameRenderer::getPositionTexShader);
        RenderSystem.setShaderTexture(0, t);
        RenderSystem.setShaderColor(1, 1, 1, 1);
    }

    private FluidVariant dentro(int i) {
        int n = menu.datos.get(9 + i);
        return n < 0 ? FluidVariant.blank() : FluidVariant.of(Registry.FLUID.byId(n));
    }

    private void liquido(PoseStack p, int i) {
        FluidVariant v = dentro(i);
        int mb = menu.datos.get(6 + i), px = leftPos + DEPOSITO_X + SALTO * i, suelo = topPos + DEPOSITO_Y + DEPOSITO_ALTO;
        TextureAtlasSprite t = v.isBlank() || mb <= 0 ? null : FluidVariantRendering.getSprite(v);
        if (t != null) {
            int alto = Math.max(1, DEPOSITO_ALTO * mb / 16000), c = FluidVariantRendering.getColor(v);
            dibuja(TextureAtlas.LOCATION_BLOCKS);
            RenderSystem.setShaderColor((c >> 16 & 255) / 255f, (c >> 8 & 255) / 255f, (c & 255) / 255f, 1);
            double k = minecraft.getWindow().getGuiScale();
            RenderSystem.enableScissor((int) (px * k), (int) (minecraft.getWindow().getHeight() - suelo * k), (int) (DEPOSITO_ANCHO * k), (int) (alto * k));
            for (int h = 16; h - 16 < alto; h += 16) blit(p, px, suelo - h, 0, 16, 16, t);
            RenderSystem.disableScissor();
        }
        dibuja(FONDO);
        blit(p, px, topPos + DEPOSITO_Y, 192, 0, DEPOSITO_ANCHO, DEPOSITO_ALTO); // las rayas de medir
    }

    @Override
    protected void renderLabels(PoseStack p, int x, int y) {
        font.draw(p, title, 8, 7, TEXTO);
        int estado = menu.datos.get(0), n = menu.nivel();
        Component t;
        if (estado == PupitreEntidad.INCOMPLETA) {
            int cual = menu.datos.get(5), mas = menu.datos.get(4) - 1;
            if (cual < 0 || cual >= Estructura.SITIOS.size()) return;
            t = falta(Estructura.SITIOS.get(cual).pieza(), mas);
        } else if (estado == PupitreEntidad.TRABAJA) {
            int s = (Reparto.TOTAL - menu.datos.get(1) + 20 * Reparto.PASO[n] - 1) / (20 * Reparto.PASO[n]);
            t = texto("state.4", s / 60 + ":" + (s % 60 < 10 ? "0" : "") + s % 60);
        } else t = texto("state." + estado);
        font.draw(p, font.plainSubstrByWidth(t.getString(), 158), 9, 84, estado == PupitreEntidad.TRABAJA ? TEXTO : SUAVE);
    }

    @Override
    protected void renderTooltip(PoseStack p, int x, int y) {
        super.renderTooltip(p, x, y);
        int n = menu.nivel();
        List<Component> l = new ArrayList<>();
        if (isHovering(ENERGIA[0], ENERGIA[1], ENERGIA[2], ENERGIA[3], x, y)) {
            l.add(texto("energy", String.format("%,d", menu.energia()), String.format("%,d", PupitreEntidad.CAPACIDAD)));
            l.add(texto("use", Reparto.ENERGIA[n]));
        }
        for (int i = 0; i < 3; i++) if (isHovering(DEPOSITO_X + SALTO * i, DEPOSITO_Y, DEPOSITO_ANCHO, DEPOSITO_ALTO, x, y)) {
            FluidVariant v = dentro(i);
            int mb = menu.datos.get(6 + i);
            l.add(FluidVariantRendering.getName(v.isBlank() ? FluidVariant.of(PupitreEntidad.liquido(i)) : v));
            l.add(v.isBlank() ? texto("empty") : texto("amount", mb, Math.round(mb * 81 / 1000f)));
        }
        if (hoveredSlot != null && !hoveredSlot.hasItem() && menu.getCarried().isEmpty() && hoveredSlot.index < 2) l.add(texto("slot." + hoveredSlot.index));
        if (!l.isEmpty()) renderComponentTooltip(p, l, x, y);
    }
}

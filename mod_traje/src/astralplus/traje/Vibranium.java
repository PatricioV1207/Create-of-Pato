package astralplus.traje;

import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.item.ArmorMaterial;
import net.minecraft.world.item.crafting.Ingredient;

/** Protege como el Jet Suit (24 de armadura y 16 de dureza): el juego ya limita la armadura, así que la mejora va en Poderes. */
public enum Vibranium implements ArmorMaterial {
    MATERIAL;

    // pies, piernas, pecho y cabeza
    private static final int[] AGUANTE = {13, 15, 16, 11}, ARMADURA = {4, 7, 9, 4};

    @Override
    public int getDurabilityForSlot(EquipmentSlot c) {
        return AGUANTE[c.getIndex()] * 45;
    }

    @Override
    public int getDefenseForSlot(EquipmentSlot c) {
        return ARMADURA[c.getIndex()];
    }

    @Override
    public int getEnchantmentValue() {
        return 15;
    }

    @Override
    public SoundEvent getEquipSound() {
        return SoundEvents.ARMOR_EQUIP_NETHERITE;
    }

    @Override
    public Ingredient getRepairIngredient() {
        return Ingredient.of(TrajeMod.MATERIALES.get("vibranium_ingot"));
    }

    @Override
    public String getName() {
        return "vibranium";
    }

    @Override
    public float getToughness() {
        return 4;
    }

    @Override
    public float getKnockbackResistance() {
        return .125f;
    }
}

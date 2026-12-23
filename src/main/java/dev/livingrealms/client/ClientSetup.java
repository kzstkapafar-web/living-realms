package dev.livingrealms.client;

import dev.livingrealms.LivingRealms;
import dev.livingrealms.Resident;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.client.model.geom.ModelLayers;
import net.minecraft.client.renderer.entity.HumanoidMobRenderer;
import net.minecraft.resources.ResourceLocation;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;

@EventBusSubscriber(modid = LivingRealms.ID, bus = EventBusSubscriber.Bus.MOD, value = Dist.CLIENT)
public class ClientSetup {
    private static final String[] SKINS =
            {"alex", "ari", "efe", "kai", "makena", "noor", "steve", "sunny", "zuri"};

    @SubscribeEvent
    public static void renderers(EntityRenderersEvent.RegisterRenderers event) {
        event.registerEntityRenderer(LivingRealms.SEAT.get(), net.minecraft.client.renderer.entity.NoopRenderer::new);
        event.registerEntityRenderer(LivingRealms.RESIDENT.get(), context ->
                new HumanoidMobRenderer<Resident, HumanoidModel<Resident>>(
                        context, new HumanoidModel<>(context.bakeLayer(ModelLayers.PLAYER)), 0.5f) {
                    @Override
                    public ResourceLocation getTextureLocation(Resident entity) {
                        String skin = SKINS[Math.floorMod(entity.getUUID().hashCode(), SKINS.length)];
                        return ResourceLocation.withDefaultNamespace("textures/entity/player/wide/" + skin + ".png");
                    }
                });
    }
}

package dev.livingrealms;

import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.item.CreativeModeTabs;
import net.minecraft.world.item.Item;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.common.Mod;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.RegisterCommandsEvent;
import net.neoforged.neoforge.event.tick.LevelTickEvent;
import net.neoforged.neoforge.common.DeferredSpawnEggItem;
import net.neoforged.neoforge.event.BuildCreativeModeTabContentsEvent;
import net.neoforged.neoforge.event.entity.EntityAttributeCreationEvent;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredItem;
import net.neoforged.neoforge.registries.DeferredRegister;

@Mod(LivingRealms.ID)
public class LivingRealms {
    public static final String ID = "livingrealms";

    private static final DeferredRegister<EntityType<?>> ENTITIES = DeferredRegister.create(Registries.ENTITY_TYPE, ID);
    private static final DeferredRegister.Items ITEMS = DeferredRegister.createItems(ID);

    public static final DeferredHolder<EntityType<?>, EntityType<Resident>> RESIDENT = ENTITIES.register("resident",
            () -> EntityType.Builder.of(Resident::new, MobCategory.CREATURE).sized(0.6f, 1.95f).build("resident"));
    public static final DeferredItem<Item> EGG = ITEMS.register("resident_spawn_egg",
            () -> new DeferredSpawnEggItem(RESIDENT, 0x6b4a2f, 0xd9b38c, new Item.Properties()));

    private static int build(CommandSourceStack source, Blueprint.Kind kind) {
        Blueprint.paste(source.getLevel(), kind, BlockPos.containing(source.getPosition()).offset(3, 0, 3));
        return 1;
    }

    public LivingRealms(IEventBus bus) {
        ENTITIES.register(bus);
        ITEMS.register(bus);
        NeoForge.EVENT_BUS.addListener((LevelTickEvent.Post e) -> Arrivals.tick(e.getLevel()));
        // /livingrealms war: сразу начать войну, чтобы не ждать дипломатии
        NeoForge.EVENT_BUS.addListener((RegisterCommandsEvent e) -> e.getDispatcher().register(
                Commands.literal("livingrealms")
                        .then(Commands.literal("build").requires(s -> s.hasPermission(2))
                                .then(Commands.literal("house").executes(c -> build(c.getSource(), Blueprint.Kind.HOUSE)))
                                .then(Commands.literal("well").executes(c -> build(c.getSource(), Blueprint.Kind.WELL))))
                        .then(Commands.literal("history").executes(context -> {
                            String text = ResidentRegistry.get(context.getSource().getLevel()).history();
                            context.getSource().sendSuccess(() -> Component.literal(text), false);
                            return 1;
                        }))
                        .then(Commands.literal("war").requires(s -> s.hasPermission(2)).executes(context -> {
                            ResidentRegistry.get(context.getSource().getLevel()).warEverywhere();
                            context.getSource().sendSuccess(() -> Component.literal("Все поселения воюют"), true);
                            return 1;
                        }))));
        bus.addListener((EntityAttributeCreationEvent e) -> e.put(RESIDENT.get(), Resident.createAttributes().build()));
        bus.addListener((BuildCreativeModeTabContentsEvent e) -> {
            if (e.getTabKey() == CreativeModeTabs.SPAWN_EGGS) e.accept(EGG.get());
        });
    }
}

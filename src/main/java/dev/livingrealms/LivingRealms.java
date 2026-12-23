package dev.livingrealms;

import com.mojang.brigadier.arguments.IntegerArgumentType;
import com.mojang.brigadier.arguments.StringArgumentType;
import com.mojang.brigadier.builder.LiteralArgumentBuilder;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.item.CreativeModeTabs;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.neoforged.neoforge.registries.DeferredBlock;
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
    public static final DeferredHolder<EntityType<?>, EntityType<Seat>> SEAT = ENTITIES.register("seat",
            () -> EntityType.Builder.<Seat>of(Seat::new, MobCategory.MISC).sized(0.1f, 0.01f).noSave().build("seat"));
    private static final DeferredRegister.Blocks FURNITURE = DeferredRegister.createBlocks(ID);
    public static final DeferredBlock<ChairBlock> CHAIR = FURNITURE.register("chair",
            () -> new ChairBlock(BlockBehaviour.Properties.of().strength(1.5f).sound(SoundType.WOOD).noOcclusion()));
    public static final DeferredItem<BlockItem> CHAIR_ITEM = ITEMS.registerSimpleBlockItem(CHAIR);
    public static final DeferredItem<Item> EGG = ITEMS.register("resident_spawn_egg",
            () -> new DeferredSpawnEggItem(RESIDENT, 0x6b4a2f, 0xd9b38c, new Item.Properties()));

    /** /livingrealms build <название | all>: мгновенная постройка для проверки. */
    private static LiteralArgumentBuilder<CommandSourceStack> buildCommand() {
        LiteralArgumentBuilder<CommandSourceStack> root = Commands.literal("build").requires(s -> s.hasPermission(2));
        for (Blueprint.Kind kind : Blueprint.Kind.values()) {
            root.then(Commands.literal(kind.id()).executes(c -> {
                BlockPos at = BlockPos.containing(c.getSource().getPosition()).offset(6, 0, 6);
                Blueprint.paste(c.getSource().getLevel(), kind, at);
                return 1;
            }));
        }
        return root.then(Commands.literal("all").executes(c -> {
            BlockPos start = BlockPos.containing(c.getSource().getPosition()).offset(8, 0, 8);
            for (Blueprint.Kind kind : Blueprint.Kind.values()) {
                int i = kind.ordinal();
                Blueprint.paste(c.getSource().getLevel(), kind, start.offset(i % 6 * 34, 0, i / 6 * 30));
            }
            return 1;
        }));
    }

    public LivingRealms(IEventBus bus) {
        ENTITIES.register(bus);
        FURNITURE.register(bus);
        bus.addListener((BuildCreativeModeTabContentsEvent e) -> {
            if (e.getTabKey() == CreativeModeTabs.FUNCTIONAL_BLOCKS) e.accept(CHAIR_ITEM.get());
        });
        ITEMS.register(bus);
        NeoForge.EVENT_BUS.addListener((LevelTickEvent.Post e) -> Arrivals.tick(e.getLevel()));
        // /livingrealms war: сразу начать войну, чтобы не ждать дипломатии
        NeoForge.EVENT_BUS.addListener((RegisterCommandsEvent e) -> e.getDispatcher().register(
                Commands.literal("livingrealms")
                        .then(buildCommand())
                        .then(Commands.literal("talk")
                                .then(Commands.argument("id", IntegerArgumentType.integer())
                                        .then(Commands.argument("action", StringArgumentType.word()).executes(c -> {
                                            Talk.act(c.getSource().getPlayerOrException(),
                                                    IntegerArgumentType.getInteger(c, "id"),
                                                    StringArgumentType.getString(c, "action"));
                                            return 1;
                                        }))))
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

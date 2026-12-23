package dev.livingrealms;

import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.GameRules;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.entity.BarrelBlockEntity;
import net.minecraft.world.level.levelgen.Heightmap;

/** Путники сами приходят в мир и разбивают лагерь. */
final class Arrivals {
    private static final Profession[] GROUP =
            {Profession.FARMER, Profession.LUMBERJACK, Profession.BUILDER, Profession.TRADER,
                    Profession.BAKER, Profession.CARPENTER};

    static void tick(Level world) {
        if (!(world instanceof ServerLevel level) || level.dimension() != Level.OVERWORLD
                || level.getGameTime() % 600 != 0 || !level.isDay()
                || !level.getGameRules().getBoolean(GameRules.RULE_DOMOBSPAWNING)) return;
        ResidentRegistry registry = ResidentRegistry.get(level);
        if (!registry.readyForArrival(level.getGameTime())) return;

        for (ServerPlayer player : level.players()) {
            double angle = level.random.nextDouble() * Math.PI * 2;
            BlockPos camp = surface(level, player.blockPosition().offset(
                    (int) (Math.cos(angle) * 48), 0, (int) (Math.sin(angle) * 48)));
            if (camp == null || registry.factionAt(camp) != 0 || !farFromSettlements(level, camp)) continue;
            settle(level, registry, camp);
            player.sendSystemMessage(Component.literal("Путники разбили лагерь: "
                    + camp.getX() + " " + camp.getY() + " " + camp.getZ()));
            return;
        }
    }

    private static boolean farFromSettlements(ServerLevel level, BlockPos camp) {
        return level.getEntitiesOfClass(Resident.class,
                new net.minecraft.world.phys.AABB(camp).inflate(96)).isEmpty();
    }

    /** Свободное сухое место на земле или null. */
    private static BlockPos surface(ServerLevel level, BlockPos near) {
        if (!level.isLoaded(near)) return null;
        BlockPos pos = level.getHeightmapPos(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, near);
        boolean dry = level.getFluidState(pos.below()).isEmpty();
        return dry && level.getBlockState(pos).canBeReplaced() ? pos : null;
    }

    private static void settle(ServerLevel level, ResidentRegistry registry, BlockPos camp) {
        // общий склад с запасом хлеба, чтобы лагерь мог выжить
        level.setBlockAndUpdate(camp, Blocks.BARREL.defaultBlockState());
        if (level.getBlockEntity(camp) instanceof BarrelBlockEntity barrel) {
            barrel.setItem(0, new ItemStack(Items.BREAD, 32));
            barrel.setItem(1, new ItemStack(Items.OAK_LOG, 64)); // запас на первые дома
            barrel.setItem(2, new ItemStack(Items.OAK_LOG, 64));
        }
        BlockPos fire = surface(level, camp.east(3));
        if (fire != null) level.setBlockAndUpdate(fire, Blocks.CAMPFIRE.defaultBlockState());

        int faction = registry.createFaction();
        for (int i = 0; i < GROUP.length; i++) {
            BlockPos pos = surface(level, camp.offset(-3 + i * 2, 0, 3));
            if (pos == null) pos = camp.above();
            Resident resident = LivingRealms.RESIDENT.get().spawn(level, pos, MobSpawnType.EVENT);
            if (resident != null) resident.settle(camp, GROUP[i], faction);
        }
        registry.arrived(level.getGameTime());
    }
}

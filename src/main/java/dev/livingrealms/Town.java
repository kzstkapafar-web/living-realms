package dev.livingrealms;

import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.tags.BlockTags;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;

import java.util.ArrayDeque;
import java.util.Deque;
import java.util.LinkedHashSet;
import java.util.Set;

/**
 * План поселения вокруг лагеря: улицы идут с запада на восток, главная дорога с севера на юг,
 * дома стоят к северу от улиц дверями на юг. Дороги, фонари и стена выводятся из списка построек.
 */
final class Town {
    static final int ROW = 28, LIMIT = 48, WALL = 52, WALL_AFTER = 10;

    /** Северный край улицы номер n. */
    static int street(BlockPos camp, int n) {
        return camp.getZ() - 4 + n * ROW;
    }

    /** Уровень земли под дорогой, фонарём или стеной: уже поставленное не считается. */
    private static int base(ServerLevel level, int x, int z) {
        BlockPos.MutableBlockPos pos = new BlockPos.MutableBlockPos(x, Site.ground(level, x, z), z);
        while (pos.getY() > level.getMinBuildHeight()) {
            BlockState below = level.getBlockState(pos.below());
            if (!below.is(Blocks.STONE_BRICKS) && !below.is(Blocks.OAK_FENCE) && !below.is(Blocks.LANTERN)) break;
            pos.move(0, -1, 0);
        }
        return pos.getY();
    }

    /** Что ещё не сделано: не больше 200 дел за раз. */
    static Deque<Site.Work> plan(ServerLevel level, ResidentRegistry registry, BlockPos camp) {
        Deque<Site.Work> work = new ArrayDeque<>();
        Set<BlockPos> road = new LinkedHashSet<>(); // высота здесь не важна
        int buildings = 0;
        for (Blueprint.Kind kind : Blueprint.Kind.values()) {
            for (long done : registry.built(kind)) {
                BlockPos corner = BlockPos.of(done);
                if (!corner.closerThan(camp, 80)) continue;
                buildings++;
                BlockPos front = corner.offset(Blueprint.stand(kind));
                int n = Math.floorDiv(front.getZ() - street(camp, 0) + ROW - 1, ROW);
                int z = street(camp, n);
                for (int k = front.getZ(); k <= z; k++) road.add(new BlockPos(front.getX(), 0, k));
                for (int x = Math.min(front.getX(), camp.getX()); x <= Math.max(front.getX(), camp.getX()); x++) {
                    road.add(new BlockPos(x, 0, z));
                    road.add(new BlockPos(x, 0, z + 1));
                }
                for (int k = Math.min(z, camp.getZ()); k <= Math.max(z, camp.getZ()); k++) {
                    for (int x = -1; x <= 1; x++) road.add(new BlockPos(camp.getX() + x, 0, k));
                }
            }
        }
        for (BlockPos cell : road) {
            if (work.size() >= 200) return work;
            if (!level.isLoaded(cell.atY(camp.getY()))) continue;
            BlockPos ground = cell.atY(base(level, cell.getX(), cell.getZ()) - 1);
            BlockState state = level.getBlockState(ground);
            if ((state.is(Blocks.GRASS_BLOCK) || state.is(Blocks.DIRT))
                    && level.getBlockState(ground.above()).canBeReplaced()
                    && level.getBlockState(ground.above()).getFluidState().isEmpty()) {
                work.add(new Site.Work(ground, Blocks.DIRT_PATH.defaultBlockState()));
            }
        }
        // фонари вдоль южной стороны улиц, через каждые 8 блоков
        for (BlockPos cell : road) {
            if (work.size() >= 200) return work;
            if (Math.floorMod(cell.getX() - camp.getX(), 8) != 4
                    || Math.floorMod(cell.getZ() - street(camp, 0), ROW) != 1) continue;
            BlockPos side = cell.south();
            if (!level.isLoaded(side.atY(camp.getY()))) continue;
            BlockPos post = side.atY(base(level, side.getX(), side.getZ()));
            if (level.getBlockState(post).canBeReplaced()) {
                work.add(new Site.Work(post, Blocks.OAK_FENCE.defaultBlockState()));
            }
            if (level.getBlockState(post.above()).canBeReplaced()) {
                work.add(new Site.Work(post.above(), Blocks.LANTERN.defaultBlockState()));
            }
        }
        if (buildings >= WALL_AFTER) wall(level, camp, work);
        return work;
    }

    private static void wall(ServerLevel level, BlockPos camp, Deque<Site.Work> work) {
        for (int side = 0; side < 4; side++) {
            for (int i = -WALL; i < WALL; i++) {
                if (work.size() >= 200) return;
                int x = camp.getX() + (side == 0 ? i : side == 1 ? WALL : side == 2 ? -i : -WALL);
                int z = camp.getZ() + (side == 0 ? -WALL : side == 1 ? i : side == 2 ? WALL : -i);
                // ворота на главной дороге и на улицах
                boolean gate = side % 2 == 0 ? Math.abs(x - camp.getX()) <= 2
                        : Math.floorMod(z - street(camp, 0) + 1, ROW) <= 3;
                if (gate || !level.isLoaded(new BlockPos(x, camp.getY(), z))) continue;
                int ground = base(level, x, z);
                BlockPos foot = new BlockPos(x, ground, z);
                if (!level.getFluidState(foot.below()).isEmpty() || level.getBlockState(foot.below()).is(BlockTags.PLANKS)) {
                    continue;
                }
                int height = Math.floorMod(i, 2) == 0 ? 5 : 4; // зубцы
                for (int y = 0; y < height; y++) {
                    if (level.getBlockState(foot.above(y)).canBeReplaced()) {
                        work.add(new Site.Work(foot.above(y), Blocks.STONE_BRICKS.defaultBlockState()));
                    }
                }
            }
        }
    }
}

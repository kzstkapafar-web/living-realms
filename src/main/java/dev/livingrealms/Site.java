package dev.livingrealms;

import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.tags.BlockTags;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.LeavesBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.Heightmap;

import java.util.HashMap;
import java.util.Map;

/** Поиск площадки на обычной местности и её подготовка: расчистка и подсыпка. */
final class Site {
    /** state == null: блок надо убрать, иначе подсыпать этим блоком. */
    record Work(BlockPos pos, BlockState state) {}

    private static final int SLOPE = 3; // насколько земля может быть выше или ниже пола

    static BlockPos find(ServerLevel level, ResidentRegistry registry, BlockPos camp, Blueprint.Kind kind) {
        int[] b = Blueprint.bounds(kind);
        // сначала участки вдоль улиц: от центра к краям, дверью к дороге
        if (b[5] - b[4] < Town.ROW - 5) {
            for (int distance = 3; distance <= Town.LIMIT; distance += 2) {
                for (int n : new int[]{0, 1, -1}) {
                    for (int side : new int[]{1, -1}) {
                        int x = side > 0 ? camp.getX() + distance - b[0] : camp.getX() - distance - b[1];
                        int z = Town.street(camp, n) - 2 - b[5];
                        BlockPos corner = accept(level, registry, camp, kind, x, z);
                        if (corner != null) return corner;
                    }
                }
            }
        }
        // большим постройкам (и на неудобной местности) подойдёт любое место внутри стен
        for (int radius = 9; radius <= 45; radius += 4) {
            for (int step = 0; step < 16; step++) {
                double angle = step * Math.PI / 8;
                int x = camp.getX() + (int) (Math.cos(angle) * radius) - (b[0] + b[1]) / 2;
                int z = camp.getZ() + (int) (Math.sin(angle) * radius) - (b[4] + b[5]) / 2;
                BlockPos corner = accept(level, registry, camp, kind, x, z);
                if (corner != null) return corner;
            }
        }
        return null;
    }

    private static BlockPos accept(ServerLevel level, ResidentRegistry registry, BlockPos camp,
                                   Blueprint.Kind kind, int x, int z) {
        int[] b = Blueprint.bounds(kind);
        if (x + b[0] < camp.getX() - Town.LIMIT || x + b[1] > camp.getX() + Town.LIMIT
                || z + b[4] < camp.getZ() - Town.LIMIT || z + b[5] > camp.getZ() + Town.LIMIT) return null;
        BlockPos middle = new BlockPos(x + (b[0] + b[1]) / 2, camp.getY(), z + (b[4] + b[5]) / 2);
        if (!level.isLoaded(middle)) return null;
        BlockPos corner = new BlockPos(x, ground(level, middle.getX(), middle.getZ()), z);
        return !overlaps(registry, corner, kind) && suitable(level, corner, b) ? corner : null;
    }

    /** Первый свободный блок над землёй, не считая деревьев и травы. */
    static int ground(ServerLevel level, int x, int z) {
        BlockPos.MutableBlockPos pos = new BlockPos.MutableBlockPos(
                x, level.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z), z);
        while (pos.getY() > level.getMinBuildHeight()) {
            BlockState below = level.getBlockState(pos.below());
            if (!below.canBeReplaced() && !below.is(BlockTags.LOGS) && !below.is(BlockTags.LEAVES)) break;
            if (!below.getFluidState().isEmpty()) break;
            pos.move(0, -1, 0);
        }
        return pos.getY();
    }

    private static boolean overlaps(ResidentRegistry registry, BlockPos corner, Blueprint.Kind kind) {
        int[] a = Blueprint.bounds(kind);
        for (Blueprint.Kind other : Blueprint.Kind.values()) {
            int[] b = Blueprint.bounds(other);
            for (long done : registry.built(other)) {
                BlockPos o = BlockPos.of(done);
                // зазор в два блока оставляет проход между домами
                if (corner.getX() + a[0] - 2 <= o.getX() + b[1] && corner.getX() + a[1] + 2 >= o.getX() + b[0]
                        && corner.getZ() + a[4] - 2 <= o.getZ() + b[5] && corner.getZ() + a[5] + 2 >= o.getZ() + b[4]) {
                    return true;
                }
            }
        }
        return false;
    }

    private static boolean suitable(ServerLevel level, BlockPos corner, int[] b) {
        for (int x = b[0]; x <= b[1]; x++) {
            for (int z = b[4]; z <= b[5] + 1; z++) {
                BlockPos column = corner.offset(x, 0, z);
                if (!level.isLoaded(column)) return false;
                int ground = ground(level, column.getX(), column.getZ());
                if (Math.abs(ground - corner.getY()) > SLOPE) return false;
                if (!level.getFluidState(column.atY(ground - 1)).isEmpty()) return false;
                for (int y = ground; y <= corner.getY() + b[3]; y++) {
                    if (!natural(level, column.atY(y))) return false;
                }
            }
        }
        return true;
    }

    /** Можно убрать без вреда: трава, земля, камень, деревья. Постройки игрока сюда не входят. */
    private static boolean natural(ServerLevel level, BlockPos pos) {
        BlockState state = level.getBlockState(pos);
        if (!state.getFluidState().isEmpty()) return false;
        if (state.is(BlockTags.LEAVES)) {
            return !state.hasProperty(LeavesBlock.PERSISTENT) || !state.getValue(LeavesBlock.PERSISTENT);
        }
        if (state.is(BlockTags.LOGS)) return hasLeavesAbove(level, pos);
        return state.canBeReplaced() || state.is(BlockTags.DIRT) || state.is(BlockTags.SAND)
                || state.is(BlockTags.BASE_STONE_OVERWORLD) || state.is(BlockTags.FLOWERS)
                || state.is(BlockTags.SAPLINGS) || state.is(Blocks.GRAVEL);
    }

    private static boolean hasLeavesAbove(ServerLevel level, BlockPos pos) {
        for (BlockPos near : BlockPos.betweenClosed(pos.offset(-1, 0, -1), pos.offset(1, 8, 1))) {
            BlockState state = level.getBlockState(near);
            if (state.getBlock() instanceof LeavesBlock && !state.getValue(LeavesBlock.PERSISTENT)) return true;
        }
        return false;
    }

    /** Следующее дело по подготовке площадки или null, если она готова. */
    static Work next(ServerLevel level, BlockPos corner, Blueprint.Kind kind) {
        int[] b = Blueprint.bounds(kind);
        Map<BlockPos, BlockState> plan = new HashMap<>();
        for (Blueprint.Part part : Blueprint.parts(kind)) {
            plan.put(part.offset(), Blueprint.state(level, part.state()));
        }
        // сначала подсыпать ямы снизу вверх
        for (int y = -SLOPE; y < 0; y++)
            for (int x = b[0]; x <= b[1]; x++)
                for (int z = b[4]; z <= b[5]; z++) {
                    BlockPos pos = corner.offset(x, y, z);
                    BlockState now = level.getBlockState(pos);
                    if (now.canBeReplaced() && now.getFluidState().isEmpty()) {
                        return new Work(pos, (y == -1 ? Blocks.GRASS_BLOCK : Blocks.DIRT).defaultBlockState());
                    }
                }
        // потом срезать всё природное сверху вниз
        for (int y = b[3]; y >= 0; y--)
            for (int x = b[0]; x <= b[1]; x++)
                for (int z = b[4]; z <= b[5] + 1; z++) {
                    BlockPos pos = corner.offset(x, y, z);
                    BlockState now = level.getBlockState(pos);
                    BlockState wanted = plan.get(new BlockPos(x, y, z));
                    if (now.isAir() || (wanted != null && now.is(wanted.getBlock()))) continue;
                    if (natural(level, pos)) return new Work(pos, null);
                }
        return null;
    }
}

package dev.livingrealms;

import net.minecraft.commands.arguments.blocks.BlockStateParser;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.Registries;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;

import java.io.IOException;
import java.io.InputStream;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.EnumMap;
import java.util.List;
import java.util.Map;

/** Чертежи из data/livingrealms/blueprints: строка "x y z блок[свойства]" в порядке постройки. */
final class Blueprint {
    /** Порядок объявления это и порядок, в котором поселение строит. */
    enum Kind { HOUSE, WELL, BARN, SAWMILL, BUILDERS, MERCHANT, BAKERY, MARKET, FORGE, CARPENTER, TAVERN, MINE,
        QUARRY, STABLE, PIER, HUNTER, TANNER, WEAVER, HEALER, ALCHEMIST, CHAPEL, TOWNHALL, WATCHTOWER,
        BARRACKS, WALL, CASTLE;
        String id() { return name().toLowerCase(java.util.Locale.ROOT); }
    }

    record Part(BlockPos offset, String state) {}

    /** Где спят в доме и где стоит строитель, относительно угла постройки. */
    static final BlockPos BED = new BlockPos(4, 1, 3);
    static final int FLAGS = Block.UPDATE_CLIENTS | Block.UPDATE_KNOWN_SHAPE; // двери и фонари не выпадают

    private static final Map<Kind, List<Part>> CACHE = new EnumMap<>(Kind.class);

    /** Строитель стоит снаружи, перед серединой передней стороны. */
    static BlockPos stand(Kind kind) {
        int[] b = bounds(kind);
        return new BlockPos((b[0] + b[1]) / 2, 0, b[5] + 1);
    }

    /** minX, maxX, minY, maxY, minZ, maxZ */
    static int[] bounds(Kind kind) {
        int[] b = new int[6];
        for (Part part : parts(kind)) {
            BlockPos o = part.offset();
            b[0] = Math.min(b[0], o.getX());
            b[1] = Math.max(b[1], o.getX());
            b[3] = Math.max(b[3], o.getY());
            b[4] = Math.min(b[4], o.getZ());
            b[5] = Math.max(b[5], o.getZ());
        }
        return b;
    }

    static synchronized List<Part> parts(Kind kind) {
        return CACHE.computeIfAbsent(kind, k -> {
            String path = "/data/livingrealms/blueprints/" + k.id() + ".txt";
            try (InputStream in = Blueprint.class.getResourceAsStream(path)) {
                List<Part> parts = new ArrayList<>();
                for (String line : new String(in.readAllBytes(), StandardCharsets.UTF_8).split("\n")) {
                    String[] s = line.trim().split(" ");
                    parts.add(new Part(new BlockPos(Integer.parseInt(s[0]), Integer.parseInt(s[1]),
                            Integer.parseInt(s[2])), s[3]));
                }
                return List.copyOf(parts);
            } catch (IOException e) {
                throw new IllegalStateException("Не читается чертёж " + path, e);
            }
        });
    }

    private static final Map<String, BlockState> STATES = new java.util.concurrent.ConcurrentHashMap<>();

    static BlockState state(Level level, String text) {
        return STATES.computeIfAbsent(text, key -> {
            try {
                return BlockStateParser.parseForBlock(level.holderLookup(Registries.BLOCK), key, false).blockState();
            } catch (com.mojang.brigadier.exceptions.CommandSyntaxException e) {
                throw new IllegalStateException("Неверный блок в чертеже: " + key, e);
            }
        });
    }

    /** Мгновенная постройка для проверки. */
    static void paste(Level level, Kind kind, BlockPos origin) {
        for (Part part : parts(kind)) {
            level.setBlock(origin.offset(part.offset()), state(level, part.state()), FLAGS);
        }
    }
}

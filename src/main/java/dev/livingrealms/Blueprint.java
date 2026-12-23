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
    enum Kind { HOUSE, WELL }

    record Part(BlockPos offset, String state) {}

    /** Где спят в доме и где стоит строитель, относительно угла постройки. */
    static final BlockPos BED = new BlockPos(3, 1, 3);
    static final int FLAGS = Block.UPDATE_CLIENTS | Block.UPDATE_KNOWN_SHAPE; // двери и фонари не выпадают

    private static final Map<Kind, List<Part>> CACHE = new EnumMap<>(Kind.class);

    static BlockPos stand(Kind kind) {
        return kind == Kind.HOUSE ? new BlockPos(3, 0, 8) : new BlockPos(1, 0, -1);
    }

    static synchronized List<Part> parts(Kind kind) {
        return CACHE.computeIfAbsent(kind, k -> {
            String path = "/data/livingrealms/blueprints/" + k.name().toLowerCase(java.util.Locale.ROOT) + ".txt";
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

    static BlockState state(Level level, String text) {
        try {
            return BlockStateParser.parseForBlock(level.holderLookup(Registries.BLOCK), text, false).blockState();
        } catch (com.mojang.brigadier.exceptions.CommandSyntaxException e) {
            throw new IllegalStateException("Неверный блок в чертеже: " + text, e);
        }
    }

    /** Мгновенная постройка для проверки. */
    static void paste(Level level, Kind kind, BlockPos origin) {
        for (Part part : parts(kind)) {
            level.setBlock(origin.offset(part.offset()), state(level, part.state()), FLAGS);
        }
    }
}

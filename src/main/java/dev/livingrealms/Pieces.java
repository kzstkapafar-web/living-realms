package dev.livingrealms;

import net.minecraft.core.BlockPos;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;
import net.neoforged.neoforge.registries.DeferredRegister;

import java.io.IOException;
import java.io.InputStream;
import java.nio.charset.StandardCharsets;

/** Блоки особой формы для построек. Список и формы генерирует tools/export.py. */
final class Pieces {
    static final DeferredRegister.Blocks BLOCKS = DeferredRegister.createBlocks(LivingRealms.ID);

    static {
        try (InputStream in = Pieces.class.getResourceAsStream("/data/livingrealms/pieces.txt")) {
            for (String line : new String(in.readAllBytes(), StandardCharsets.UTF_8).split("\n")) {
                String[] parts = line.trim().split(" ");
                int light = Integer.parseInt(parts[1]);
                VoxelShape shape = shape(parts[2]);
                BLOCKS.register(parts[0], () -> new Piece(BlockBehaviour.Properties.of()
                        .strength(2f).sound(SoundType.WOOD).noOcclusion().lightLevel(state -> light), shape));
            }
        } catch (IOException e) {
            throw new IllegalStateException("Не читается список блоков", e);
        }
    }

    private static VoxelShape shape(String boxes) {
        VoxelShape shape = Shapes.empty();
        for (String box : boxes.split(";")) {
            String[] n = box.split(",");
            shape = Shapes.or(shape, Block.box(Integer.parseInt(n[0]), Integer.parseInt(n[1]), Integer.parseInt(n[2]),
                    Integer.parseInt(n[3]), Integer.parseInt(n[4]), Integer.parseInt(n[5])));
        }
        return shape;
    }

    private static final class Piece extends Block {
        private final VoxelShape shape;

        Piece(Properties properties, VoxelShape shape) {
            super(properties);
            this.shape = shape;
        }

        @Override
        protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
            return shape;
        }
    }
}

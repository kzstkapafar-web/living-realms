package dev.livingrealms;

import net.minecraft.core.BlockPos;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.Container;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;

import java.util.EnumSet;

/** Ремесленник идёт к своему станку, берёт сырьё из бочки и кладёт туда готовое. */
public class CraftGoal extends Goal {
    /** input == null: добыча без сырья. */
    private record Job(Block station, Item input, int need, Item output, int made, SoundEvent sound) {}

    private final Resident resident;
    private BlockPos station, barrel;
    private Job job;
    private int ticks;
    private long nextSearch;

    public CraftGoal(Resident resident) {
        this.resident = resident;
        setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK));
    }

    private Job job() {
        return switch (resident.profession()) {
            case BAKER -> new Job(Blocks.SMOKER, Items.WHEAT, 3, Items.BREAD, 1, SoundEvents.SMOKER_SMOKE);
            case CARPENTER -> new Job(Blocks.CRAFTING_TABLE, Items.OAK_LOG, 1, Items.OAK_PLANKS, 4, SoundEvents.WOOD_HIT);
            case MINER -> new Job(Blocks.RAIL, null, 0, Items.RAW_IRON, 1, SoundEvents.STONE_HIT);
            case SMITH -> new Job(Blocks.BLAST_FURNACE, Items.RAW_IRON, 1, Items.IRON_INGOT, 1, SoundEvents.ANVIL_USE);
            default -> null;
        };
    }

    @Override
    public boolean canUse() {
        if (Life.isEvening(resident.level())) return false;
        var level = resident.level();
        job = job();
        if (job == null || resident.isHired() || resident.isChild() || resident.home() == null || level.isNight()
                || resident.energy() < 15 || level.getGameTime() < nextSearch) return false;
        nextSearch = level.getGameTime() + 600 + resident.getRandom().nextInt(200);
        station = find(job.station);
        if (station == null) return false;
        barrel = BlockPos.findClosestMatch(resident.home(), 32, 6, pos -> level.getBlockState(pos).is(Blocks.BARREL)
                && level.getBlockEntity(pos) instanceof Container c
                && (job.input == null || c.countItem(job.input) >= job.need)).orElse(null);
        return barrel != null;
    }

    private BlockPos find(Block block) {
        return BlockPos.findClosestMatch(resident.home(), 40, 6,
                pos -> resident.level().getBlockState(pos).is(block)).orElse(null);
    }

    @Override
    public boolean canContinueToUse() {
        return ticks < 800 && !resident.level().isNight() && resident.hurtTime == 0 && !resident.isHired();
    }

    @Override
    public boolean requiresUpdateEveryTick() { return true; }

    @Override
    public void start() {
        ticks = 0;
        working = 0;
    }

    @Override
    public void stop() { resident.getNavigation().stop(); }

    private int working;

    @Override
    public void tick() {
        ticks++;
        if (resident.blockPosition().distSqr(station) > 6) {
            working = 0;
            if (ticks % 20 == 1) {
                resident.getNavigation().moveTo(station.getX() + 0.5, station.getY(), station.getZ() + 0.5, 0.8);
            }
            return;
        }
        resident.getNavigation().stop();
        resident.getLookControl().setLookAt(station.getX() + 0.5, station.getY() + 0.5, station.getZ() + 0.5);
        if (++working % 20 == 0) {
            resident.swing(InteractionHand.MAIN_HAND);
            resident.level().playSound(null, station, job.sound, SoundSource.BLOCKS, 0.5f, 1);
        }
        if (working >= 100) {
            finish();
            working = 0;
            ticks = 800;
        }
    }

    /** Склад проверяется заново: пока мастер шёл, сырьё могли забрать. */
    private void finish() {
        if (!(resident.level().getBlockEntity(barrel) instanceof Container c)) return;
        if (job.input != null && c.countItem(job.input) < job.need) return;
        ItemStack result = new ItemStack(job.output, job.made);
        int slot = -1;
        for (int i = 0; i < c.getContainerSize() && slot < 0; i++) {
            ItemStack s = c.getItem(i);
            if (s.isEmpty() || (s.is(job.output) && s.getCount() + job.made <= s.getMaxStackSize())) slot = i;
        }
        if (slot < 0) return; // склад полон
        if (c.getItem(slot).isEmpty()) c.setItem(slot, result);
        else c.getItem(slot).grow(job.made);
        int left = job.need;
        for (int i = 0; i < c.getContainerSize() && left > 0; i++) {
            if (c.getItem(i).is(job.input)) left -= c.removeItem(i, left).getCount();
        }
        c.setChanged();
    }
}

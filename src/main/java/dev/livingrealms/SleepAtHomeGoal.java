package dev.livingrealms;

import net.minecraft.core.BlockPos;
import net.minecraft.world.entity.Pose;
import net.minecraft.world.entity.ai.goal.Goal;

import java.util.EnumSet;

public class SleepAtHomeGoal extends Goal {
    private final Resident resident;
    private int ticks;

    public SleepAtHomeGoal(Resident resident) {
        this.resident = resident;
        setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
    }

    @Override
    public boolean canUse() {
        if (resident.isHired()) return false;
        boolean watchman = resident.temperament() == Temperament.BRAVE && !resident.isChild()
                && resident.getUUID().hashCode() % 2 == 0;
        if (watchman && resident.energy() >= 15) return false;
        return resident.sleepPos() != null && resident.hurtTime == 0
                && (resident.level().isNight() || resident.energy() < 15);
    }

    @Override
    public boolean canContinueToUse() {
        return !resident.isHired() && resident.hurtTime == 0 && (resident.level().isNight() || resident.energy() < 80);
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void start() {
        ticks = 0;
    }

    @Override
    public void tick() {
        BlockPos home = resident.sleepPos();
        // дошёл до дома или валится с ног
        boolean canLieDown = resident.isSleeping() || resident.blockPosition().distSqr(home) <= 4 || resident.energy() < 5;
        if (canLieDown) {
            resident.getNavigation().stop();
            if (!resident.isSleeping()) {
                BlockPos bed = freeBed(home);
                if (bed != null) resident.startSleeping(bed); // настоящая кровать
                else resident.setPose(Pose.SLEEPING);
            }
            if (++ticks % 20 == 0) resident.rest();
        } else if (ticks++ % 20 == 0) {
            resident.getNavigation().moveTo(home.getX() + 0.5, home.getY(), home.getZ() + 0.5, 0.8);
        }
    }

    @Override
    public void stop() {
        if (resident.isSleeping()) resident.stopSleeping();
        resident.setPose(Pose.STANDING);
    }

    private BlockPos freeBed(BlockPos around) {
        return BlockPos.findClosestMatch(around, 3, 1, pos -> {
            var state = resident.level().getBlockState(pos);
            return state.getBlock() instanceof net.minecraft.world.level.block.BedBlock
                    && state.getValue(net.minecraft.world.level.block.BedBlock.PART)
                            == net.minecraft.world.level.block.state.properties.BedPart.HEAD
                    && !state.getValue(net.minecraft.world.level.block.BedBlock.OCCUPIED);
        }).orElse(null);
    }
}

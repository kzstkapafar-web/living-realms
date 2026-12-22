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
        boolean canLieDown = resident.blockPosition().distSqr(home) <= 4 || resident.energy() < 5;
        if (canLieDown) {
            resident.getNavigation().stop();
            resident.setPose(Pose.SLEEPING);
            if (++ticks % 20 == 0) resident.rest();
        } else if (ticks++ % 20 == 0) {
            resident.getNavigation().moveTo(home.getX() + 0.5, home.getY(), home.getZ() + 0.5, 0.8);
        }
    }

    @Override
    public void stop() {
        resident.setPose(Pose.STANDING);
    }
}

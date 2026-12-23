package dev.livingrealms;

import net.minecraft.core.BlockPos;
import net.minecraft.world.entity.ai.goal.Goal;

import java.util.EnumSet;

/** Днём житель иногда присаживается на стул у себя дома. */
public class SitGoal extends Goal {
    private final Resident resident;
    private BlockPos chair;
    private int ticks;

    public SitGoal(Resident resident) {
        this.resident = resident;
        setFlags(EnumSet.of(Flag.MOVE));
    }

    @Override
    public boolean canUse() {
        if (resident.isHired() || resident.sleepPos() == null || resident.level().isNight()
                || resident.getRandom().nextInt(600) != 0) return false;
        chair = BlockPos.findClosestMatch(resident.sleepPos(), 5, 5,
                pos -> resident.level().getBlockState(pos).getBlock() instanceof ChairBlock).orElse(null);
        return chair != null;
    }

    @Override
    public boolean canContinueToUse() {
        return ticks < 400 && resident.hurtTime == 0 && !resident.level().isNight() && !resident.isHired();
    }

    @Override
    public boolean requiresUpdateEveryTick() { return true; }

    @Override
    public void start() { ticks = 0; }

    @Override
    public void stop() { resident.stopRiding(); }

    @Override
    public void tick() {
        ticks++;
        if (resident.isPassenger()) return;
        if (resident.blockPosition().distSqr(chair) <= 3) {
            if (!Seat.sit(resident.level(), chair, resident)) ticks = 400;
        } else if (ticks % 20 == 1) {
            resident.getNavigation().moveTo(chair.getX() + 0.5, chair.getY(), chair.getZ() + 0.5, 0.7);
        }
    }
}

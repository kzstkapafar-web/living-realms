package dev.livingrealms;

import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.player.Player;

import java.util.EnumSet;

/** Нанятый житель следует за хозяином или стоит на месте. */
public class CompanionGoal extends Goal {
    private final Resident resident;
    private int ticks;

    public CompanionGoal(Resident resident) {
        this.resident = resident;
        setFlags(EnumSet.of(Flag.MOVE));
    }

    @Override
    public boolean canUse() { return resident.isHired(); }

    @Override
    public boolean requiresUpdateEveryTick() { return true; }

    @Override
    public void tick() {
        if (!resident.isHired()) return;
        if (resident.social().order == Order.STAY) {
            resident.getNavigation().stop();
            return;
        }
        Player owner = resident.level().getPlayerByUUID(resident.social().owner);
        if (owner == null || ticks++ % 10 != 0) return;
        double distance = resident.distanceToSqr(owner);
        if (distance > 24 * 24 && owner.onGround()) {
            resident.teleportTo(owner.getX(), owner.getY(), owner.getZ());
        } else if (distance > 16) {
            resident.getNavigation().moveTo(owner, 1.1);
        } else {
            resident.getNavigation().stop();
        }
    }
}

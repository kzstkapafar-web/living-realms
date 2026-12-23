package dev.livingrealms;

import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.ai.goal.Goal;

import java.util.EnumSet;

/** Храбрый и здоровый житель днём идёт в набег на вражеское поселение. */
public class RaidGoal extends Goal {
    private final Resident resident;
    private BlockPos target;
    private int ticks;
    private long nextSearch;

    public RaidGoal(Resident resident) {
        this.resident = resident;
        setFlags(EnumSet.of(Flag.MOVE));
    }

    @Override
    public boolean canUse() {
        if (resident.isHired()) return false;
        ServerLevel level = (ServerLevel) resident.level();
        if (resident.temperament() != Temperament.BRAVE || resident.isChild() || level.isNight()
                || resident.getHealth() < 12 || level.getGameTime() < nextSearch) return false;
        nextSearch = level.getGameTime() + 600 + resident.getRandom().nextInt(600);
        target = ResidentRegistry.get(level).enemyCamp(resident.social().faction, resident.blockPosition());
        return target != null && level.isLoaded(target);
    }

    @Override
    public boolean canContinueToUse() {
        return ticks < 1800 && !resident.level().isNight() && resident.getHealth() >= 8
                && resident.getTarget() == null && !resident.blockPosition().closerThan(target, 6);
    }

    @Override
    public boolean requiresUpdateEveryTick() { return true; }

    @Override
    public void start() { ticks = 0; }

    @Override
    public void stop() { resident.getNavigation().stop(); }

    @Override
    public void tick() {
        if (ticks++ % 20 == 0) resident.walkTowards(target);
    }
}

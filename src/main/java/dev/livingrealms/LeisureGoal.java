package dev.livingrealms;

import net.minecraft.core.BlockPos;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.level.block.Blocks;

import java.util.EnumSet;
import java.util.List;

/** Свободное время: укрыться от дождя, вечером к общему огню, поговорить с соседом. */
public class LeisureGoal extends Goal {
    private final Resident resident;
    private Resident friend;
    private BlockPos place;
    private int ticks;
    private long nextSearch;

    public LeisureGoal(Resident resident) {
        this.resident = resident;
        setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK));
    }

    @Override
    public boolean canUse() {
        var level = resident.level();
        if (resident.isHired() || level.isNight() || level.getGameTime() < nextSearch) return false;
        nextSearch = level.getGameTime() + 200 + resident.getRandom().nextInt(400);
        friend = null;
        place = null;
        if (level.isRaining() && level.canSeeSky(resident.blockPosition())) {
            place = resident.sleepPos();
        } else if (Life.isEvening(level)) {
            place = BlockPos.findClosestMatch(resident.home(), 32, 6, pos -> {
                var state = level.getBlockState(pos);
                return state.is(Blocks.BELL) || state.is(Blocks.BREWING_STAND) || state.is(Blocks.CAMPFIRE)
                        && level.canSeeSky(pos.above());
            }).orElse(null);
        }
        if (place == null) {
            List<Resident> near = level.getEntitiesOfClass(Resident.class, resident.getBoundingBox().inflate(10),
                    r -> r != resident && r.isAlive() && !r.isSleeping() && !resident.isFoe(r));
            if (!near.isEmpty()) friend = near.get(resident.getRandom().nextInt(near.size()));
        }
        return place != null || friend != null;
    }

    @Override
    public boolean canContinueToUse() {
        return ticks < 300 && !resident.level().isNight() && resident.hurtTime == 0 && !resident.isHired()
                && (friend == null || friend.isAlive());
    }

    @Override
    public boolean requiresUpdateEveryTick() { return true; }

    @Override
    public void start() { ticks = 0; }

    @Override
    public void stop() { resident.getNavigation().stop(); }

    @Override
    public void tick() {
        ticks++;
        BlockPos target = friend != null ? friend.blockPosition() : place;
        if (target == null) return;
        if (resident.blockPosition().distSqr(target) > 6) {
            if (ticks % 20 == 1) {
                resident.getNavigation().moveTo(target.getX() + 0.5, target.getY(), target.getZ() + 0.5, 0.7);
            }
            return;
        }
        resident.getNavigation().stop();
        if (friend != null) {
            resident.getLookControl().setLookAt(friend);
            friend.getLookControl().setLookAt(resident);
            Life.chat(resident, friend);
            ticks = 300;
        }
    }
}

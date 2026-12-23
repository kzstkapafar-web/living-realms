package dev.livingrealms;

import net.minecraft.core.BlockPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;

/** Невидимая опора для сидящего. Исчезает, когда с неё встали или сломали стул. */
public class Seat extends Entity {
    public Seat(EntityType<? extends Seat> type, Level level) {
        super(type, level);
        noPhysics = true;
    }

    /** false, если стул уже занят. */
    static boolean sit(Level level, BlockPos pos, Entity sitter) {
        if (!level.getEntitiesOfClass(Seat.class, new AABB(pos)).isEmpty()) return false;
        Seat seat = new Seat(LivingRealms.SEAT.get(), level);
        seat.setPos(pos.getX() + 0.5, pos.getY() + 0.5, pos.getZ() + 0.5);
        level.addFreshEntity(seat);
        return sitter.startRiding(seat);
    }

    @Override
    public void tick() {
        super.tick();
        if (!level().isClientSide && (getPassengers().isEmpty()
                || !(level().getBlockState(blockPosition()).getBlock() instanceof ChairBlock))) {
            discard();
        }
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {}

    @Override
    protected void readAdditionalSaveData(CompoundTag tag) {}

    @Override
    protected void addAdditionalSaveData(CompoundTag tag) {}
}

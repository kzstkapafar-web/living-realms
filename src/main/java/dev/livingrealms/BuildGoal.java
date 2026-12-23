package dev.livingrealms;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.Container;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.SimpleContainer;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.GameRules;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.shapes.CollisionContext;

import java.util.EnumSet;

/**
 * Строит дома и колодцы по чертежам из Blueprint. Прогресс не хранится: следующий блок это первое пустое
 * место в чертеже, поэтому строитель сам чинит повреждённые стены и крышу.
 */
public class BuildGoal extends Goal {
    private final Resident resident;
    private BlockPos place;  // куда ставить блок
    private String wanted;   // какой блок нужен
    private Blueprint.Kind kind = Blueprint.Kind.HOUSE; // над чем идёт работа
    private BlockPos barrel; // откуда взять бревно
    private BlockPos origin; // угол дома, над которым идёт работа
    private int ticks;
    private long nextSearch;
    private final java.util.Set<Blueprint.Kind> noRoom = java.util.EnumSet.noneOf(Blueprint.Kind.class);

    public BuildGoal(Resident resident) {
        this.resident = resident;
        setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK));
    }

    @Override
    public boolean canUse() {
        if (resident.isHired()) return false;
        Level level = resident.level();
        if (resident.profession() != Profession.BUILDER || resident.home() == null || level.isNight()
                || resident.isChild() || resident.energy() < 15 || level.getGameTime() < nextSearch
                || !level.getGameRules().getBoolean(GameRules.RULE_MOBGRIEFING)) return false;
        nextSearch = level.getGameTime() + 40;

        ResidentRegistry registry = ResidentRegistry.get((ServerLevel) level);
        place = null;
        barrel = null;

        // сначала чинить готовое
        for (Blueprint.Kind type : Blueprint.Kind.values()) {
            for (long done : registry.built(type)) {
                BlockPos pos = BlockPos.of(done);
                if (place == null && pos.closerThan(resident.home(), 48)) pickMissing(pos, type);
            }
        }
        if (place == null) {
            if (resident.site() == null) {
                Blueprint.Kind next = someoneHomeless(registry) ? Blueprint.Kind.HOUSE : nextPublic(registry);
                if (next != null) {
                    resident.social().siteKind = next;
                    resident.setSite(findSite(next));
                    if (resident.site() == null) {
                        noRoom.add(next); // нет ровного места: пока пропустить
                        nextSearch = level.getGameTime() + 200;
                    }
                }
            }
            BlockPos site = resident.site();
            if (site != null && !pickMissing(site, resident.social().siteKind)) {
                registry.addBuilt(resident.social().siteKind, site.asLong());
                resident.setSite(null);
            }
        }
        if (place == null) return false; // строить нечего
        if (plankSlot() >= 0) return true;

        barrel = BlockPos.findClosestMatch(resident.home(), 16, 5, this::hasLogs).orElse(null);
        return barrel != null;
    }

    private boolean pickMissing(BlockPos corner, Blueprint.Kind type) {
        Level level = resident.level();
        for (Blueprint.Part part : Blueprint.parts(type)) {
            BlockPos pos = corner.offset(part.offset());
            BlockState now = level.getBlockState(pos);
            if (now.canBeReplaced() && !now.is(Blueprint.state(level, part.state()).getBlock())) {
                origin = corner;
                kind = type;
                place = pos;
                wanted = part.state();
                return true;
            }
        }
        return false;
    }

    /** Следующая общая постройка, которой у поселения ещё нет. */
    private Blueprint.Kind nextPublic(ResidentRegistry registry) {
        if (registry.built(Blueprint.Kind.HOUSE).length == 0) return null;
        for (Blueprint.Kind type : Blueprint.Kind.values()) {
            if (type == Blueprint.Kind.HOUSE || noRoom.contains(type)) continue;
            boolean exists = java.util.Arrays.stream(registry.built(type))
                    .anyMatch(o -> BlockPos.of(o).closerThan(resident.home(), 64));
            if (!exists) return type;
        }
        return null;
    }

    private boolean someoneHomeless(ResidentRegistry registry) {
        for (long house : registry.built(Blueprint.Kind.HOUSE)) {
            BlockPos inside = BlockPos.of(house).offset(Blueprint.BED);
            // есть свободное место: его скоро займут, новый дом пока не нужен
            if (inside.closerThan(resident.home(), 24) && registry.occupants(inside) < 2) return false;
        }
        return !resident.level().getEntitiesOfClass(Resident.class, resident.getBoundingBox().inflate(32),
                r -> r.isAlive() && !r.isChild() && r.social().bed == null).isEmpty();
    }

    private BlockPos findSite(Blueprint.Kind type) {
        BlockPos home = resident.home();
        for (BlockPos pos : BlockPos.withinManhattan(home, 40, 3, 40)) {
            if (Math.max(Math.abs(pos.getX() - home.getX()), Math.abs(pos.getZ() - home.getZ())) >= 7
                    && isFree(pos, type)) return pos.immutable();
        }
        return null;
    }

    private boolean isFree(BlockPos corner, Blueprint.Kind type) {
        Level level = resident.level();
        int[] b = Blueprint.bounds(type);
        for (int x = b[0]; x <= b[1]; x++)
            for (int z = b[4]; z <= b[5] + 1; z++) { // +1: проход для строителя
                BlockPos floor = corner.offset(x, -1, z);
                if (!level.isLoaded(floor) || !level.getBlockState(floor).isFaceSturdy(level, floor, Direction.UP)) {
                    return false;
                }
                for (int y = 0; y <= b[3]; y++) {
                    BlockState state = level.getBlockState(corner.offset(x, y, z));
                    if (!state.canBeReplaced() || !state.getFluidState().isEmpty()) return false;
                }
            }
        return true;
    }

    private boolean hasLogs(BlockPos pos) {
        if (!resident.level().getBlockState(pos).is(Blocks.BARREL)
                || !(resident.level().getBlockEntity(pos) instanceof Container container)) return false;
        for (int i = 0; i < container.getContainerSize(); i++) {
            if (planksFrom(container.getItem(i)) != null) return true;
        }
        return false;
    }

    private static ItemStack planksFrom(ItemStack log) {
        if (log.is(Items.OAK_LOG)) return new ItemStack(Items.OAK_PLANKS, 4);
        if (log.is(Items.SPRUCE_LOG)) return new ItemStack(Items.SPRUCE_PLANKS, 4);
        if (log.is(Items.BIRCH_LOG)) return new ItemStack(Items.BIRCH_PLANKS, 4);
        return null;
    }

    private int plankSlot() {
        SimpleContainer inv = resident.getInventory();
        for (int i = 0; i < inv.getContainerSize(); i++) {
            ItemStack stack = inv.getItem(i);
            if (stack.is(Items.OAK_PLANKS) || stack.is(Items.SPRUCE_PLANKS) || stack.is(Items.BIRCH_PLANKS)) return i;
        }
        return -1;
    }

    /** Точка, где стоит строитель: у бочки или перед дверью снаружи. */
    private BlockPos standPos() {
        return barrel != null ? barrel : origin.offset(Blueprint.stand(kind));
    }

    @Override
    public boolean canContinueToUse() {
        return place != null && ticks < 300 && !resident.level().isNight() && resident.hurtTime == 0;
    }

    @Override
    public boolean requiresUpdateEveryTick() { return true; }

    @Override
    public void start() { ticks = 0; }

    @Override
    public void stop() {
        place = null;
        resident.getNavigation().stop();
    }

    @Override
    public void tick() {
        if (place == null) return;
        BlockPos stand = standPos();
        // до дальних углов дома строитель дотягивается от двери
        double reach = barrel != null ? 6 : 9;
        if (resident.blockPosition().distSqr(stand) > reach) {
            if (ticks++ % 20 == 0) {
                resident.getNavigation().moveTo(stand.getX() + 0.5, stand.getY(), stand.getZ() + 0.5, 0.8);
            }
            return;
        }
        resident.getNavigation().stop();
        resident.getLookControl().setLookAt(place.getX() + 0.5, place.getY() + 0.5, place.getZ() + 0.5);
        if (++ticks % 15 != 0) return;
        resident.swing(InteractionHand.MAIN_HAND);
        if (barrel != null) takeLog();
        else placeBlock();
        place = null;
    }

    private void takeLog() {
        if (!(resident.level().getBlockEntity(barrel) instanceof Container container)) return;
        for (int i = 0; i < container.getContainerSize(); i++) {
            ItemStack planks = planksFrom(container.getItem(i));
            if (planks == null) continue;
            if (!resident.getInventory().canAddItem(planks)) return;
            int logs = Math.min(8, container.getItem(i).getCount());
            planks.setCount(logs * 4);
            container.removeItem(i, logs);
            ItemStack rest = resident.getInventory().addItem(planks);
            if (!rest.isEmpty()) resident.spawnAtLocation(rest);
            return;
        }
    }

    private void placeBlock() {
        int slot = plankSlot();
        Level level = resident.level();
        if (slot < 0 || !level.getBlockState(place).canBeReplaced()) return;
        BlockState state = Blueprint.state(level, wanted);
        // не замуровывать тех, кто стоит на этом месте
        if (!level.isUnobstructed(state, place, CollisionContext.empty())) return;
        level.setBlock(place, state, Blueprint.FLAGS);
        resident.getInventory().removeItem(slot, 1);
    }
}

package dev.livingrealms;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.Container;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.SimpleContainer;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.GameRules;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.shapes.CollisionContext;

import java.util.ArrayList;
import java.util.EnumSet;
import java.util.List;

/**
 * Строит дом 5x5 из досок. Прогресс не хранится: следующий блок это первое пустое
 * место в чертеже, поэтому строитель сам чинит повреждённые стены и крышу.
 */
public class BuildGoal extends Goal {
    private static final List<BlockPos> BLUEPRINT = blueprint();

    private final Resident resident;
    private BlockPos place;  // куда ставить блок
    private BlockPos barrel; // откуда взять бревно
    private BlockPos origin; // угол дома, над которым идёт работа
    private int ticks;
    private long nextSearch;

    public BuildGoal(Resident resident) {
        this.resident = resident;
        setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK));
    }

    private static List<BlockPos> blueprint() {
        List<BlockPos> blocks = new ArrayList<>();
        for (int y = 0; y < 3; y++)
            for (int x = 0; x < 5; x++)
                for (int z = 0; z < 5; z++) {
                    boolean wall = x == 0 || x == 4 || z == 0 || z == 4;
                    boolean door = z == 0 && x == 2 && y < 2;
                    if (wall && !door) blocks.add(new BlockPos(x, y, z));
                }
        for (int x = 0; x < 5; x++)
            for (int z = 0; z < 5; z++) blocks.add(new BlockPos(x, 3, z));
        return List.copyOf(blocks);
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

        // сначала чинить готовые дома
        for (long house : registry.houses()) {
            BlockPos pos = BlockPos.of(house);
            if (pos.closerThan(resident.home(), 24) && pickMissing(pos)) break;
        }
        if (place == null) {
            // новый дом, только если кому-то поблизости негде спать
            if (resident.site() == null && someoneHomeless(registry)) resident.setSite(findSite());
            BlockPos site = resident.site();
            if (site != null && !pickMissing(site)) {
                registry.addHouse(site.asLong());
                resident.setSite(null);
            }
        }
        if (place == null) return false; // строить нечего
        if (plankSlot() >= 0) return true;

        barrel = BlockPos.findClosestMatch(resident.home(), 16, 5, this::hasLogs).orElse(null);
        return barrel != null;
    }

    private boolean pickMissing(BlockPos house) {
        for (BlockPos offset : BLUEPRINT) {
            BlockPos pos = house.offset(offset);
            if (resident.level().getBlockState(pos).canBeReplaced()) {
                origin = house;
                place = pos;
                return true;
            }
        }
        return false;
    }

    private boolean someoneHomeless(ResidentRegistry registry) {
        for (long house : registry.houses()) {
            BlockPos inside = BlockPos.of(house).offset(2, 0, 2);
            // есть свободное место: его скоро займут, новый дом пока не нужен
            if (inside.closerThan(resident.home(), 24) && registry.occupants(inside) < 2) return false;
        }
        return !resident.level().getEntitiesOfClass(Resident.class, resident.getBoundingBox().inflate(32),
                r -> r.isAlive() && !r.isChild() && r.social().bed == null).isEmpty();
    }

    private BlockPos findSite() {
        BlockPos home = resident.home();
        for (BlockPos pos : BlockPos.withinManhattan(home, 12, 2, 12)) {
            if (Math.max(Math.abs(pos.getX() - home.getX()), Math.abs(pos.getZ() - home.getZ())) >= 6
                    && isFree(pos)) return pos.immutable();
        }
        return null;
    }

    private boolean isFree(BlockPos origin) {
        Level level = resident.level();
        for (int x = 0; x < 5; x++)
            for (int z = -1; z < 5; z++) { // z = -1: место перед дверью
                BlockPos floor = origin.offset(x, -1, z);
                if (!level.getBlockState(floor).isFaceSturdy(level, floor, Direction.UP)) return false;
                for (int y = 0; y < 4; y++) {
                    BlockState state = level.getBlockState(origin.offset(x, y, z));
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
        return barrel != null ? barrel : origin.offset(2, 0, -1);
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
            container.removeItem(i, 1);
            ItemStack rest = resident.getInventory().addItem(planks);
            if (!rest.isEmpty()) resident.spawnAtLocation(rest);
            return;
        }
    }

    private void placeBlock() {
        int slot = plankSlot();
        Level level = resident.level();
        if (slot < 0 || !level.getBlockState(place).canBeReplaced()) return;
        ItemStack stack = resident.getInventory().getItem(slot);
        BlockState state = ((BlockItem) stack.getItem()).getBlock().defaultBlockState();
        // не замуровывать тех, кто стоит на этом месте
        if (!level.isUnobstructed(state, place, CollisionContext.empty())) return;
        level.setBlockAndUpdate(place, state);
        resident.getInventory().removeItem(slot, 1);
    }
}

package dev.livingrealms;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.tags.BlockTags;
import net.minecraft.tags.ItemTags;
import net.minecraft.world.Container;
import net.minecraft.world.SimpleContainer;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.GameRules;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.*;
import net.minecraft.world.level.block.state.BlockState;

import java.util.EnumSet;
import java.util.HashSet;
import java.util.Set;
import java.util.function.Predicate;

/** Дневные дела: добыть ресурс, сдать излишки на склад (бочку), взять еду. */
public class WorkGoal extends Goal {
    private enum Task { CHOP, HARVEST, DEPOSIT, TAKE_FOOD }

    private final Resident resident;
    private Task task;
    private BlockPos target;
    private int ticks;
    private long nextSearch;
    private final Set<BlockPos> unreachable = new HashSet<>();

    public WorkGoal(Resident resident) {
        this.resident = resident;
        setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK));
    }

    @Override
    public boolean canUse() {
        if (Life.isEvening(resident.level())) return false;
        if (resident.isHired()) return false;
        Level level = resident.level();
        if (resident.home() == null || level.isNight() || resident.energy() < 15
                || level.getGameTime() < nextSearch) return false;
        nextSearch = level.getGameTime() + 100 + resident.getRandom().nextInt(40);

        SimpleContainer inv = resident.getInventory();
        if (resident.hunger() <= 60 && inv.countItem(Items.BREAD) == 0
                && plan(Task.TAKE_FOOD, pos -> barrelHasBread(pos))) return true;

        if (inv.countItem(Items.WHEAT) >= 6
                && plan(Task.DEPOSIT, pos -> level.getBlockState(pos).is(Blocks.BARREL))) return true;

        int logs = 0;
        for (ItemStack stack : inv.getItems()) if (stack.is(ItemTags.LOGS)) logs += stack.getCount();
        if (resident.profession() != Profession.TRADER && (logs >= 8 || inv.countItem(Items.BREAD) > 4)
                && plan(Task.DEPOSIT, pos -> level.getBlockState(pos).is(Blocks.BARREL))) return true;

        if (resident.isChild() || !level.getGameRules().getBoolean(GameRules.RULE_MOBGRIEFING)) return false;
        return switch (resident.profession()) {
            case LUMBERJACK -> plan(Task.CHOP, this::isTree);
            case FARMER -> plan(Task.HARVEST, this::isRipeWheat);
            case BUILDER -> false; // стройкой занимается BuildGoal
            case TRADER -> false;  // торговлей занимается TradeGoal
            case BAKER, CARPENTER, MINER, SMITH -> false; // работают на станках, CraftGoal
        };
    }

    private boolean plan(Task newTask, Predicate<BlockPos> matches) {
        BlockPos found = BlockPos.findClosestMatch(resident.home(), 32, 8,
                pos -> !unreachable.contains(pos) && matches.test(pos)).orElse(null);
        if (found == null) return false;
        task = newTask;
        target = found.immutable();
        return true;
    }

    private boolean isRipeWheat(BlockPos pos) {
        BlockState state = resident.level().getBlockState(pos);
        return state.is(Blocks.WHEAT) && ((CropBlock) state.getBlock()).isMaxAge(state);
    }

    /** Только природные дуб, ель и берёза: брёвна на земле с настоящей листвой. */
    private boolean isTree(BlockPos pos) {
        Level level = resident.level();
        BlockState base = level.getBlockState(pos);
        if (sapling(base) == null || !level.getBlockState(pos.below()).is(BlockTags.DIRT)) return false;
        BlockPos top = pos;
        while (level.getBlockState(top.above()).is(base.getBlock()) && top.getY() - pos.getY() < 10) {
            top = top.above();
        }
        for (Direction side : Direction.values()) {
            BlockState near = level.getBlockState(top.relative(side));
            if (near.getBlock() instanceof LeavesBlock && !near.getValue(LeavesBlock.PERSISTENT)) return true;
        }
        return false;
    }

    private static Block sapling(BlockState log) {
        if (log.is(Blocks.OAK_LOG)) return Blocks.OAK_SAPLING;
        if (log.is(Blocks.SPRUCE_LOG)) return Blocks.SPRUCE_SAPLING;
        if (log.is(Blocks.BIRCH_LOG)) return Blocks.BIRCH_SAPLING;
        return null;
    }

    private boolean barrelHasBread(BlockPos pos) {
        return resident.level().getBlockState(pos).is(Blocks.BARREL)
                && resident.level().getBlockEntity(pos) instanceof Container barrel
                && barrel.countItem(Items.BREAD) > 0;
    }

    @Override
    public boolean canContinueToUse() {
        return target != null && ticks < 300 && !resident.level().isNight() && resident.hurtTime == 0;
    }

    @Override
    public boolean requiresUpdateEveryTick() { return true; }

    @Override
    public void start() { ticks = 0; }

    @Override
    public void stop() {
        // не дошёл: не пробовать эту же цель снова и снова
        if (target != null && ticks >= 300) {
            if (unreachable.size() > 20) unreachable.clear();
            unreachable.add(target);
        }
        target = null;
        resident.getNavigation().stop();
    }

    @Override
    public void tick() {
        if (target == null) return;
        resident.getLookControl().setLookAt(target.getX() + 0.5, target.getY() + 0.5, target.getZ() + 0.5);
        if (resident.blockPosition().distSqr(target) > 6) {
            if (ticks++ % 20 == 0) {
                resident.getNavigation().moveTo(target.getX() + 0.5, target.getY(), target.getZ() + 0.5, 0.8);
            }
            return;
        }
        resident.getNavigation().stop();
        if (++ticks % 20 != 0) return;
        resident.swing(net.minecraft.world.InteractionHand.MAIN_HAND);
        switch (task) {
            case CHOP -> chop();
            case HARVEST -> harvest();
            case DEPOSIT -> deposit();
            case TAKE_FOOD -> takeFood();
        }
        target = null;
    }

    private void chop() {
        if (!isTree(target)) return;
        Level level = resident.level();
        BlockState base = level.getBlockState(target);
        BlockPos pos = target;
        while (level.getBlockState(pos).is(base.getBlock()) && pos.getY() - target.getY() <= 10) {
            ItemStack log = new ItemStack(base.getBlock());
            level.destroyBlock(pos, false, resident);
            ItemStack rest = resident.getInventory().addItem(log);
            if (!rest.isEmpty()) Block.popResource(level, pos, rest); // не влезло: падает на землю
            pos = pos.above();
        }
        level.setBlockAndUpdate(target, sapling(base).defaultBlockState());
    }

    private void harvest() {
        if (!isRipeWheat(target)) return;
        SimpleContainer inv = resident.getInventory();
        if (!inv.canAddItem(new ItemStack(Items.WHEAT))) return;
        resident.level().setBlockAndUpdate(target, Blocks.WHEAT.defaultBlockState()); // сразу засеять
        inv.addItem(new ItemStack(Items.WHEAT));
        boolean hasOven = BlockPos.findClosestMatch(resident.home(), 32, 6,
                pos -> resident.level().getBlockState(pos).is(Blocks.SMOKER)).isPresent();
        if (!hasOven && inv.countItem(Items.WHEAT) >= 3) {
            inv.removeItemType(Items.WHEAT, 3);
            inv.addItem(new ItemStack(Items.BREAD));
        }
    }

    private void deposit() {
        if (!(resident.level().getBlockEntity(target) instanceof Container barrel)) return;
        ResidentRegistry.get((net.minecraft.server.level.ServerLevel) resident.level()).addMarket(target.asLong());
        SimpleContainer inv = resident.getInventory();
        int keepBread = 4;
        for (ItemStack stack : inv.getItems()) {
            if (stack.is(ItemTags.LOGS) || stack.is(Items.WHEAT)) {
                move(stack, stack.getCount(), barrel);
            } else if (stack.is(Items.BREAD)) {
                int kept = Math.min(keepBread, stack.getCount());
                keepBread -= kept;
                move(stack, stack.getCount() - kept, barrel);
            }
        }
        inv.setChanged();
    }

    static void move(ItemStack from, int amount, Container to) {
        for (int i = 0; i < to.getContainerSize() && amount > 0; i++) {
            ItemStack slot = to.getItem(i);
            if (slot.isEmpty()) {
                to.setItem(i, from.split(amount));
                return;
            }
            if (ItemStack.isSameItemSameComponents(slot, from)) {
                int n = Math.min(amount, slot.getMaxStackSize() - slot.getCount());
                slot.grow(n);
                from.shrink(n);
                amount -= n;
                to.setChanged();
            }
        }
    }

    private void takeFood() {
        if (!(resident.level().getBlockEntity(target) instanceof Container barrel)) return;
        int wanted = 3;
        for (int i = 0; i < barrel.getContainerSize() && wanted > 0; i++) {
            ItemStack slot = barrel.getItem(i);
            if (!slot.is(Items.BREAD)) continue;
            int n = Math.min(wanted, slot.getCount());
            if (!resident.getInventory().canAddItem(new ItemStack(Items.BREAD, n))) return;
            ItemStack rest = resident.getInventory().addItem(slot.split(n));
            slot.grow(rest.getCount());
            wanted -= n;
        }
        barrel.setChanged();
    }
}

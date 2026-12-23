package dev.livingrealms;

import net.minecraft.core.BlockPos;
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
    private long nextSearch, nextRepair, nextRetry;
    private Site.Work prep; // расчистка или подсыпка вместо обычного блока
    private long nextTown;
    private final java.util.Deque<Site.Work> streets = new java.util.ArrayDeque<>();
    private int credit;     // сколько блоков ещё оплачено последней доской
    private final java.util.Set<Blueprint.Kind> noRoom = java.util.EnumSet.noneOf(Blueprint.Kind.class);

    public BuildGoal(Resident resident) {
        this.resident = resident;
        setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK));
    }

    @Override
    public boolean canUse() {
        if (Life.isEvening(resident.level())) return false;
        if (resident.isHired()) return false;
        Level level = resident.level();
        if (resident.profession() != Profession.BUILDER || resident.home() == null || level.isNight()
                || resident.isChild() || resident.energy() < 15 || level.getGameTime() < nextSearch
                || !level.getGameRules().getBoolean(GameRules.RULE_MOBGRIEFING)) return false;
        nextSearch = level.getGameTime() + 5;

        ResidentRegistry registry = ResidentRegistry.get((ServerLevel) level);
        place = null;
        barrel = null;

        prep = null;
        if (level.getGameTime() >= nextRetry) { // местность могла измениться
            noRoom.clear();
            nextRetry = level.getGameTime() + 6000;
        }

        // между стройками изредка осматривать и чинить готовое
        if (resident.site() == null && level.getGameTime() >= nextRepair) {
            for (Blueprint.Kind type : Blueprint.Kind.values()) {
                for (long done : registry.built(type)) {
                    BlockPos pos = BlockPos.of(done);
                    if (place == null && pos.closerThan(resident.home(), 80)) pickMissing(pos, type);
                }
            }
            if (place == null) nextRepair = level.getGameTime() + 600;
        }
        if (place == null) {
            if (resident.site() == null) {
                Blueprint.Kind next = someoneHomeless(registry) ? Blueprint.Kind.HOUSE : nextPublic(registry);
                if (next != null && !noRoom.contains(next)) {
                    resident.social().siteKind = next;
                    resident.setSite(Site.find((ServerLevel) level, registry, resident.home(), next));
                    if (resident.site() == null) noRoom.add(next);
                }
            }
            BlockPos site = resident.site();
            if (site != null) {
                Blueprint.Kind type = resident.social().siteKind;
                prep = Site.next((ServerLevel) level, site, type);
                if (prep != null) {
                    origin = site;
                    kind = type;
                    place = prep.pos();
                    return true; // земляные работы досок не требуют
                }
                if (!pickMissing(site, type)) {
                    registry.addBuilt(type, site.asLong());
                    resident.setSite(null);
                    nextTown = 0;
                }
            } else {
                // строить нечего: дороги, фонари и стена
                if (streets.isEmpty() && level.getGameTime() >= nextTown) {
                    streets.addAll(Town.plan((ServerLevel) level, registry, resident.home()));
                    nextTown = level.getGameTime() + 400;
                }
                prep = streets.poll();
                if (prep != null) {
                    origin = null;
                    place = prep.pos();
                    return true;
                }
                nextSearch = level.getGameTime() + 100;
            }
        }
        if (place == null) return false; // строить нечего
        if (credit > 0 || plankSlot() >= 0) return true;

        barrel = BlockPos.findClosestMatch(resident.home(), 48, 8, this::hasLogs).orElse(null);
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
                    .anyMatch(o -> BlockPos.of(o).closerThan(resident.home(), 80));
            if (!exists) return type;
        }
        return null;
    }

    private boolean someoneHomeless(ResidentRegistry registry) {
        for (long house : registry.built(Blueprint.Kind.HOUSE)) {
            BlockPos inside = BlockPos.of(house).offset(Blueprint.BED);
            // есть свободное место: его скоро займут, новый дом пока не нужен
            if (inside.closerThan(resident.home(), 80) && registry.occupants(inside) < 2) return false;
        }
        return !resident.level().getEntitiesOfClass(Resident.class, resident.getBoundingBox().inflate(80),
                r -> r.isAlive() && !r.isChild() && r.social().bed == null).isEmpty();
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
        return barrel != null ? barrel : origin == null ? place : origin.offset(Blueprint.stand(kind));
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
        // не смог подойти за 8 секунд (склон, забор): работает оттуда, где стоит
        if (resident.blockPosition().distSqr(stand) > reach && ticks < 160) {
            if (ticks++ % 20 == 0) {
                resident.getNavigation().moveTo(stand.getX() + 0.5, stand.getY(), stand.getZ() + 0.5, 0.8);
            }
            return;
        }
        resident.getNavigation().stop();
        resident.getLookControl().setLookAt(place.getX() + 0.5, place.getY() + 0.5, place.getZ() + 0.5);
        if (++ticks % 5 != 0) return;
        resident.swing(InteractionHand.MAIN_HAND);
        if (prep != null) prepare();
        else if (barrel != null) takeLog();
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

    private void prepare() {
        Level level = resident.level();
        if (prep.state() != null) {
            if (level.isUnobstructed(prep.state(), prep.pos(), CollisionContext.empty())) level.setBlockAndUpdate(prep.pos(), prep.state());
            return;
        }
        // срубленное на площадке дерево идёт в дело
        if (level.getBlockState(prep.pos()).is(net.minecraft.tags.BlockTags.LOGS)) {
            resident.getInventory().addItem(new ItemStack(Items.OAK_PLANKS, 4));
        }
        level.destroyBlock(prep.pos(), false, resident);
    }

    private void placeBlock() {
        int slot = plankSlot();
        Level level = resident.level();
        if ((credit == 0 && slot < 0) || !level.getBlockState(place).canBeReplaced()) return;
        BlockState state = Blueprint.state(level, wanted);
        // не замуровывать тех, кто стоит на этом месте
        if (!level.isUnobstructed(state, place, CollisionContext.empty())) return;
        level.setBlock(place, state, Blueprint.FLAGS);
        if (credit == 0) {
            resident.getInventory().removeItem(slot, 1);
            credit = 4; // одна доска на четыре блока
        }
        credit--;
    }
}

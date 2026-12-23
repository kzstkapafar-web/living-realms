package dev.livingrealms;

import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.tags.ItemTags;
import net.minecraft.world.Container;
import net.minecraft.world.SimpleContainer;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.Blocks;

import java.util.EnumSet;
import java.util.function.Predicate;

/**
 * Торговец: берёт излишек из своей бочки, несёт в чужую, меняет хлеб на брёвна
 * (или наоборот) по цене, зависящей от запасов, и возвращается домой.
 */
public class TradeGoal extends Goal {
    private static final Predicate<ItemStack> BREAD = s -> s.is(Items.BREAD);
    private static final Predicate<ItemStack> LOGS = s -> s.is(ItemTags.LOGS);

    private final Resident resident;
    private BlockPos target;
    private int ticks;
    private long nextSearch;

    public TradeGoal(Resident resident) {
        this.resident = resident;
        setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK));
    }

    private boolean hasCargo() {
        SimpleContainer inv = resident.getInventory();
        return count(inv, LOGS) >= 4 || count(inv, BREAD) >= 6;
    }

    @Override
    public boolean canUse() {
        if (resident.isHired()) return false;
        ServerLevel level = (ServerLevel) resident.level();
        if (resident.profession() != Profession.TRADER || resident.isChild() || resident.home() == null
                || level.isNight() || resident.energy() < 15 || level.getGameTime() < nextSearch) return false;
        nextSearch = level.getGameTime() + 200;

        BlockPos own = BlockPos.findClosestMatch(resident.home(), 16, 5,
                pos -> level.getBlockState(pos).is(Blocks.BARREL)).orElse(null);
        if (own == null) return false;
        ResidentRegistry registry = ResidentRegistry.get(level);
        registry.addMarket(own.asLong());

        if (resident.social().returning) {
            target = own;
            return true;
        }
        if (!hasCargo()) {
            target = own; // идти за грузом
            return level.getBlockEntity(own) instanceof Container c && (count(c, BREAD) >= 14 || count(c, LOGS) > 16);
        }
        for (long market : registry.markets()) {
            BlockPos pos = BlockPos.of(market);
            double distance = pos.distSqr(resident.home());
            // чужой рынок: от 40 до 160 блоков и в загруженной местности
            if (distance > 40 * 40 && distance < 160 * 160 && level.isLoaded(pos)
                    && level.getBlockState(pos).is(Blocks.BARREL)
                    && !registry.atWar(resident.social().faction, registry.factionAt(pos))) {
                target = pos;
                return true;
            }
        }
        target = own; // торговать не с кем: вернуть груз
        resident.social().returning = true;
        return true;
    }

    @Override
    public boolean canContinueToUse() {
        return target != null && ticks < 1800 && !resident.level().isNight() && resident.hurtTime == 0
                && resident.level().isLoaded(target);
    }

    @Override
    public boolean requiresUpdateEveryTick() { return true; }

    @Override
    public void start() { ticks = 0; }

    @Override
    public void stop() {
        target = null;
        resident.getNavigation().stop();
    }

    @Override
    public void tick() {
        if (target == null) return;
        ticks++;
        if (resident.blockPosition().distSqr(target) > 6) {
            if (ticks % 20 == 1) {
                resident.walkTowards(target);
            }
            return;
        }
        if (resident.level().getBlockEntity(target) instanceof Container barrel) {
            if (resident.social().returning) unload(barrel);
            else if (!hasCargo()) load(barrel);
            else exchange(barrel);
        }
        target = null;
    }

    private void load(Container barrel) {
        if (count(barrel, BREAD) >= 14) transfer(barrel, resident.getInventory(), BREAD, Math.min(16, count(barrel, BREAD) - 8));
        else if (count(barrel, LOGS) > 16) transfer(barrel, resident.getInventory(), LOGS, 16);
        resident.social().returning = false;
    }

    private void unload(Container barrel) {
        SimpleContainer inv = resident.getInventory();
        transfer(inv, barrel, LOGS, count(inv, LOGS));
        transfer(inv, barrel, BREAD, Math.max(0, count(inv, BREAD) - 2));
        resident.social().returning = false;
    }

    /** Чем меньше товара на складе, тем он дороже. */
    private static double price(Container market, Predicate<ItemStack> goods) {
        return 64.0 / (count(market, goods) + 8);
    }

    private void exchange(Container market) {
        SimpleContainer inv = resident.getInventory();
        boolean sellBread = count(inv, BREAD) >= 6;
        Predicate<ItemStack> sell = sellBread ? BREAD : LOGS;
        Predicate<ItemStack> buy = sellBread ? LOGS : BREAD;
        int offered = count(inv, sell);
        double rate = price(market, sell) / price(market, buy);
        int wanted = Math.min(count(market, buy), (int) (offered * rate));
        if (wanted > 0) {
            // отдаём не больше, чем стоит полученное
            int paid = Math.min(offered, (int) Math.ceil(wanted / rate));
            transfer(inv, market, sell, paid);
            transfer(market, inv, buy, wanted);
            resident.social().remember("Выгодно поменял товар в соседнем поселении");
        }
        resident.social().returning = true;
    }

    private static int count(Container container, Predicate<ItemStack> goods) {
        int total = 0;
        for (int i = 0; i < container.getContainerSize(); i++) {
            if (goods.test(container.getItem(i))) total += container.getItem(i).getCount();
        }
        return total;
    }

    /** Переносит до amount предметов; что не влезло, остаётся на месте. */
    private static void transfer(Container from, Container to, Predicate<ItemStack> goods, int amount) {
        for (int i = 0; i < from.getContainerSize() && amount > 0; i++) {
            ItemStack stack = from.getItem(i);
            if (!goods.test(stack)) continue;
            int before = stack.getCount();
            WorkGoal.move(stack, Math.min(amount, before), to);
            amount -= before - stack.getCount();
        }
        from.setChanged();
        to.setChanged();
    }
}

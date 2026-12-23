package dev.livingrealms;

import net.minecraft.core.BlockPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.StringTag;
import net.minecraft.nbt.Tag;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.item.Items;

import java.util.List;
import java.util.UUID;

/** Отношения, семья, жильё и память одного жителя. */
public class Social {
    private static final int FRIEND = 15, LOVE = 30, DAY = 24000, MAX_NEIGHBOURS = 8;

    private CompoundTag relations = new CompoundTag(); // uuid -> симпатия
    private ListTag memory = new ListTag();
    UUID partner;
    BlockPos bed;
    String parents = ""; // общий ключ у братьев и сестёр
    int childTicks;      // > 0 пока ребёнок
    long lastChild;
    boolean returning;   // торговец идёт домой
    Blueprint.Kind siteKind = Blueprint.Kind.HOUSE; // что сейчас строится
    int faction;         // 0 = ещё не выбрана
    UUID owner;          // игрок, нанявший жителя
    Order order = Order.HOME;

    int quest = -1; // номер поручения для игрока

    /** Случайное воспоминание, которое не стыдно пересказать; чужие слухи дальше не идут. */
    String gossip(Resident self) {
        java.util.List<String> own = new java.util.ArrayList<>();
        for (int i = 0; i < memory.size(); i++) {
            if (!memory.getString(i).startsWith("Слышал")) own.add(memory.getString(i));
        }
        return own.isEmpty() ? null : own.get(self.getRandom().nextInt(own.size()));
    }

    void befriend(Resident other) {
        String key = other.residentId() == null ? null : other.residentId().toString();
        if (key != null) relations.putInt(key, Math.min(100, relations.getInt(key) + 3));
    }

    void remember(String event) {
        if (!memory.isEmpty() && memory.getString(memory.size() - 1).equals(event)) return;
        memory.add(StringTag.valueOf(event));
        while (memory.size() > 8) memory.remove(0);
    }

    String memories() {
        if (memory.isEmpty()) return "Пока ничего особенного.";
        StringBuilder text = new StringBuilder();
        for (int i = 0; i < memory.size(); i++) text.append("\n- ").append(memory.getString(i));
        return text.toString();
    }

    /** Вызывается раз в 200 тиков. */
    void tick(Resident self) {
        ServerLevel level = (ServerLevel) self.level();
        ResidentRegistry registry = ResidentRegistry.get(level);
        if (partner != null && registry.isDead(partner)) partner = null;
        if (bed == null) claimBed(self, registry);
        if (faction == 0) joinFaction(self, registry);
        for (String news : registry.diplomacy(level.getDayTime() / 24000, self.getRandom())) {
            Resident.announce(level, news);
        }

        List<Resident> near = level.getEntitiesOfClass(Resident.class, self.getBoundingBox().inflate(4),
                other -> other != self && other.isAlive() && other.residentId() != null);
        for (Resident other : near) {
            String key = other.residentId().toString();
            int before = relations.getInt(key);
            int now = Math.min(100, before + (other.temperament() == self.temperament() ? 2 : 1));
            relations.putInt(key, now);
            if (before < FRIEND && now >= FRIEND) self.social().remember("Подружился с " + name(other));
            if (now >= LOVE) marry(self, other);
            if (other.residentId().equals(partner)) tryChild(self, other);
        }
    }

    /** Примкнуть к соседям или основать новое поселение. */
    private void joinFaction(Resident self, ResidentRegistry registry) {
        for (Resident other : self.level().getEntitiesOfClass(Resident.class, self.getBoundingBox().inflate(48),
                r -> r != self && r.isAlive() && r.social().faction != 0)) {
            faction = other.social().faction;
            break;
        }
        if (faction == 0) faction = registry.createFaction();
        remember("Теперь я из поселения " + registry.factionName(faction));
        self.store(true);
    }

    private void claimBed(Resident self, ResidentRegistry registry) {
        for (long house : registry.built(Blueprint.Kind.HOUSE)) {
            BlockPos inside = BlockPos.of(house).offset(Blueprint.BED);
            if (inside.closerThan(self.home(), 80) && registry.occupants(inside) < 2) {
                bed = inside;
                remember("Получил свой дом");
                self.store(true); // чтобы место сразу считалось занятым
                return;
            }
        }
    }

    private void marry(Resident self, Resident other) {
        Social theirs = other.social();
        if (partner != null || theirs.partner != null || childTicks > 0 || theirs.childTicks > 0) return;
        if (!parents.isEmpty() && parents.equals(theirs.parents)) return; // не брат и сестра
        if (parents.contains(other.residentId().toString())
                || theirs.parents.contains(self.residentId().toString())) return;
        partner = other.residentId();
        theirs.partner = self.residentId();
        // съезжаются только туда, где не станет тесно
        ResidentRegistry registry = ResidentRegistry.get((ServerLevel) self.level());
        if (theirs.bed != null && registry.occupants(theirs.bed) < 2) bed = theirs.bed;
        else if (bed != null && registry.occupants(bed) < 2) theirs.bed = bed;
        remember("Создал семью: " + name(other));
        theirs.remember("Создал семью: " + name(self));
        self.store(true);
        other.store(true);
    }

    private void tryChild(Resident self, Resident other) {
        long now = self.level().getGameTime();
        // ребёнка заводит только один из пары, чтобы не было двойного броска
        if (self.residentId().compareTo(other.residentId()) > 0) return;
        if (bed == null || self.hunger() < 70 || other.hunger() < 70
                || self.getInventory().countItem(Items.BREAD) + other.getInventory().countItem(Items.BREAD) < 2
                || (lastChild != 0 && now - lastChild < DAY)) return;
        if (self.level().getEntitiesOfClass(Resident.class, self.getBoundingBox().inflate(32)).size()
                >= MAX_NEIGHBOURS) return;

        Resident child = LivingRealms.RESIDENT.get()
                .spawn((ServerLevel) self.level(), self.blockPosition(), MobSpawnType.BREEDING);
        if (child == null) return;
        lastChild = now;
        other.social().lastChild = now;
        child.social().faction = faction;
        child.becomeChild(self.home(), bed, self.residentId() + "+" + other.residentId());
        registry(self).chronicle("Родился " + name(child) + ", поселение " + registry(self).factionName(faction));
        remember("Родился ребёнок: " + name(child));
        other.social().remember("Родился ребёнок: " + name(child));
    }

    private static ResidentRegistry registry(Resident resident) {
        return ResidentRegistry.get((ServerLevel) resident.level());
    }

    private static String name(Resident resident) {
        return resident.getName().getString();
    }

    void save(CompoundTag tag) {
        tag.put("relations", relations.copy());
        tag.put("memory", memory.copy());
        if (partner != null) tag.putUUID("partner", partner);
        if (bed != null) tag.putLong("bed", bed.asLong());
        tag.putString("parents", parents);
        tag.putInt("childTicks", childTicks);
        tag.putLong("lastChild", lastChild);
        tag.putBoolean("returning", returning);
        tag.putString("siteKind", siteKind.name());
        tag.putInt("faction", faction);
        tag.putInt("quest", quest);
        if (owner != null) tag.putUUID("owner", owner);
        tag.putString("order", order.name());
    }

    void load(CompoundTag tag) {
        relations = tag.getCompound("relations");
        memory = tag.getList("memory", Tag.TAG_STRING);
        partner = tag.hasUUID("partner") ? tag.getUUID("partner") : null;
        bed = tag.contains("bed") ? BlockPos.of(tag.getLong("bed")) : null;
        parents = tag.getString("parents");
        childTicks = tag.getInt("childTicks");
        lastChild = tag.getLong("lastChild");
        returning = tag.getBoolean("returning");
        siteKind = tag.contains("siteKind") ? Blueprint.Kind.valueOf(tag.getString("siteKind")) : Blueprint.Kind.HOUSE;
        faction = tag.getInt("faction");
        quest = tag.contains("quest") ? tag.getInt("quest") : -1;
        owner = tag.hasUUID("owner") ? tag.getUUID("owner") : null;
        order = tag.contains("order") ? Order.valueOf(tag.getString("order")) : Order.HOME;
    }
}

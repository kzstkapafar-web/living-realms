package dev.livingrealms;

import net.minecraft.core.BlockPos;
import net.minecraft.core.HolderLookup;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.StringTag;
import net.minecraft.nbt.Tag;
import net.minecraft.util.RandomSource;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.saveddata.SavedData;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;

/** Записи обо всех жителях мира: живут отдельно от сущностей. */
public class ResidentRegistry extends SavedData {
    private final CompoundTag residents;

    private long[] houses;
    private long[] markets = new long[0]; // бочки поселений
    private CompoundTag factions = new CompoundTag(); // id -> {name, reputation}
    private CompoundTag relations = new CompoundTag(); // "1-2" -> от -100 до 100, "1-2w" -> идёт ли война
    private long lastDay = -1;
    private ListTag history = new ListTag(); // летопись мира

    private long lastArrival = -1;

    /** Не чаще раза в три игровых дня и не больше шести поселений. */
    public boolean readyForArrival(long now) {
        return factions.size() < 6 && (lastArrival < 0 || now - lastArrival > 72000);
    }

    public void arrived(long now) {
        lastArrival = now;
        setDirty();
    }

    public void chronicle(String event) {
        history.add(StringTag.valueOf(event));
        while (history.size() > 50) history.remove(0);
        setDirty();
    }

    public String history() {
        if (history.isEmpty()) return "Летопись пока пуста.";
        StringBuilder text = new StringBuilder("Летопись:");
        for (int i = 0; i < history.size(); i++) text.append("\n- ").append(history.getString(i));
        return text.toString();
    }

    public int factionAt(BlockPos pos) {
        for (String key : residents.getAllKeys()) {
            CompoundTag r = residents.getCompound(key);
            if (r.getBoolean("alive") && BlockPos.of(r.getLong("home")).closerThan(pos, 24)) {
                return r.getInt("faction");
            }
        }
        return 0;
    }
    private static final String[] FACTIONS = {"Речной Дол", "Дубовый Край", "Каменный Брод", "Янтарный Холм"};

    private ResidentRegistry(CompoundTag residents, long[] houses) {
        this.residents = residents;
        this.houses = houses;
    }

    private long[] wells = new long[0];

    long[] built(Blueprint.Kind kind) {
        return (kind == Blueprint.Kind.HOUSE ? houses : wells).clone();
    }

    void addBuilt(Blueprint.Kind kind, long origin) {
        if (kind == Blueprint.Kind.HOUSE) {
            addHouse(origin);
        } else if (Arrays.stream(wells).noneMatch(w -> w == origin)) {
            wells = Arrays.copyOf(wells, wells.length + 1);
            wells[wells.length - 1] = origin;
            setDirty();
        }
    }
    public long[] markets() { return markets.clone(); }

    private static String pair(int a, int b) {
        return Math.min(a, b) + "-" + Math.max(a, b);
    }

    public boolean atWar(int a, int b) {
        return a != 0 && b != 0 && a != b && relations.getBoolean(pair(a, b) + "w");
    }

    /** Меняет отношения; возвращает новость, если началась война или заключён мир. */
    public String changeRelation(int a, int b, int delta) {
        if (a == 0 || b == 0 || a == b) return null;
        String key = pair(a, b);
        int value = Math.max(-100, Math.min(100, relations.getInt(key) + delta));
        boolean war = relations.getBoolean(key + "w");
        relations.putInt(key, value);
        setDirty();
        String names = factionName(a) + " и " + factionName(b);
        if (!war && value <= -30) {
            relations.putBoolean(key + "w", true);
            chronicle("Война: " + names);
            return "Война: " + names + "!";
        }
        if (war && value >= 0) {
            relations.putBoolean(key + "w", false);
            chronicle("Мир: " + names);
            return "Мир: " + names + ".";
        }
        return null;
    }

    /** Раз в игровой день соседи ссорятся или мирятся. */
    public List<String> diplomacy(long day, RandomSource random) {
        List<String> news = new ArrayList<>();
        if (day == lastDay) return news;
        lastDay = day;
        setDirty();
        Map<Integer, BlockPos> camps = camps();
        for (int a : camps.keySet()) {
            for (int b : camps.keySet()) {
                if (a >= b || !camps.get(a).closerThan(camps.get(b), 160)) continue;
                // в войне усталость понемногу склоняет к миру
                int delta = atWar(a, b) ? 5 + random.nextInt(10) : random.nextInt(21) - 12;
                String event = changeRelation(a, b, delta);
                if (event != null) news.add(event);
            }
        }
        return news;
    }

    /** Один живой дом на каждое поселение. */
    private Map<Integer, BlockPos> camps() {
        Map<Integer, BlockPos> camps = new HashMap<>();
        for (String key : residents.getAllKeys()) {
            CompoundTag r = residents.getCompound(key);
            if (r.getBoolean("alive") && r.getInt("faction") != 0) {
                camps.putIfAbsent(r.getInt("faction"), BlockPos.of(r.getLong("home")));
            }
        }
        return camps;
    }

    public BlockPos enemyCamp(int faction, BlockPos from) {
        for (Map.Entry<Integer, BlockPos> camp : camps().entrySet()) {
            if (atWar(faction, camp.getKey()) && camp.getValue().closerThan(from, 160)) return camp.getValue();
        }
        return null;
    }

    /** Для команды проверки: поссорить все поселения. */
    public void warEverywhere() {
        for (int a = 1; a <= factions.size(); a++)
            for (int b = a + 1; b <= factions.size(); b++) changeRelation(a, b, -200);
    }

    public int createFaction() {
        int id = factions.size() + 1;
        CompoundTag faction = new CompoundTag();
        String name = FACTIONS[(id - 1) % FACTIONS.length];
        faction.putString("name", id > FACTIONS.length ? name + " " + id : name);
        faction.put("reputation", new CompoundTag());
        factions.put(String.valueOf(id), faction);
        chronicle("Основано поселение " + factionName(id));
        setDirty();
        return id;
    }

    public String factionName(int id) {
        return id == 0 ? "без поселения" : factions.getCompound(String.valueOf(id)).getString("name");
    }

    public int reputation(int faction, UUID player) {
        return factions.getCompound(String.valueOf(faction)).getCompound("reputation").getInt(player.toString());
    }

    public void changeReputation(int faction, UUID player, int delta) {
        if (faction == 0) return;
        CompoundTag scores = factions.getCompound(String.valueOf(faction)).getCompound("reputation");
        int value = Math.max(-100, Math.min(100, scores.getInt(player.toString()) + delta));
        scores.putInt(player.toString(), value);
        setDirty();
    }

    public void addMarket(long barrel) {
        if (Arrays.stream(markets).anyMatch(m -> m == barrel)) return;
        markets = Arrays.copyOf(markets, markets.length + 1);
        markets[markets.length - 1] = barrel;
        setDirty();
    }

    public void addHouse(long origin) {
        if (Arrays.stream(houses).anyMatch(h -> h == origin)) return;
        houses = Arrays.copyOf(houses, houses.length + 1);
        houses[houses.length - 1] = origin;
        setDirty();
    }

    /** Сколько живых взрослых спит в этом месте. */
    public int occupants(BlockPos bed) {
        int count = 0;
        for (String key : residents.getAllKeys()) {
            CompoundTag r = residents.getCompound(key);
            if (r.getBoolean("alive") && r.getInt("childTicks") == 0
                    && r.contains("bed") && r.getLong("bed") == bed.asLong()) count++;
        }
        return count;
    }

    public boolean isDead(UUID id) {
        return residents.contains(id.toString()) && !residents.getCompound(id.toString()).getBoolean("alive");
    }

    public static ResidentRegistry get(ServerLevel level) {
        return level.getServer().overworld().getDataStorage().computeIfAbsent(
                new SavedData.Factory<>(
                        () -> new ResidentRegistry(new CompoundTag(), new long[0]),
                        (tag, lookup) -> {
                            ResidentRegistry registry = new ResidentRegistry(
                                    tag.getCompound("residents"), tag.getLongArray("houses"));
                            registry.markets = tag.getLongArray("markets");
                            registry.wells = tag.getLongArray("wells");
                            registry.factions = tag.getCompound("factions");
                            registry.relations = tag.getCompound("relations");
                            registry.lastDay = tag.getLong("lastDay");
                            registry.history = tag.getList("history", Tag.TAG_STRING);
                            if (tag.contains("lastArrival")) registry.lastArrival = tag.getLong("lastArrival");
                            return registry;
                        }),
                "livingrealms_residents");
    }

    public CompoundTag read(UUID id) {
        return residents.getCompound(id.toString()).copy();
    }

    public void write(UUID id, CompoundTag data) {
        residents.put(id.toString(), data);
        setDirty();
    }

    @Override
    public CompoundTag save(CompoundTag tag, HolderLookup.Provider lookup) {
        tag.put("residents", residents.copy());
        tag.putLongArray("houses", houses.clone());
        tag.putLongArray("markets", markets.clone());
        tag.putLongArray("wells", wells.clone());
        tag.put("factions", factions.copy());
        tag.put("relations", relations.copy());
        tag.putLong("lastDay", lastDay);
        tag.put("history", history.copy());
        tag.putLong("lastArrival", lastArrival);
        return tag;
    }
}

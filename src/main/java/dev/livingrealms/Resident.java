package dev.livingrealms;

import net.minecraft.core.BlockPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.Tag;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.DifficultyInstance;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.SimpleContainer;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.*;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.*;
import net.minecraft.world.entity.ai.goal.target.NearestAttackableTargetGoal;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.entity.npc.InventoryCarrier;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.ServerLevelAccessor;

import java.util.UUID;

public class Resident extends PathfinderMob implements InventoryCarrier {
    private static final String[] NAMES = {"Ратибор", "Милана", "Добрыня", "Веслава", "Горислав", "Забава", "Мирон", "Ясна",
            "Всеволод", "Лада", "Ставр", "Рада", "Тихомир", "Злата", "Борислав", "Мила"};

    private final SimpleContainer inventory = new SimpleContainer(9);
    private UUID residentId;
    private Temperament temperament = Temperament.CURIOUS;
    private Profession profession = Profession.FARMER;
    private BlockPos home;
    private BlockPos site; // дом, который строит строитель
    private int hunger = 100; // 100 = сыт
    private int energy = 100;
    private boolean loaded;
    private final Social social = new Social();
    private final Life life = new Life();

    public Resident(EntityType<? extends Resident> type, Level level) {
        super(type, level);
        setCanPickUpLoot(true);
        ((net.minecraft.world.entity.ai.navigation.GroundPathNavigation) getNavigation()).setCanOpenDoors(true);
    }

    public static AttributeSupplier.Builder createAttributes() {
        return Mob.createMobAttributes()
                .add(Attributes.MAX_HEALTH, 20)
                .add(Attributes.MOVEMENT_SPEED, 0.3)
                .add(Attributes.ATTACK_DAMAGE, 3)
                .add(Attributes.FOLLOW_RANGE, 48);
    }

    public BlockPos home() { return home; }
    public BlockPos sleepPos() { return social.bed != null ? social.bed : home; }
    public UUID residentId() { return residentId; }
    public Temperament temperament() { return temperament; }
    public Social social() { return social; }
    public boolean isChild() { return social.childTicks > 0; }
    public boolean isHired() { return social.owner != null && social.order != Order.HOME; }

    void becomeChild(BlockPos camp, BlockPos bed, String parents) {
        home = camp;
        social.bed = bed;
        social.parents = parents;
        social.childTicks = 24000;
        inventory.clearContent(); // младенец не приносит хлеб из ниоткуда
        setScale(0.6);
        social.remember("Родился в этом поселении");
        store(true);
    }

    void settle(BlockPos camp, Profession job, int faction) {
        home = camp;
        profession = job;
        social.faction = faction;
        social.remember("Пришёл в эти земли с путниками");
        store(true);
    }

    private void setScale(double value) {
        getAttribute(Attributes.SCALE).setBaseValue(value);
    }
    public int energy() { return energy; }
    public int hunger() { return hunger; }
    public Profession profession() { return profession; }
    public BlockPos site() { return site; }
    public void setSite(BlockPos pos) { site = pos; }

    // без этого взмах рукой не анимируется
    @Override
    public void aiStep() {
        updateSwingTime();
        super.aiStep();
    }
    public void rest() { energy = Math.min(100, energy + 1); }

    @Override
    public SimpleContainer getInventory() { return inventory; }

    @Override
    protected void registerGoals() {
        goalSelector.addGoal(0, new FloatGoal(this));
        goalSelector.addGoal(1, new AvoidEntityGoal<>(this, Monster.class, 10f, 0.9, 1.2) {
            @Override public boolean canUse() { return temperament == Temperament.COWARD && !isHired() && super.canUse(); }
        });
        goalSelector.addGoal(1, new MeleeAttackGoal(this, 1.1, true) {
            @Override public boolean canUse() { return (temperament == Temperament.BRAVE || isHired()) && getHealth() >= 8 && super.canUse(); }
            @Override public boolean canContinueToUse() { return getHealth() >= 8 && super.canContinueToUse(); }
        });
        // трусы и раненые бегут от вражеских жителей
        goalSelector.addGoal(1, new AvoidEntityGoal<>(this, Resident.class, 12f, 0.9, 1.2, this::isFoe) {
            @Override public boolean canUse() {
                return ((temperament == Temperament.COWARD && !isHired()) || getHealth() < 8) && super.canUse();
            }
        });
        goalSelector.addGoal(3, new RaidGoal(this));
        goalSelector.addGoal(2, new CompanionGoal(this));
        goalSelector.addGoal(2, new SleepAtHomeGoal(this));
        goalSelector.addGoal(1, new OpenDoorGoal(this, true));
        goalSelector.addGoal(3, new SitGoal(this));
        goalSelector.addGoal(3, new CraftGoal(this));
        goalSelector.addGoal(3, new LeisureGoal(this));
        goalSelector.addGoal(3, new WorkGoal(this));
        goalSelector.addGoal(3, new BuildGoal(this));
        goalSelector.addGoal(3, new TradeGoal(this));
        goalSelector.addGoal(4, new Goal() { // не уходить слишком далеко от дома
            { setFlags(java.util.EnumSet.of(Flag.MOVE)); }
            @Override public boolean canUse() {
                return home != null && !isHired() && !blockPosition().closerThan(home, temperament.roamRadius);
            }
            @Override public boolean canContinueToUse() { return !getNavigation().isDone(); }
            @Override public void start() {
                getNavigation().moveTo(home.getX() + 0.5, home.getY(), home.getZ() + 0.5, 0.9);
            }
        });
        goalSelector.addGoal(5, new WaterAvoidingRandomStrollGoal(this, 0.7));
        goalSelector.addGoal(6, new LookAtPlayerGoal(this, Player.class, 6f));
        targetSelector.addGoal(1, new NearestAttackableTargetGoal<>(this, Monster.class, true) {
            @Override public boolean canUse() { return (temperament == Temperament.BRAVE || isHired()) && super.canUse(); }
        });
        addWarTargets();
        // храбрые прогоняют игрока, которого их поселение считает врагом
        targetSelector.addGoal(2, new NearestAttackableTargetGoal<>(this, Player.class, 10, true, false,
                target -> target instanceof Player player && !player.getUUID().equals(social.owner) && isEnemy(player)) {
            @Override public boolean canUse() {
                return temperament == Temperament.BRAVE && !isChild() && super.canUse();
            }
        });
    }

    boolean isFoe(LivingEntity entity) {
        return entity instanceof Resident other && other != this && !other.isChild()
                && level() instanceof ServerLevel server
                && ResidentRegistry.get(server).atWar(social.faction, other.social().faction);
    }

    /** Дальний путь поиск дорог не осилит, поэтому идём отрезками по 24 блока. */
    void walkTowards(BlockPos target) {
        double dx = target.getX() - getX(), dz = target.getZ() - getZ();
        double length = Math.sqrt(dx * dx + dz * dz);
        double step = length > 24 ? 24 / length : 1;
        double y = step < 1 ? getY() : target.getY();
        getNavigation().moveTo(getX() + dx * step, y, getZ() + dz * step, 0.9);
    }

    private void warLosses(DamageSource source) {
        if (loaded && level() instanceof ServerLevel server && source.getEntity() instanceof Resident killer) {
            announce(server, ResidentRegistry.get(server)
                    .changeRelation(social.faction, killer.social().faction, 8)); // потери толкают к миру
        }
    }

    static void announce(ServerLevel level, String news) {
        if (news != null) level.getServer().getPlayerList().broadcastSystemMessage(Component.literal(news), false);
    }

    private boolean isEnemy(Player player) {
        return level() instanceof ServerLevel server
                && ResidentRegistry.get(server).reputation(social.faction, player.getUUID()) <= -30;
    }

    private void addWarTargets() {
        targetSelector.addGoal(2, new NearestAttackableTargetGoal<>(this, Resident.class, 10, true, false, this::isFoe) {
            @Override public boolean canUse() {
                return (temperament == Temperament.BRAVE || isHired()) && !isChild() && super.canUse();
            }
        });
    }

    private void judge(DamageSource source, int delta) {
        if (loaded && level() instanceof ServerLevel server && source.getEntity() instanceof Player player) {
            ResidentRegistry.get(server).changeReputation(social.faction, player.getUUID(), delta);
            if (player.getUUID().equals(social.owner) && isEnemy(player)) social.owner = null; // уходит от хозяина
        }
    }

    @Override
    public boolean hurt(DamageSource source, float amount) {
        boolean damaged = super.hurt(source, amount);
        if (damaged) judge(source, -10);
        return damaged;
    }

    @Override
    public SpawnGroupData finalizeSpawn(ServerLevelAccessor level, DifficultyInstance difficulty,
                                        MobSpawnType reason, SpawnGroupData data) {
        create();
        return super.finalizeSpawn(level, difficulty, reason, data);
    }

    private void create() {
        residentId = UUID.randomUUID();
        temperament = Temperament.values()[random.nextInt(Temperament.values().length)];
        profession = Profession.values()[random.nextInt(Profession.values().length)];
        home = blockPosition();
        inventory.addItem(new ItemStack(Items.BREAD, 3));
        setCustomName(Component.literal(NAMES[random.nextInt(NAMES.length)]));
        setCustomNameVisible(true);
        loaded = true;
    }

    @Override
    protected void customServerAiStep() {
        super.customServerAiStep();
        if (!loaded) {
            if (residentId == null) create(); // появился через /summon
            else load();
        }
        if (tickCount % 240 == 0) hunger = Math.max(0, hunger - 1);
        if (tickCount % 200 == 0 && getPose() != Pose.SLEEPING) energy = Math.max(0, energy - 1);
        if (social.childTicks > 0 && --social.childTicks == 0) {
            setScale(1);
            social.bed = null; // взрослый ищет собственное жильё
            social.remember("Вырос");
        }
        if ((tickCount + getId()) % 200 == 0) social.tick(this);
        if ((tickCount + getId()) % 40 == 0) life.tick(this);
        if (tickCount % 20 == 0) {
            LivingEntity enemy = getTarget();
            if ((enemy instanceof Resident && !isFoe(enemy))
                    || (enemy instanceof Player player && !isEnemy(player))) setTarget(null);
        }
        if (tickCount % 100 == 0) {
            eat();
            store(true);
        }
    }

    private void eat() {
        if (hunger > (isChild() ? 90 : 60)) return;
        for (int i = 0; i < inventory.getContainerSize(); i++) {
            ItemStack stack = inventory.getItem(i);
            if (stack.is(Items.BREAD)) {
                stack.shrink(1);
                hunger = Math.min(100, hunger + 30);
                heal(4);
                return;
            }
        }
    }

    // жадный сам подбирает любой хлеб с земли
    @Override
    public boolean wantsToPickUp(ItemStack stack) {
        return temperament == Temperament.GREEDY && stack.is(Items.BREAD) && inventory.canAddItem(stack);
    }

    @Override
    protected void pickUpItem(ItemEntity item) {
        InventoryCarrier.pickUpItem(this, this, item);
    }

    @Override
    protected InteractionResult mobInteract(Player player, InteractionHand hand) {
        if (hand != InteractionHand.MAIN_HAND) return InteractionResult.PASS;
        if (level().isClientSide) return InteractionResult.SUCCESS;
        ItemStack held = player.getItemInHand(hand);
        ResidentRegistry registry = ResidentRegistry.get((ServerLevel) level());
        if (isEnemy(player) && !held.is(Items.BREAD)) {
            say(player, "Уходи. Здесь тебе не рады.");
            return InteractionResult.CONSUME;
        }
        boolean mine = player.getUUID().equals(social.owner);
        if (held.is(Items.EMERALD) && social.owner == null && !isChild()) {
            if (held.getCount() < 3) {
                say(player, "Моя служба стоит 3 изумруда.");
            } else {
                held.consume(3, player);
                social.owner = player.getUUID();
                social.order = Order.FOLLOW;
                social.remember("Поступил на службу к " + player.getName().getString());
                say(player, social.order.reply);
                store(true);
            }
        } else if (mine && held.isEmpty() && !player.isShiftKeyDown()) {
            social.order = Order.values()[(social.order.ordinal() + 1) % Order.values().length];
            say(player, social.order.reply);
            store(true);
        } else if (held.is(Items.BREAD) && inventory.canAddItem(held.copyWithCount(1))) {
            inventory.addItem(held.copyWithCount(1));
            held.consume(1, player);
            say(player, "Спасибо за хлеб!");
            registry.changeReputation(social.faction, player.getUUID(), 3);
            social.remember(player.getName().getString() + " угостил меня хлебом");
            eat();
        } else if (player.isShiftKeyDown()) {
            say(player, social.memories());
        } else {
            say(player, "Я " + profession.title + ", " + temperament.title + ". Сытость " + hunger + ", бодрость " + energy
                    + ", хлеба: " + inventory.countItem(Items.BREAD)
                    + ". Поселение: " + registry.factionName(social.faction)
                    + ", твоя репутация: " + registry.reputation(social.faction, player.getUUID()));
            Talk.menu(this, player);
        }
        return InteractionResult.CONSUME;
    }

    private void say(Player player, String text) {
        player.sendSystemMessage(Component.literal("<" + getName().getString() + "> " + text));
    }

    void store(boolean alive) {
        if (!loaded || !(level() instanceof ServerLevel server)) return;
        CompoundTag tag = new CompoundTag();
        tag.putString("name", getName().getString());
        tag.putString("temperament", temperament.name());
        tag.putString("profession", profession.name());
        tag.putInt("hunger", hunger);
        tag.putInt("energy", energy);
        tag.putLong("home", home.asLong());
        tag.putBoolean("alive", alive);
        if (site != null) tag.putLong("site", site.asLong());
        tag.put("inventory", inventory.createTag(registryAccess()));
        social.save(tag);
        ResidentRegistry.get(server).write(residentId, tag);
    }

    private void load() {
        loaded = true;
        CompoundTag tag = ResidentRegistry.get((ServerLevel) level()).read(residentId);
        if (!tag.contains("temperament")) { create(); return; }
        temperament = Temperament.valueOf(tag.getString("temperament"));
        profession = tag.contains("profession") ? Profession.valueOf(tag.getString("profession"))
                : Profession.values()[random.nextInt(Profession.values().length)];
        hunger = tag.getInt("hunger");
        energy = tag.getInt("energy");
        home = BlockPos.of(tag.getLong("home"));
        if (tag.contains("site")) site = BlockPos.of(tag.getLong("site"));
        inventory.fromTag(tag.getList("inventory", Tag.TAG_COMPOUND), registryAccess());
        setCustomName(Component.literal(tag.getString("name")));
        social.load(tag);
    }

    @Override
    public void addAdditionalSaveData(CompoundTag tag) {
        super.addAdditionalSaveData(tag);
        if (residentId != null) tag.putUUID("residentId", residentId);
        store(isAlive()); // умирающий не должен снова стать живым в записи
    }

    @Override
    public void readAdditionalSaveData(CompoundTag tag) {
        super.readAdditionalSaveData(tag);
        if (tag.hasUUID("residentId")) residentId = tag.getUUID("residentId");
    }

    @Override
    public void die(DamageSource source) {
        store(false);
        judge(source, -40);
        warLosses(source);
        if (loaded && level() instanceof ServerLevel server) {
            ResidentRegistry.get(server).chronicle("Погиб " + getName().getString() + " из поселения "
                    + ResidentRegistry.get(server).factionName(social.faction));
        }
        if (!level().isClientSide && loaded) {
            for (Resident other : level().getEntitiesOfClass(Resident.class, getBoundingBox().inflate(16),
                    r -> r != this && r.isAlive())) {
                other.social().remember("Видел гибель: " + getName().getString());
            }
        }
        super.die(source);
    }

    @Override
    public boolean removeWhenFarAway(double distance) { return false; }
}

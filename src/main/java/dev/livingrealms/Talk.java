package dev.livingrealms;

import net.minecraft.network.chat.ClickEvent;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.MutableComponent;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;

/** Диалог с игроком: кнопки в чате, поручения и торговля. */
final class Talk {
    private record Quest(Item item, String name, int amount, int reward) {}

    private static final Quest[] QUESTS = {
            new Quest(Items.BREAD, "хлеба", 8, 1), new Quest(Items.OAK_LOG, "дубовых брёвен", 16, 2),
            new Quest(Items.WHEAT, "пшеницы", 12, 2), new Quest(Items.IRON_INGOT, "железных слитков", 3, 3)};

    static void menu(Resident resident, net.minecraft.world.entity.player.Player player) {
        MutableComponent line = Component.literal("");
        String[][] buttons = {{"news", "Что нового?"}, {"quest", "Нужна помощь?"}, {"deliver", "Отдать заказ"},
                {"buy", "Купить 4 хлеба (1 изумруд)"}};
        for (String[] b : buttons) {
            line.append(Component.literal("[" + b[1] + "] ").withStyle(style -> style.withUnderlined(true)
                    .withClickEvent(new ClickEvent(ClickEvent.Action.RUN_COMMAND,
                            "/livingrealms talk " + resident.getId() + " " + b[0]))));
        }
        player.sendSystemMessage(line);
    }

    static void act(ServerPlayer player, int entityId, String action) {
        if (!(player.level().getEntity(entityId) instanceof Resident resident) || !resident.isAlive()
                || resident.distanceToSqr(player) > 8 * 8) return;
        ResidentRegistry registry = ResidentRegistry.get(player.serverLevel());
        Social social = resident.social();
        if (registry.reputation(social.faction, player.getUUID()) <= -30) {
            Life.say(resident, "Мне не о чем с тобой говорить.");
            return;
        }
        switch (action) {
            case "news" -> {
                String news = social.gossip(resident);
                Life.say(resident, news != null ? news : "Всё тихо, новостей нет.");
            }
            case "quest" -> {
                if (social.quest < 0) social.quest = resident.getRandom().nextInt(QUESTS.length);
                Quest q = QUESTS[social.quest];
                Life.say(resident, "Принеси мне " + q.amount + " " + q.name + ", заплачу изумрудами: " + q.reward + ".");
            }
            case "deliver" -> {
                if (social.quest < 0) {
                    Life.say(resident, "Я тебя ни о чём не просил.");
                    return;
                }
                Quest q = QUESTS[social.quest];
                if (player.getInventory().countItem(q.item) < q.amount) {
                    Life.say(resident, "Здесь не всё. Нужно " + q.amount + " " + q.name + ".");
                    return;
                }
                int left = q.amount;
                for (int i = 0; i < player.getInventory().getContainerSize() && left > 0; i++) {
                    if (player.getInventory().getItem(i).is(q.item)) {
                        left -= player.getInventory().removeItem(i, left).getCount();
                    }
                }
                player.getInventory().placeItemBackInInventory(new ItemStack(Items.EMERALD, q.reward));
                registry.changeReputation(social.faction, player.getUUID(), 8);
                social.remember(player.getName().getString() + " выручил меня");
                social.quest = -1;
                Life.say(resident, "Вот спасибо! Выручил.");
            }
            case "buy" -> {
                if (resident.getInventory().countItem(Items.BREAD) < 4) {
                    Life.say(resident, "Лишнего хлеба у меня нет.");
                } else if (player.getInventory().countItem(Items.EMERALD) < 1) {
                    Life.say(resident, "Сначала изумруд.");
                } else {
                    for (int i = 0; i < player.getInventory().getContainerSize(); i++) {
                        if (player.getInventory().getItem(i).is(Items.EMERALD)) {
                            player.getInventory().removeItem(i, 1);
                            break;
                        }
                    }
                    resident.getInventory().removeItemType(Items.BREAD, 4);
                    player.getInventory().placeItemBackInInventory(new ItemStack(Items.BREAD, 4));
                    Life.say(resident, "Свежий, бери.");
                }
            }
            default -> { }
        }
        resident.store(true);
    }
}

package dev.livingrealms;

import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;

import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;

/** Повседневные реакции: приветствия, тревога, разговоры. */
final class Life {
    private final Map<UUID, Long> greeted = new HashMap<>();
    private long quietUntil;

    static boolean isEvening(Level level) {
        long time = level.getDayTime() % 24000;
        return time >= 10500 && time < 13000;
    }

    static String pick(Resident resident, String... lines) {
        return lines[resident.getRandom().nextInt(lines.length)];
    }

    /** Реплику слышат игроки поблизости. */
    static void say(Resident speaker, String text) {
        Component line = Component.literal("<" + speaker.getName().getString() + "> " + text);
        for (Player player : speaker.level().players()) {
            if (player.distanceToSqr(speaker) < 12 * 12) player.sendSystemMessage(line);
        }
    }

    /** Вызывается раз в 40 тиков. */
    void tick(Resident self) {
        ServerLevel level = (ServerLevel) self.level();
        long now = level.getGameTime();
        if (self.isSleeping() || now < quietUntil) return;

        List<Monster> monsters = level.getEntitiesOfClass(Monster.class, self.getBoundingBox().inflate(8),
                m -> m.isAlive() && self.hasLineOfSight(m));
        if (!monsters.isEmpty()) {
            say(self, self.temperament() == Temperament.BRAVE ? "Ко мне, тут чудовище!" : "Помогите! Чудовище!");
            for (Resident other : level.getEntitiesOfClass(Resident.class, self.getBoundingBox().inflate(24),
                    r -> r.temperament() == Temperament.BRAVE && !r.isChild() && r.getTarget() == null)) {
                other.setTarget(monsters.get(0));
            }
            quietUntil = now + 300;
            return;
        }

        Player player = level.getNearestPlayer(self, 5);
        long day = level.getDayTime() / 24000;
        if (player == null || player.isSpectator() || greeted.getOrDefault(player.getUUID(), -1L) == day
                || !self.hasLineOfSight(player)) return;
        greeted.put(player.getUUID(), day);
        int reputation = ResidentRegistry.get(level).reputation(self.social().faction, player.getUUID());
        String name = player.getName().getString();
        self.getLookControl().setLookAt(player);
        say(self, reputation <= -30 ? "Опять ты... Держись подальше."
                : reputation >= 15 ? pick(self, "Рад тебя видеть, " + name + "!", name + ", друг, заходи!")
                : self.hunger() < 30 ? "Здравствуй... Нет ли у тебя хлеба?"
                : level.isRaining() ? "Ну и погодка сегодня." : pick(self, "Доброго дня, путник.", "Здравствуй."));
        quietUntil = now + 100;
    }

    /** Разговор двух жителей: сближает и разносит слухи. */
    static void chat(Resident a, Resident b) {
        String news = a.social().gossip(a);
        if (news != null) {
            say(a, "Слыхал? " + news);
            b.social().remember("Слышал от " + a.getName().getString() + ": " + news);
            say(b, pick(b, "Да ну!", "Надо же...", "Вот это новость."));
        } else {
            say(a, pick(a, "Как поживаешь?", "Хороший сегодня день.",
                    a.hunger() < 40 ? "Есть хочется." : "Работы нынче много."));
            say(b, pick(b, "Не жалуюсь.", "И не говори.",
                    b.temperament() == Temperament.GREEDY ? "Лишь бы платили." : "Всё своим чередом."));
        }
        a.social().befriend(b);
        b.social().befriend(a);
    }
}

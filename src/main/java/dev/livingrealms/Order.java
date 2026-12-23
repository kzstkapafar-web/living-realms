package dev.livingrealms;

public enum Order {
    FOLLOW("Иду за тобой."), STAY("Жду здесь."), HOME("Возвращаюсь к своим делам.");

    public final String reply;

    Order(String reply) { this.reply = reply; }
}

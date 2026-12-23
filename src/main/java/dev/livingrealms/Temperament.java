package dev.livingrealms;

public enum Temperament {
    BRAVE("храбрый", 16), COWARD("трусливый", 16), GREEDY("жадный", 8), CURIOUS("любопытный", 48);

    public final String title;
    public final int roamRadius;

    Temperament(String title, int roamRadius) {
        this.title = title;
        this.roamRadius = roamRadius;
    }
}

package dev.livingrealms;

public enum Profession {
    LUMBERJACK("лесоруб"), FARMER("фермер"), BUILDER("строитель"), TRADER("торговец"),
    BAKER("пекарь"), CARPENTER("плотник"), MINER("шахтёр"), SMITH("кузнец");

    public final String title;

    Profession(String title) { this.title = title; }
}

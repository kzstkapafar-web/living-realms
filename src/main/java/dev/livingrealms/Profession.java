package dev.livingrealms;

public enum Profession {
    LUMBERJACK("лесоруб"), FARMER("фермер"), BUILDER("строитель"), TRADER("торговец");

    public final String title;

    Profession(String title) { this.title = title; }
}

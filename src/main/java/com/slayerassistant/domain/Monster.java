package com.slayerassistant.domain;

import lombok.RequiredArgsConstructor;

import java.util.List;
import java.util.Map;

/** A regular target with only the versions that count for its assignment. */
@RequiredArgsConstructor
public final class Monster
{
    public final String name;
    public final String label;
    public final String image;
    public final List<String> searchNames;
    public final List<String> itemsRequired;
    public final Map<String, Version> versions;

    public static final class Version
    {
        public List<String> attackStyles;
        public List<String> attributes;
    }

    @Override
    public String toString()
    {
        return label;
    }
}

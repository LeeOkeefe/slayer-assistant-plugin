package com.slayerassistant.domain;

import lombok.Builder;
import lombok.RequiredArgsConstructor;

import java.util.Collections;
import java.util.List;

/** Assignment-wide information stays the same when the player selects another monster. */
@Builder
public final class Task
{
    public final String name;
    public final List<String> searchNames;
    public final List<String> masters;
    public final Notes notes;
    public final List<Location> locations;
    public final List<Monster> monsters;
    public final Monster defaultMonster;
    public final WikiLink guide;
    public final List<WikiLink> alternatives;

    public static final class Notes
    {
        public List<String> items = Collections.emptyList();
        public List<String> masters = Collections.emptyList();
        public List<String> general = Collections.emptyList();
    }

    @RequiredArgsConstructor
    public static final class Location
    {
        public final String label;
        public final String monster;
    }
}

package com.slayerassistant.services;

import com.google.gson.Gson;
import com.google.gson.reflect.TypeToken;
import com.slayerassistant.domain.Monster;
import com.slayerassistant.domain.Task;
import com.slayerassistant.domain.WikiLink;

import java.io.IOException;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.io.Reader;
import java.lang.reflect.Type;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.Collections;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Objects;

/** Reads only the fields used by the sidebar from the three bundled Wiki datasets. */
final class Catalogue
{
    private final Map<String, Assignment> assignments;
    private final Map<String, MonsterData> monsters;
    private final Map<String, Location> locations;

    Catalogue(Gson gson)
    {
        assignments = read(gson, "assignments.json", Assignment.class);
        monsters = read(gson, "monsters.json", MonsterData.class);
        locations = read(gson, "locations.json", Location.class);
    }

    private static <T> Map<String, T> read(Gson gson, String file, Class<T> entry)
    {
        Type type = TypeToken.getParameterized(Map.class, String.class, entry).getType();
        InputStream stream = Catalogue.class.getResourceAsStream("/data/" + file);
        if (stream == null)
        {
            throw new IllegalStateException("Missing Slayer catalogue file " + file);
        }
        try (Reader reader = new InputStreamReader(stream, StandardCharsets.UTF_8))
        {
            return Objects.requireNonNull(gson.fromJson(reader, type), "Empty catalogue file " + file);
        }
        catch (IOException e)
        {
            throw new IllegalStateException("Could not read " + file, e);
        }
    }

    List<Task> tasks()
    {
        List<Task> tasks = new ArrayList<>();
        assignments.forEach((name, assignment) -> tasks.add(toTask(name, assignment)));
        tasks.sort((a, b) -> a.name.compareToIgnoreCase(b.name));
        return tasks;
    }

    private Task toTask(String name, Assignment assignment)
    {
        List<Monster> targets = new ArrayList<>();
        Monster defaultMonster = null;
        for (Target target : assignment.targets)
        {
            Monster monster = toMonster(target, assignment);
            targets.add(monster);
            if (monster.name.equals(assignment.defaultMonster))
            {
                defaultMonster = monster;
            }
        }

        List<Task.Location> places = new ArrayList<>();
        for (LocationRef ref : assignment.locations)
        {
            Location location = Objects.requireNonNull(locations.get(ref.location), ref.location);
            places.add(new Task.Location(ref.label == null ? location.name : ref.label, ref.monster));
        }

        List<WikiLink> alternatives = new ArrayList<>();
        for (String page : assignment.alternatives)
        {
            alternatives.add(WikiLink.forPage(assignment.label(page), page));
        }

        return Task.builder()
            .name(name)
            .searchNames(searchNames(name, assignment.aliases))
            .masters(assignment.masters)
            .notes(assignment.notes)
            .locations(places)
            .monsters(targets)
            .defaultMonster(Objects.requireNonNull(defaultMonster, name))
            .guide(assignment.guide(name))
            .alternatives(alternatives)
            .build();
    }

    private Monster toMonster(Target target, Assignment assignment)
    {
        String page = target.monster;
        MonsterData data = Objects.requireNonNull(monsters.get(page), page);
        // Only a missing field inherits the task's equipment. An empty list clears it.
        List<String> items = target.itemsRequired == null ? assignment.itemsRequired : target.itemsRequired;
        return new Monster(page, assignment.label(page), data.image,
            searchNames(page, target.aliases), items, data.eligibleVersions(target.versions));
    }

    private static List<String> searchNames(String name, List<String> aliases)
    {
        List<String> names = new ArrayList<>();
        names.add(name);
        names.addAll(aliases);
        return names;
    }

    private static final class Assignment
    {
        String wikiPage;
        String defaultMonster;
        List<String> aliases;
        List<String> itemsRequired;
        List<String> masters;
        Task.Notes notes;
        List<LocationRef> locations;
        List<Target> targets;
        List<String> alternatives;
        Map<String, String> variantLabels = Collections.emptyMap();

        String label(String page)
        {
            return variantLabels.getOrDefault(page, page);
        }

        WikiLink guide(String name)
        {
            // Some assignments link directly to the monster, with no separate guide.
            if (targets.stream().anyMatch(target -> wikiPage.equalsIgnoreCase(target.monster)))
            {
                return null;
            }
            String label = wikiPage.startsWith("Slayer task/") ? "Slayer task guide" : name;
            return WikiLink.forPage(label, wikiPage);
        }
    }

    private static final class Target
    {
        String monster;
        List<String> aliases = Collections.emptyList();
        List<String> itemsRequired;
        List<String> versions;
    }

    static final class MonsterData
    {
        String image;
        Map<String, Monster.Version> versions;

        Map<String, Monster.Version> eligibleVersions(List<String> restriction)
        {
            if (restriction == null)
            {
                return versions;
            }
            Map<String, Monster.Version> eligible = new LinkedHashMap<>();
            for (String key : restriction)
            {
                eligible.put(key, Objects.requireNonNull(versions.get(key), key));
            }
            return eligible;
        }
    }

    private static final class LocationRef
    {
        String location;
        String label;
        String monster;
    }

    private static final class Location
    {
        String name;
    }
}

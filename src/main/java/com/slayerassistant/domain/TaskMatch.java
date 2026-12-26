package com.slayerassistant.domain;

import lombok.RequiredArgsConstructor;

import java.util.ArrayList;
import java.util.List;
import java.util.stream.Collectors;

/** The assignment and the monster selected by a search or the sidebar. */
@RequiredArgsConstructor
public final class TaskMatch
{
    public final Task task;
    public final Monster monster;

    public List<String> locations()
    {
        return task.locations.stream()
            .filter(place -> place.monster == null || place.monster.equals(monster.name))
            .map(place -> place.label)
            .collect(Collectors.toList());
    }

    public boolean hasSharedLocations()
    {
        return task.monsters.size() > 1 && task.locations.stream().anyMatch(place -> place.monster == null);
    }

    public List<WikiLink> wikiLinks()
    {
        List<WikiLink> links = new ArrayList<>();
        if (task.guide != null)
        {
            links.add(task.guide);
        }
        links.add(WikiLink.forPage(monster.label, monster.name));
        links.addAll(task.alternatives);
        return links;
    }
}

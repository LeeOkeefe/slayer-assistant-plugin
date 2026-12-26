package com.slayerassistant.services;

import com.google.gson.Gson;
import com.google.inject.Guice;
import com.slayerassistant.domain.Monster;
import com.slayerassistant.domain.Task;
import com.slayerassistant.domain.TaskMatch;
import com.slayerassistant.domain.WikiLink;
import org.junit.Test;

import java.net.URI;
import java.util.Arrays;
import java.util.Collections;
import java.util.HashSet;
import java.util.Set;

import static org.junit.Assert.*;

public class TaskServiceTest
{
    private static final TaskService SERVICE = Guice.createInjector().getInstance(TaskService.class);

    @Test
    public void searchesUseAssignmentNamesAliasesAndIndividualMonsters()
    {
        assertEquals("Jellies", first("jelly").task.name);
        assertEquals("Lizardmen", first("Lizardman").task.name);
        assertEquals("Ancient Wyvern", first("Fossil Island Wyverns").monster.name);
        assertEquals("Iron dragon", first("  iRon draG ").monster.name);
        assertEquals("Sand Crab", first("Crabs").monster.name);
        assertEquals("Crab", first("Crab").monster.name);
        assertEquals("Sand Crab", first("Sand Crab").monster.name);
        assertEquals("Sand Crab", first("sand cr").monster.name);
        assertEquals("King Sand Crab", first("king sand").monster.name);
        assertEquals("Crabs", first("Ammonite Crab").task.name);
        assertEquals(0, SERVICE.search("no such task").length);
    }

    @Test
    public void regularVariantsAreSearchableButSuperiorsAndBossesRemainLinks()
    {
        assertEquals("Ice troll male", first("Ice troll males").monster.name);
        assertEquals("Lizards", first("Desert Lizard").task.name);
        assertEquals("Bloodvelds", first("Mutated Bloodveld").task.name);
        assertEquals("Ancient Zygomite", first("Ancient Zygomites").monster.name);
        assertEquals("Warped Jelly", first("Warped Jellies").monster.name);
        assertEquals("Ice wolf", first("Ice wolves").monster.name);
        assertEquals("Ice wolf", first("ice wolv").monster.name);
        assertEquals("Cow calf", first("cow calves").monster.name);
        assertEquals(0, SERVICE.search("Choke devil").length);
        assertEquals(0, SERVICE.search("Abyssal Sire").length);
        assertLink(first("Abyssal demons"), "Abyssal Sire", "Abyssal_Sire");
    }

    @Test
    public void metalDragonsHaveOneAssignmentAndSixSearchableTargets()
    {
        TaskMatch group = first("Metal dragons");
        assertEquals("Steel dragon", group.monster.name);
        for (String metal : Arrays.asList("Bronze", "Iron", "Steel", "Mithril", "Adamant", "Rune"))
        {
            for (String suffix : Arrays.asList(" dragon", " dragons"))
            {
                String query = metal + suffix;
                TaskMatch[] matches = SERVICE.search(query);
                assertEquals(query, 1, matches.length);
                assertSame(query, group.task, matches[0].task);
                assertEquals(query, metal + " dragon", matches[0].monster.name);
            }
        }
    }

    @Test
    public void sharedMonsterKeepsBothAssignmentsWithItsOwnTaskFirst()
    {
        TaskMatch[] results = SERVICE.search("Venator");
        assertEquals(2, results.length);
        assertEquals("Venators", results[0].task.name);
        assertEquals("Vampyres", results[1].task.name);
        assertEquals("Venator", results[1].monster.name);
        assertEquals("Brine rats", first("Brine rat").task.name);
        TaskMatch[] rats = SERVICE.search("Brine rats");
        assertEquals(2, rats.length);
        assertEquals("Brine rats", rats[0].task.name);
        assertEquals("Rats", rats[1].task.name);
        assertEquals("Brine rat", rats[1].monster.name);
    }

    @Test
    public void restrictionsKeepOnlyEligibleVersionsWithoutChangingTheSharedMonster()
    {
        Catalogue.MonsterData monster = new Gson().fromJson("{\"versions\":{"
            + "\"Normal\":{\"attackStyles\":[\"Stab\"],\"attributes\":[\"demon\"]},"
            + "\"Other\":{\"attackStyles\":[\"Magic\"],\"attributes\":[\"fiery\"]}}}",
            Catalogue.MonsterData.class);
        assertEquals(Collections.singleton("Normal"),
            monster.eligibleVersions(Collections.singletonList("Normal")).keySet());
        assertEquals(2, monster.eligibleVersions(null).size());
        assertEquals(3, first("Dust devil").monster.versions.size());
    }

    @Test
    public void locationsKeepFloorsAndFilterOnlyExplicitTargetReferences()
    {
        assertTrue(first("Dust devil").locations().contains("Wilderness Slayer Cave"));
        assertTrue(first("Black demon").locations().contains("Chasm of Fire (Bottom level)"));
        assertEquals(Collections.singletonList("Lithkren Vault"), first("Rune dragons").locations());
        assertEquals(Collections.singletonList("Ancient Cavern"), first("Mithril dragon").locations());
        assertEquals(first("Sand Crab").locations(), first("Swamp Crab").locations());
    }

    @Test
    public void wikiSeparatesTheGuideFromTheSelectedMonsterAndKeepsAlternatives()
    {
        TaskMatch ankou = first("Ankou");
        assertLink(ankou, "Slayer task guide", "Slayer_task/Ankou");
        assertLink(ankou, "Ankou", "Ankou");
        assertLink(first("Dust devil"), "Choke devil", "Choke_devil");
        assertLink(first("Mourner"), "Mourner (Lvl 108 variant only)", "Mourner");
        assertLink(first("Greater demons"), "K'ril Tsutsaroth", "K'ril_Tsutsaroth");
        assertEquals(1, first("Black Knight").wikiLinks().size());
        assertEquals(1, first("Harpie bug swarm").wikiLinks().size());
        assertEquals(2, first("Iron dragon").wikiLinks().size());
        assertLink(first("Iron dragon"), "Iron dragon", "Iron_dragon");
    }

    @Test
    public void everyAssignmentHasOneDefaultAndEveryTargetHasDataAndDistinctLinks()
    {
        String previous = "";
        for (TaskMatch match : SERVICE.search(" "))
        {
            Task task = match.task;
            assertTrue(task.name, String.CASE_INSENSITIVE_ORDER.compare(previous, task.name) < 0);
            previous = task.name;
            assertSame(task, first(task.name).task);
            assertSame(task.defaultMonster, match.monster);
            assertTrue(task.monsters.contains(match.monster));
            assertEquals(1, Arrays.stream(SERVICE.search(task.name)).filter(m -> m.task == task).count());
            for (Monster monster : task.monsters)
            {
                for (String query : monster.searchNames)
                {
                    assertTrue(query, Arrays.stream(SERVICE.search(query))
                        .anyMatch(result -> result.task == task && result.monster == monster));
                }
                TaskMatch selected = new TaskMatch(task, monster);
                assertFalse(monster.name, monster.versions.isEmpty());
                assertFalse(monster.name, selected.locations().isEmpty());
                assertFalse(monster.name, selected.wikiLinks().isEmpty());
                Set<String> urls = new HashSet<>();
                Set<String> labels = new HashSet<>();
                for (WikiLink link : selected.wikiLinks())
                {
                    assertEquals("oldschool.runescape.wiki", URI.create(link.url).getHost());
                    assertTrue(link.url, urls.add(link.url));
                    assertTrue(link.name, labels.add(link.name));
                }
            }
        }
    }

    private static TaskMatch first(String query)
    {
        TaskMatch[] results = SERVICE.search(query);
        assertTrue(query, results.length > 0);
        return results[0];
    }

    private static void assertLink(TaskMatch match, String label, String page)
    {
        WikiLink link = match.wikiLinks().stream().filter(l -> l.name.equals(label))
            .findFirst().orElseThrow(AssertionError::new);
        assertEquals("/w/" + page, URI.create(link.url).getPath());
    }
}

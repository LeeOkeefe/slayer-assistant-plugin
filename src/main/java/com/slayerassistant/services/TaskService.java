package com.slayerassistant.services;

import com.google.gson.Gson;
import com.slayerassistant.domain.Monster;
import com.slayerassistant.domain.Task;
import com.slayerassistant.domain.TaskMatch;
import org.apache.commons.lang3.StringUtils;

import javax.inject.Inject;
import javax.inject.Singleton;
import java.util.ArrayList;
import java.util.List;

@Singleton
public final class TaskService
{
    private final List<Task> tasks;

    @Inject
    public TaskService(Gson gson)
    {
        tasks = new Catalogue(gson).tasks();
    }

    /** Return each assignment once, with an exact task or alias ahead of related tasks. */
    public TaskMatch[] search(String text)
    {
        String query = text.trim();
        List<TaskMatch> results = new ArrayList<>();
        for (Task task : tasks)
        {
            Monster monster = match(task, query);
            if (monster == null)
            {
                continue;
            }
            TaskMatch result = new TaskMatch(task, monster);
            if (task.searchNames.stream().anyMatch(query::equalsIgnoreCase))
            {
                results.add(0, result);
            }
            else
            {
                results.add(result);
            }
        }
        return results.toArray(new TaskMatch[0]);
    }

    private static Monster match(Task task, String query)
    {
        if (query.isEmpty() || task.name.equalsIgnoreCase(query))
        {
            return task.defaultMonster;
        }

        // An exact monster beats a partial task name (Crab vs Crabs).
        // Prefer a prefix like "sand cr" to a match inside "King Sand Crab".
        Monster partial = null;
        int bestIndex = Integer.MAX_VALUE;
        for (Monster monster : task.monsters)
        {
            for (String name : monster.searchNames)
            {
                if (name.equalsIgnoreCase(query))
                {
                    return monster;
                }
                int index = StringUtils.indexOfIgnoreCase(name, query);
                if (index >= 0 && index < bestIndex)
                {
                    partial = monster;
                    bestIndex = index;
                }
            }
        }
        if (task.searchNames.stream().anyMatch(name -> StringUtils.containsIgnoreCase(name, query)))
        {
            return task.defaultMonster;
        }
        return partial;
    }
}

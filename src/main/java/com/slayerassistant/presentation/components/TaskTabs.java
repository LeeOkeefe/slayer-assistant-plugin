package com.slayerassistant.presentation.components;

import com.slayerassistant.domain.Icon;
import com.slayerassistant.domain.Task;
import com.slayerassistant.domain.TaskMatch;
import com.slayerassistant.presentation.components.tabs.CombatTab;
import com.slayerassistant.presentation.components.tabs.TextTab;
import com.slayerassistant.presentation.components.tabs.WikiTab;
import net.runelite.client.ui.laf.RuneLiteTabbedPaneUI;

import javax.swing.*;
import java.awt.*;

public class TaskTabs extends JTabbedPane
{
    private final TextTab locations = new TextTab();
    private final TextTab items = new TextTab();
    private final CombatTab combat = new CombatTab();
    private final TextTab masters = new TextTab();
    private final WikiTab wiki = new WikiTab();

    public TaskTabs()
    {
        setUI(new RuneLiteTabbedPaneUI()
        {
            @Override
            protected int calculateTabWidth(int tabPlacement, int tabIndex, FontMetrics metrics)
            {
                return getWidth() / getTabCount();
            }
        });

        addTab(null, Icon.COMPASS.getIcon(), locations, "Locations");
        addTab(null, Icon.INVENTORY.getIcon(), items, "Items");
        addTab(null, Icon.COMBAT.getIcon(), combat, "Combat");
        addTab(null, Icon.SLAYER_SKILL.getIcon(), masters, "Masters");
        addTab(null, Icon.WIKI.getIcon(getForeground()), wiki, "Wiki");
    }

    public void update(TaskMatch match)
    {
        Task task = match.task;
        String heading = match.hasSharedLocations() ? "Assignment locations" : "";
        locations.update(heading, match.locations(), task.notes.general);
        items.update("", match.monster.itemsRequired, task.notes.items);
        combat.update(match.monster);
        masters.update("", task.masters, task.notes.masters);
        wiki.update(match.wikiLinks());
    }
}

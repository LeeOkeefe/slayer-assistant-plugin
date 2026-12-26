package com.slayerassistant.presentation.panels;

import com.slayerassistant.domain.TaskMatch;
import com.slayerassistant.services.TaskService;
import net.runelite.client.ui.PluginPanel;

import javax.inject.Inject;
import javax.swing.*;
import java.awt.*;

public class MainPanel extends PluginPanel
{
    private final TaskSearchPanel search;
    private final TaskSelectedPanel details;

    @Inject
    public MainPanel(TaskService tasks)
    {
        setLayout(new BorderLayout());
        search = new TaskSearchPanel(tasks, this::selectTask);
        details = new TaskSelectedPanel(() -> showPanel(search));
        showPanel(search);
    }

    private void selectTask(TaskMatch match)
    {
        details.update(match);
        showPanel(details);
    }

    private void showPanel(JPanel panel)
    {
        removeAll();
        add(panel, BorderLayout.CENTER);
        revalidate();
        repaint();
    }
}

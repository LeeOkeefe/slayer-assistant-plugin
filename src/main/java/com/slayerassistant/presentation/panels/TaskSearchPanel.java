package com.slayerassistant.presentation.panels;

import com.slayerassistant.domain.TaskMatch;
import com.slayerassistant.presentation.SlayerTaskRenderer;
import com.slayerassistant.presentation.components.SearchBar;
import com.slayerassistant.services.TaskService;

import javax.swing.*;
import java.awt.*;
import java.awt.event.MouseEvent;
import java.awt.event.MouseMotionAdapter;
import java.util.function.Consumer;

public class TaskSearchPanel extends JPanel
{
    public TaskSearchPanel(TaskService tasks, Consumer<TaskMatch> onSelect)
    {
        super(new BorderLayout());
        JList<TaskMatch> results = new JList<>(tasks.search(""));
        SlayerTaskRenderer renderer = new SlayerTaskRenderer();
        results.setCellRenderer(renderer);
        results.setSelectionMode(ListSelectionModel.SINGLE_SELECTION);
        results.setCursor(Cursor.getPredefinedCursor(Cursor.HAND_CURSOR));
        results.addMouseMotionListener(new MouseMotionAdapter()
        {
            @Override
            public void mouseMoved(MouseEvent event)
            {
                renderer.setHoverIndex(results.locationToIndex(event.getPoint()));
                results.repaint();
            }
        });
        results.addListSelectionListener(event ->
        {
            TaskMatch match = results.getSelectedValue();
            if (!event.getValueIsAdjusting() && match != null)
            {
                results.clearSelection();
                onSelect.accept(match);
            }
        });

        add(new SearchBar(query -> results.setListData(tasks.search(query))), BorderLayout.NORTH);
        add(results, BorderLayout.CENTER);
    }
}

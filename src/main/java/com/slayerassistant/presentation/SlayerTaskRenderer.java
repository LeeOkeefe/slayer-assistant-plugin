package com.slayerassistant.presentation;

import com.slayerassistant.domain.TaskMatch;
import net.runelite.client.ui.ColorScheme;

import javax.swing.*;
import javax.swing.border.EtchedBorder;
import java.awt.*;

public class SlayerTaskRenderer extends JPanel implements ListCellRenderer<TaskMatch>
{
    private final JLabel assignment = new JLabel();
    private final JLabel monster = new JLabel();
    private int hoverIndex = -1;

    public SlayerTaskRenderer()
    {
        super(new BorderLayout(0, 2));
        setBorder(BorderFactory.createCompoundBorder(
            BorderFactory.createEtchedBorder(EtchedBorder.RAISED),
            BorderFactory.createEmptyBorder(7, 5, 7, 5)));
        monster.setForeground(Color.LIGHT_GRAY);
        add(assignment, BorderLayout.CENTER);
        add(monster, BorderLayout.SOUTH);
    }

    public void setHoverIndex(int index)
    {
        hoverIndex = index;
    }

    @Override
    public Component getListCellRendererComponent(JList<? extends TaskMatch> list, TaskMatch match,
        int index, boolean selected, boolean focused)
    {
        boolean highlight = selected || index == hoverIndex;
        setBackground(highlight ? ColorScheme.DARKER_GRAY_HOVER_COLOR : ColorScheme.DARKER_GRAY_COLOR);
        assignment.setForeground(highlight ? Color.WHITE : ColorScheme.TEXT_COLOR);
        assignment.setText(match.task.name);
        monster.setText(match.monster.label);
        monster.setVisible(match.task.monsters.size() > 1);
        return this;
    }
}

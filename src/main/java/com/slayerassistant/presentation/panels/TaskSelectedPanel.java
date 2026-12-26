package com.slayerassistant.presentation.panels;

import com.slayerassistant.domain.Monster;
import com.slayerassistant.domain.Task;
import com.slayerassistant.domain.TaskMatch;
import com.slayerassistant.presentation.components.TaskTabs;
import net.runelite.client.util.ImageUtil;

import javax.swing.*;
import javax.swing.border.EmptyBorder;
import java.awt.*;

public class TaskSelectedPanel extends JPanel
{
    private final JLabel title = new JLabel("", SwingConstants.CENTER);
    private final JComboBox<Monster> monsters = new JComboBox<>();
    private final JLabel portrait = new JLabel("", SwingConstants.CENTER);
    private final TaskTabs tabs = new TaskTabs();
    private Task task;

    public TaskSelectedPanel(Runnable onClose)
    {
        super(new BorderLayout(0, 10));
        setBorder(new EmptyBorder(5, 0, 0, 0));

        title.setFont(title.getFont().deriveFont(Font.BOLD, 18f));
        title.setForeground(Color.ORANGE);
        // Keep the tabs in place when the next portrait has a different aspect ratio.
        portrait.setPreferredSize(new Dimension(128, 128));
        monsters.getAccessibleContext().setAccessibleName("Monster");
        monsters.addActionListener(event -> showMonster((Monster) monsters.getSelectedItem()));

        JPanel header = new JPanel(new BorderLayout(0, 8));
        header.add(title, BorderLayout.NORTH);
        header.add(monsters, BorderLayout.CENTER);
        header.add(portrait, BorderLayout.SOUTH);

        JButton close = new JButton("Close");
        close.addActionListener(event -> onClose.run());
        add(header, BorderLayout.NORTH);
        add(tabs, BorderLayout.CENTER);
        add(close, BorderLayout.SOUTH);
    }

    public void update(TaskMatch match)
    {
        task = match.task;
        title.setText(task.name);
        Monster[] choices = task.monsters.toArray(new Monster[0]);
        DefaultComboBoxModel<Monster> model = new DefaultComboBoxModel<>(choices);
        model.setSelectedItem(match.monster);
        monsters.setModel(model);
        monsters.setVisible(choices.length > 1);
        showMonster(match.monster);
    }

    private void showMonster(Monster monster)
    {
        monsters.setToolTipText(monster.label);
        String path = "/data/images/" + monster.image;
        portrait.setIcon(new ImageIcon(ImageUtil.loadImageResource(getClass(), path), monster.name));
        tabs.update(new TaskMatch(task, monster));
        revalidate();
        repaint();
    }
}

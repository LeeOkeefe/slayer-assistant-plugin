package com.slayerassistant.presentation.components.tabs;

import com.slayerassistant.domain.WikiLink;
import net.runelite.client.ui.ColorScheme;
import net.runelite.client.util.LinkBrowser;

import javax.swing.*;
import java.awt.*;
import java.util.List;

public class WikiTab extends JPanel
{
    public WikiTab()
    {
        setLayout(new BoxLayout(this, BoxLayout.Y_AXIS));
        setBackground(ColorScheme.DARKER_GRAY_COLOR);
    }

    public void update(List<WikiLink> links)
    {
        removeAll();
        for (WikiLink link : links)
        {
            JButton button = new JButton(link.name);
            button.setToolTipText(link.name);
            button.setBackground(ColorScheme.DARKER_GRAY_HOVER_COLOR);
            button.setMaximumSize(new Dimension(Integer.MAX_VALUE, button.getMaximumSize().height));
            button.addActionListener(event -> LinkBrowser.browse(link.url));
            add(Box.createVerticalStrut(10));
            add(button);
        }
        add(Box.createVerticalStrut(10));
    }
}

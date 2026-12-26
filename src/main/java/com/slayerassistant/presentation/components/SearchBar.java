package com.slayerassistant.presentation.components;

import net.runelite.client.ui.ColorScheme;
import net.runelite.client.ui.components.IconTextField;

import javax.swing.*;
import javax.swing.border.EmptyBorder;
import javax.swing.event.DocumentEvent;
import javax.swing.event.DocumentListener;
import java.awt.*;
import java.util.function.Consumer;

public class SearchBar extends JPanel
{
    public SearchBar(Consumer<String> onChange)
    {
        super(new BorderLayout());
        setBorder(new EmptyBorder(5, 0, 5, 0));
        IconTextField field = new IconTextField();
        field.setIcon(IconTextField.Icon.SEARCH);
        field.setBackground(ColorScheme.DARKER_GRAY_COLOR);
        field.setHoverBackgroundColor(ColorScheme.DARKER_GRAY_HOVER_COLOR);
        field.setPreferredSize(new Dimension(0, 30));
        field.getDocument().addDocumentListener(new DocumentListener()
        {
            @Override
            public void insertUpdate(DocumentEvent event)
            {
                onChange.accept(field.getText());
            }

            @Override
            public void removeUpdate(DocumentEvent event)
            {
                onChange.accept(field.getText());
            }

            @Override
            public void changedUpdate(DocumentEvent event)
            {
                onChange.accept(field.getText());
            }
        });
        add(field, BorderLayout.CENTER);
    }
}

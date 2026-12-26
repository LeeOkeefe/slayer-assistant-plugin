package com.slayerassistant.presentation.components.tabs;

import net.runelite.client.ui.ColorScheme;
import org.apache.commons.lang3.StringUtils;

import javax.swing.*;
import javax.swing.text.SimpleAttributeSet;
import javax.swing.text.StyleConstants;
import java.awt.*;
import java.util.List;
import java.util.stream.Collectors;

public class TextTab extends JTextPane
{
    public TextTab()
    {
        setBackground(ColorScheme.DARKER_GRAY_COLOR);
        setMargin(new Insets(10, 6, 10, 6));
        setEditable(false);
    }

    public void update(String heading, List<String> entries, List<String> notes)
    {
        String body = entries.isEmpty() ? "None" : entries.stream()
            .map(StringUtils::capitalize)
            .collect(Collectors.joining("\n"));
        if (!notes.isEmpty())
        {
            body += "\n\n" + String.join("\n\n", notes);
        }
        showText(heading.isEmpty() ? body : heading + "\n\n" + body);
    }

    protected void showText(String text)
    {
        setText(text);
        SimpleAttributeSet style = new SimpleAttributeSet();
        StyleConstants.setLineSpacing(style, 0.4f);
        getStyledDocument().setParagraphAttributes(0, text.length(), style, false);
        setCaretPosition(0);
    }
}

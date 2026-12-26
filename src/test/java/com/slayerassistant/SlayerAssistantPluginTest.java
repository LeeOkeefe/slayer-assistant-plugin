package com.slayerassistant;

import com.google.inject.Guice;
import com.slayerassistant.presentation.components.TaskTabs;
import com.slayerassistant.presentation.components.tabs.CombatTab;
import net.runelite.client.ui.ClientToolbar;
import net.runelite.client.ui.NavigationButton;
import net.runelite.client.ui.PluginPanel;
import net.runelite.client.ui.components.IconTextField;
import net.runelite.client.ui.laf.RuneLiteLAF;
import org.junit.Test;
import org.mockito.ArgumentCaptor;

import javax.swing.*;
import javax.swing.plaf.metal.MetalLookAndFeel;

import static com.slayerassistant.presentation.SwingTestUtils.find;
import static org.junit.Assert.assertEquals;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.verify;

public class SlayerAssistantPluginTest
{
    @Test
    public void sidebarUsesTheThemeInstalledAfterPluginInjection() throws Exception
    {
        ClientToolbar toolbar = mock(ClientToolbar.class);
        SwingUtilities.invokeAndWait(() ->
        {
            LookAndFeel previous = UIManager.getLookAndFeel();
            try
            {
                setTheme(new MetalLookAndFeel());
                SlayerAssistantPlugin plugin = Guice.createInjector(
                    binder -> binder.bind(ClientToolbar.class).toInstance(toolbar))
                    .getInstance(SlayerAssistantPlugin.class);

                // RuneLite initialises its UI between loading plugins and starting them.
                setTheme(new RuneLiteLAF());
                plugin.startUp();
                ArgumentCaptor<NavigationButton> button = ArgumentCaptor.forClass(NavigationButton.class);
                verify(toolbar).addNavigation(button.capture());
                PluginPanel panel = button.getValue().getPanel();
                find(panel, IconTextField.class).setText("Metal dragons");
                find(panel, JList.class).setSelectedIndex(0);

                TaskTabs tabs = find(panel, TaskTabs.class);
                CombatTab combat = find(tabs, CombatTab.class);
                tabs.setSelectedComponent(combat);
                tabs.setSize(213, 300);
                tabs.doLayout();
                assertEquals(1, tabs.getTabRunCount());
                assertEquals(UIManager.getColor("TextPane.foreground"), combat.getForeground());
                JComboBox<?> selector = find(panel, JComboBox.class);
                assertEquals(UIManager.getColor("ComboBox.background"), selector.getBackground());
                plugin.shutDown();
            }
            finally
            {
                setTheme(previous);
            }
        });
    }

    private static void setTheme(LookAndFeel theme)
    {
        try
        {
            UIManager.setLookAndFeel(theme);
        }
        catch (UnsupportedLookAndFeelException e)
        {
            throw new AssertionError(e);
        }
    }
}

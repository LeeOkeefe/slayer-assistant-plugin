package com.slayerassistant.presentation;

import com.google.inject.Guice;
import com.slayerassistant.domain.Monster;
import com.slayerassistant.domain.TaskMatch;
import com.slayerassistant.presentation.components.TaskTabs;
import com.slayerassistant.presentation.panels.MainPanel;
import com.slayerassistant.presentation.panels.TaskSelectedPanel;
import com.slayerassistant.services.TaskService;
import net.runelite.client.ui.components.IconTextField;
import org.junit.Test;

import javax.swing.*;
import java.awt.*;

import static com.slayerassistant.presentation.SwingTestUtils.find;
import static org.junit.Assert.*;

public class TaskTabsTest
{
    private static final TaskService TASKS = Guice.createInjector().getInstance(TaskService.class);

    @Test
    public void openingAndClosingAResultKeepsTheQueryAndResetsTheSelection() throws Exception
    {
        SwingUtilities.invokeAndWait(() ->
        {
            MainPanel main = new MainPanel(TASKS);
            IconTextField field = find(main, IconTextField.class);
            JList<?> results = find(main, JList.class);
            field.setText("Rune dragons");
            assertEquals(1, results.getModel().getSize());
            results.setSelectedIndex(0);
            TaskSelectedPanel details = find(main, TaskSelectedPanel.class);
            JComboBox<?> selector = find(details, JComboBox.class);
            assertEquals("Rune dragon", selector.getSelectedItem().toString());
            selector.setSelectedItem(TASKS.search("Bronze dragon")[0].monster);
            find(details, JButton.class, button -> "Close".equals(button.getText())).doClick(0);
            assertSame(results, find(main, JList.class));
            assertEquals("Rune dragons", field.getText());
            results.setSelectedIndex(0);
            assertEquals("Rune dragon", selector.getSelectedItem().toString());
        });
    }

    @Test
    public void selectorAboveTabsUpdatesThePortraitAndMonsterDetailsTogether() throws Exception
    {
        SwingUtilities.invokeAndWait(() ->
        {
            TaskSelectedPanel panel = new TaskSelectedPanel(() -> {});
            TaskMatch rune = TASKS.search("Rune dragons")[0];
            panel.update(rune);
            TaskTabs tabs = find(panel, TaskTabs.class);
            JComboBox<?> selector = find(panel, JComboBox.class);
            assertEquals(5, tabs.getTabCount());
            assertFalse(SwingUtilities.isDescendingFrom(selector, tabs));
            assertTrue(selector.isVisible());
            assertSame(rune.monster, selector.getSelectedItem());
            Icon portrait = portrait(panel);
            assertEquals("Lithkren Vault", text(tabs, "Locations"));
            assertTrue(text(tabs, "Combat").contains("Magic"));
            assertNotNull(button(tabs, "Rune dragon"));
            String masters = text(tabs, "Masters");
            String items = text(tabs, "Items");
            assertTrue(items.contains("anti-dragon shield"));
            assertTrue(items.contains("super antifire"));

            tabs.setSelectedComponent(tab(tabs, "Combat"));
            selector.setSelectedItem(TASKS.search("Bronze dragon")[0].monster);
            assertSame(tab(tabs, "Combat"), tabs.getSelectedComponent());
            assertNotSame(portrait, portrait(panel));
            assertFalse(text(tabs, "Combat").contains("Magic"));
            assertFalse(text(tabs, "Locations").contains("Lithkren Vault"));
            assertTrue(text(tabs, "Locations").contains("Brimhaven Dungeon"));
            assertNotNull(button(tabs, "Bronze dragon"));
            assertNull(button(tabs, "Rune dragon"));
            assertEquals(masters, text(tabs, "Masters"));
            assertEquals(items, text(tabs, "Items"));

            panel.update(TASKS.search("Crabs")[0]);
            assertEquals("Sand Crab", selector.getSelectedItem().toString());
            assertTrue(text(tabs, "Locations").contains("Assignment locations"));
            assertEquals("None", text(tabs, "Items"));
            panel.setSize(213, 600);
            panel.doLayout();
            int tabPosition = tabs.getY();
            selector.setSelectedItem(TASKS.search("Swamp Crab")[0].monster);
            panel.doLayout();
            assertEquals(tabPosition, tabs.getY());

            panel.update(TASKS.search("Dust devil")[0]);
            assertFalse(selector.isVisible());
            assertTrue(text(tabs, "Combat").contains("Ranged melee"));
            assertFalse(text(tabs, "Locations").contains("Assignment locations"));
            assertNotNull(button(tabs, "Choke devil"));
        });
    }

    @Test
    public void combatShowsVampyreTiersInTheSameTermsAsTheEquipment() throws Exception
    {
        SwingUtilities.invokeAndWait(() ->
        {
            TaskTabs tabs = new TaskTabs();
            tabs.update(TASKS.search("Feral Vampyre")[0]);
            assertTrue(text(tabs, "Combat").contains("Tier 1 Vampyre"));
            tabs.update(TASKS.search("Vampyre Juvinate")[0]);
            assertTrue(text(tabs, "Combat").contains("Tier 2 Vampyre"));
            tabs.update(TASKS.search("Vyrewatch Sentinel")[0]);
            assertTrue(text(tabs, "Combat").contains("Tier 3 Vampyre"));
        });
    }

    @Test
    public void itemsFollowTheSelectionAndRestoreTheAssignmentDefault() throws Exception
    {
        SwingUtilities.invokeAndWait(() ->
        {
            TaskSelectedPanel panel = new TaskSelectedPanel(() -> {});
            TaskTabs tabs = find(panel, TaskTabs.class);
            JComboBox<?> selector = find(panel, JComboBox.class);

            panel.update(TASKS.search("Desert Lizard")[0]);
            assertEquals("Ice cooler", text(tabs, "Items"));
            selector.setSelectedItem(TASKS.search("Sulphur Lizard")[0].monster);
            assertTrue(text(tabs, "Items").contains("Boots of stone"));
            assertFalse(text(tabs, "Items").contains("Ice cooler"));
            selector.setSelectedItem(TASKS.search("Grimy Lizard")[0].monster);
            assertEquals("None", text(tabs, "Items"));

            panel.update(TASKS.search("Black dragons")[0]);
            String protection = text(tabs, "Items");
            assertTrue(protection.contains("Fire protection"));
            selector.setSelectedItem(TASKS.search("Baby black dragon")[0].monster);
            assertEquals("None", text(tabs, "Items"));
            selector.setSelectedItem(TASKS.search("Brutal black dragon")[0].monster);
            assertEquals(protection, text(tabs, "Items"));

            panel.update(TASKS.search("Brine rats")[1]);
            assertTrue(text(tabs, "Items").contains("Spade"));
            selector.setSelectedItem(TASKS.search("Rats")[0].monster);
            assertEquals("None", text(tabs, "Items"));
        });
    }

    @Test
    public void notesAppearInTheirOwnSectionsAndResetOnTaskChange() throws Exception
    {
        SwingUtilities.invokeAndWait(() ->
        {
            TaskSelectedPanel panel = new TaskSelectedPanel(() -> {});
            TaskTabs tabs = find(panel, TaskTabs.class);
            panel.update(TASKS.search("Drakes")[0]);
            assertTrue(text(tabs, "Items").contains("Kebos Diary"));
            assertFalse(text(tabs, "Masters").contains("Kebos Diary"));
            panel.update(TASKS.search("Dust devils")[0]);
            assertTrue(text(tabs, "Masters").contains("Slayer reward points"));
            assertFalse(text(tabs, "Items").contains("Kebos Diary"));
            panel.update(TASKS.search("Black dragons")[0]);
            assertFalse(text(tabs, "Masters").contains("Slayer reward points"));
            assertTrue(text(tabs, "Locations").contains("King Black Dragon"));
            panel.update(TASKS.search("Zombies")[0]);
            assertTrue(text(tabs, "Locations").contains("except Zogres and Zombie monkeys"));
            panel.update(TASKS.search("Ankou")[0]);
            assertNotNull(button(tabs, "Slayer task guide"));
            assertNotNull(button(tabs, "Ankou"));
            assertFalse(text(tabs, "Locations").contains("King Black Dragon"));
        });
    }

    @Test
    public void everySelectableMonsterLoadsItsOwnBundledPortrait() throws Exception
    {
        SwingUtilities.invokeAndWait(() ->
        {
            TaskSelectedPanel panel = new TaskSelectedPanel(() -> {});
            for (TaskMatch match : TASKS.search(""))
            {
                for (Monster monster : match.task.monsters)
                {
                    panel.update(new TaskMatch(match.task, monster));
                    Icon icon = portrait(panel);
                    assertNotNull(monster.name, icon);
                    assertTrue(monster.name, icon.getIconWidth() > 0 && icon.getIconWidth() <= 128);
                    assertTrue(monster.name, icon.getIconHeight() > 0 && icon.getIconHeight() <= 128);
                    assertEquals(monster.name, ((ImageIcon) icon).getDescription());
                }
            }
        });
    }

    private static Icon portrait(Container panel)
    {
        return find(panel, JLabel.class, label -> label.getIcon() instanceof ImageIcon).getIcon();
    }

    private static JButton button(TaskTabs tabs, String label)
    {
        return find(tab(tabs, "Wiki"), JButton.class, button -> label.equals(button.getText()));
    }

    private static String text(TaskTabs tabs, String name)
    {
        return ((JTextPane) tab(tabs, name)).getText().trim();
    }

    private static Container tab(TaskTabs tabs, String name)
    {
        for (int i = 0; i < tabs.getTabCount(); i++)
        {
            if (name.equals(tabs.getToolTipTextAt(i)))
            {
                return (Container) tabs.getComponentAt(i);
            }
        }
        throw new AssertionError("Missing tab " + name);
    }
}

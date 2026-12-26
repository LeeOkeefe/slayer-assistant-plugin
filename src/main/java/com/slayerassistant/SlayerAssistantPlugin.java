package com.slayerassistant;

import com.slayerassistant.domain.Icon;
import com.slayerassistant.presentation.panels.MainPanel;
import net.runelite.client.plugins.Plugin;
import net.runelite.client.plugins.PluginDescriptor;
import net.runelite.client.ui.ClientToolbar;
import net.runelite.client.ui.NavigationButton;

import javax.inject.Inject;
import javax.inject.Provider;

@PluginDescriptor(
    name = "Slayer Assistant",
    description = "Look up Slayer assignments, monsters, locations and equipment",
    tags = {"slay", "slayer", "task", "assistant"}
)
public class SlayerAssistantPlugin extends Plugin
{
    @Inject
    private ClientToolbar clientToolbar;

    // RuneLite installs its Swing theme after injection, before startUp().
    @Inject
    private Provider<MainPanel> panelProvider;

    private NavigationButton navButton;

    @Override
    protected void startUp()
    {
        navButton = NavigationButton.builder()
            .tooltip("Slayer Assistant")
            .icon(Icon.SLAYER_SKILL.getImage())
            .priority(10)
            .panel(panelProvider.get())
            .build();
        clientToolbar.addNavigation(navButton);
    }

    @Override
    protected void shutDown()
    {
        clientToolbar.removeNavigation(navButton);
        navButton = null;
    }
}

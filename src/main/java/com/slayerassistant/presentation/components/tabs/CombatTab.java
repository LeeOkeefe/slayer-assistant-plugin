package com.slayerassistant.presentation.components.tabs;

import com.slayerassistant.domain.Monster;
import org.apache.commons.lang3.StringUtils;

import java.util.Set;
import java.util.TreeSet;

public class CombatTab extends TextTab
{
    public void update(Monster monster)
    {
        Set<String> styles = new TreeSet<>();
        Set<String> attributes = new TreeSet<>();
        for (Monster.Version version : monster.versions.values())
        {
            styles.addAll(version.attackStyles);
            version.attributes.forEach(attribute -> attributes.add(attributeLabel(attribute)));
        }

        String summary = "Attack styles\n" + String.join(", ", styles)
            + "\n\nAttributes\n" + (attributes.isEmpty() ? "None" : String.join(", ", attributes));
        if (monster.versions.size() > 1)
        {
            summary += "\n\nAcross " + monster.versions.size() + " eligible versions";
        }
        showText(summary);
    }

    private static String attributeLabel(String attribute)
    {
        switch (attribute)
        {
            case "vampyre1":
                return "Tier 1 Vampyre";
            case "vampyre2":
                return "Tier 2 Vampyre";
            case "vampyre3":
                return "Tier 3 Vampyre";
            default:
                return StringUtils.capitalize(attribute);
        }
    }
}

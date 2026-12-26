package com.slayerassistant.domain;

import com.slayerassistant.SlayerAssistantPlugin;
import net.runelite.client.util.ImageUtil;

import javax.swing.ImageIcon;
import java.awt.Color;
import java.awt.image.BufferedImage;

public enum Icon
{
    COMBAT("/images/combat.png"),
    COMPASS("/images/compass.png"),
    INVENTORY("/images/inventory.png"),
    SLAYER_SKILL("/images/slayer_icon.png"),
    WIKI("/images/wiki.png");

    private final String file;

    Icon(String file)
    {
        this.file = file;
    }

    public BufferedImage getImage()
    {
        return ImageUtil.loadImageResource(SlayerAssistantPlugin.class, file);
    }

    public ImageIcon getIcon()
    {
        return new ImageIcon(getImage());
    }

    public ImageIcon getIcon(Color color)
    {
        return new ImageIcon(ImageUtil.recolorImage(getImage(), color));
    }
}

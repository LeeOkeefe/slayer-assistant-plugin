package com.slayerassistant.domain;

import java.net.URI;
import java.net.URISyntaxException;

public final class WikiLink
{
    public final String name;
    public final String url;

    private WikiLink(String name, String url)
    {
        this.name = name;
        this.url = url;
    }

    public static WikiLink forPage(String label, String title)
    {
        try
        {
            String path = "/w/" + title.replace(' ', '_');
            URI uri = new URI("https", "oldschool.runescape.wiki", path, null);
            return new WikiLink(label, uri.toASCIIString());
        }
        catch (URISyntaxException e)
        {
            throw new IllegalArgumentException("Invalid Wiki page " + title, e);
        }
    }
}

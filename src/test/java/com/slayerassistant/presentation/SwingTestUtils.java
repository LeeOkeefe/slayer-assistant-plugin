package com.slayerassistant.presentation;

import java.awt.*;
import java.util.function.Predicate;

public final class SwingTestUtils
{
    private SwingTestUtils()
    {
    }

    public static <T> T find(Container root, Class<T> type)
    {
        return find(root, type, component -> true);
    }

    static <T> T find(Container root, Class<T> type, Predicate<T> matches)
    {
        for (Component child : root.getComponents())
        {
            if (type.isInstance(child) && matches.test(type.cast(child)))
            {
                return type.cast(child);
            }
            if (child instanceof Container)
            {
                T match = find((Container) child, type, matches);
                if (match != null)
                {
                    return match;
                }
            }
        }
        return null;
    }
}

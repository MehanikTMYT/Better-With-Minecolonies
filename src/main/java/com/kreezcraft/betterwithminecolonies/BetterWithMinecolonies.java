package com.kreezcraft.betterwithminecolonies;

import net.neoforged.fml.common.Mod;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * Better With Minecolonies - data-only mod.
 *
 * <p>All content lives under {@code data/betterwithminecolonies/recipe/}.
 * The mod has no registry object and no MineColonies code dependency;
 * every optional-mod recipe is gated by a {@code neoforge:registered} condition.</p>
 */
@Mod(BetterWithMinecolonies.MOD_ID)
public final class BetterWithMinecolonies {
    public static final String MOD_ID = "betterwithminecolonies";
    private static final Logger LOGGER = LoggerFactory.getLogger("Better With Minecolonies recipes");

    public BetterWithMinecolonies() {
        LOGGER.info("Better With Minecolonies {}: recipe pack loaded (data-driven mod)", MOD_ID);
    }
}

# Better With Minecolonies — Minecraft 26.1.2 / NeoForge 26.1.2 port

Port of `gitlab.com/kreezxil/Better-With-Minecolonies` (branch `1.21` is the base)
to Minecraft 26.1.2 / NeoForge 26.1.2.81+ / Java 25.

## Environment (proven Colonial Compendium family stack)
- ModDevGradle (net.neoforged.moddev) 2.0.147, Gradle 9.2.1 wrapper
- Java 25 toolchain; NeoForge 26.1.2.122 build dep; runtime minimum 26.1.2.81
- License: MIT (upstream)

## Migrations
1. Build system: ForgeGradle 3/NeoGradle-7 style (1.21.1) -> ModDevGradle 2.0.147
   (matches Regrowth / EMI-Compendium / ModUpdater in /root/home/forks).
2. `neoforge.mods.toml`: minecraft range `[26.1.2,26.2)`, neoforge `[26.1.2.81,)`,
   loaderVersion `[4,)`. No MineColonies dependency (upstream has none).
3. `pack.mcmeta` removed: NeoForge 26.1 family mods (MineColonies 0.0.11, Colonypathing)
   ship without one; the loader synthesizes pack metadata.
4. All 78 recipe JSONs migrated to the 26.1.2 codecs (vanilla `mc-sources-26.1.2`):
   - ingredients are `ItemHolderCodec`/`HolderSetCodec` driven now:
     `{"item": "minecraft:x"}` -> `"x"`, `{"tag": "t"}` -> `"#t"`,
     object arrays -> string arrays (156 replacements);
   - results: `{"id": ...}` (ItemStackTemplate) — upstream already matched;
   - smelting field `cookingTime` -> `cookingtime` (1 replace), `experience` kept;
   - recipe book `category` is optional (defaults MISC) — left out, as upstream.
5. Conditions: NeoForge 26.1 dropped `neoforge:item_exists`; its replacement is
   `neoforge:registered` (`RegisteredCondition`, registry defaults to ITEM):
   `{"type":"neoforge:item_exists","item":"morecharcoal:charcoal_block"}`
   -> `{"type":"neoforge:registered","value":"morecharcoal:charcoal_block"}`
   (6 files: 4 charcoal variants + simple_dive_gear).
6. Java entry class moderned to slf4j logging (Log4j LogManager direct use removed).

## Not changed (preserved on purpose)
- All recipe shapes/counts/conditions from upstream branch 1.21 (the newest):
  master-branch `recipes/` content is a strict subset of `1.21` branch `recipe/`.
- Duplicated recipe pair `reverse/white_wool.json` &
  `reverse/white_carptet_to_wool.json` (file-name typo is upstream's; they load as
  distinct registry ids betterwithminecolonies:...->white_wool).
- `convert_recipes.py` kept at repo root as a provenance/auditing tool.

## QA performed (2026-10-24)
1. `gradlew build` on NL (Linux, OpenJDK 25.0.4.1): BUILD SUCCESSFUL;
   `build/libs/betterwithminecolonies-26.1.2-1.12.13-port1.jar`.
2. `gradlew build` on Windows 11 dev PC (Temurin 25.0.4.1): BUILD SUCCESSFUL — cross-platform reproducible.
3. Dev dedicated server locally (`gradlew runServer`, Nogui, Java 25):
   - mod resolved and loaded: `Better With Minecolonies (betterwithminecolonies)`;
   - entry class logged `recipe pack loaded (data-driven mod)`;
   - `RecipeManager: Loaded 1587 recipes` — vanilla + this pack, with
     **zero** `Syntax error in recipe` / parse / duplicate-recipe errors, so all 78
     JSON recipes + 6 conditional recipes parsed successfully;
   - `Done (6.447s)` clean boot, no related WARN/ERROR;
   - only vanilla-noise warnings (command ambiguity, first-boot server.properties).
4. Jar audit: 99 entries, 78 recipe JSONs, unpacked mods.toml correct.
5. Toolchain note: ModDevGradle `downloadAssets` run insists on Java 21 for the
   asset index — local QA machine needed Temurin 21 installed (foojay.io was
   unreachable from the PC; NL uses its system JDK).

## Verification still requiring an interactive game client (Claude)
- Recipe-book/crafter UX: MineColonies crafters seeing the new recipes;
- no visual regressions (pure data mod — no renders registered);
- integration balance check vs Colonial Recipes pack (kept separate on purpose).

## Verification notes for integrators
- No entry of the mod references `minecolonies:` namespace — zero code/API coupling
  with MineColonies, so integration risk is data-level only (recipe ids/collisions).
- Check in game: no duplicate-recipe warnings for `reverse/white_*`, and that
  MineColonies crafters see the new vanilla recipes where intended (in-game UX check).


## Codex small fixes — 2026-10-25

Manifest fix: Implementation-Version now uses project.version so the existing file.jarVersion metadata resolves correctly. Gradle build passed and build/libs JAR manifest reports 1.12.13-port1. This rebuild is a new local artifact; previously exported canonical files were not overwritten.

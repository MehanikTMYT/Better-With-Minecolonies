# HANDOFF TO CLAUDE — Better With Minecolonies port integration

Date: 2026-10-24. Author of the port: OpenCode agent (MehanikTMYT workstation fleet).

## What is being handed over
Port of `gitlab.com/kreezxil/Better-With-Minecolonies` to
Minecraft 26.1.2 / NeoForge 26.1.2.81+ / Java 25.

- **Branch**: `port/26.1` (`5cce9c8` + line-ending chore `1d54dcf`), base branch of upstream: `1.21`.
- **Repo (working clone on NL)**: `nl:/root/home/forks/Better-With-Minecolonies`
- **Mirror (working clone on PC)**: `C:\Users\Pitte\Projects\Better-With-Minecolonies` (synced via git bundle, no push to GitLab)
- **CANONICAL BUILD — NL, ДO NOT RE-RUN for SHA parity**:
  `fi:/root/home/exports/betterwithminecolonies-26.1.2-1.12.13-port1.jar` (30 486 bytes)
  PC-built artifact kept for cross-platform diff reference only:
  `fi:/root/home/exports/betterwithminecolonies-26.1.2-1.12.13-port1-pc.jar` (manifest timestamp differs — expected)
- Build stack: ModDevGradle 2.0.147, Gradle 9.2.1 wrapper (copied from Regrowth),
  Java 25 (Temurin/ubuntu 25.0.4.1), NeoForge 26.1.2.122 build dep, runtime min 26.1.2.81.

## What was already verified (do not redo)
1. `gradlew build` green on Linux (NL) and Windows (PC).
2. Dev server boot (`gradlew runServer` on PC): mod resolved & loaded, entry class logs
   `recipe pack loaded (data-driven mod)`, `Loaded 1587 recipes`, **zero** syntax/duplicate
   recipe errors, `Done (6.447s)`. Full log excerpt in `PORT_NOTES_26_1_2.md` (QA section).
3. All 78 recipe JSONs converted to 26.1.2 codecs (plain `id` strings, `#tag` form,
   `cookingtime`, `neoforge:registered` conditions). Verification of item IDs done against
   decompiled vanilla `mc-sources-26.1.2` on NL.
4. Jar audit: 99 entries, 78 recipe JSONs present.

## Integration checklist for Claude
- [ ] Merge with **Colonial Recipes** pack — ensure no attempt to double-register the same
      vanilla-target recipe ids from both packs (`betterwithminecolonies:*` namespace is separate; conflicts
      can only be balance-level, not registry-level).
- [ ] Known upstream quirk kept on purpose: two near-duplicate recipes
      `reverse/white_wool.json` & `reverse/white_carptet_to_wool.json` (same output, two ids) —
      decide keep/merge during rebalance.
- [ ] Rebalance targets (upstream outputs preserved strictly in port):
      `minecolonies/coal_to_diamond` (9 coal_block -> 1 diamond), `minecolonies/diamond_block_from_emerald_blocks`,
      `create/stupid_*` recipes, washed_carpet 8x outputs, flowers & coral economy.
- [ ] Optional-mod conditions to keep or prune per modpack contents:
      `morecharcoal|charcoalblock|sbmcharcoalblock|vanillatweaks|wtbw_core|simpledivegear`.
- [ ] In-game client checks: recipe book categories (MISC default), MineColonies crafters
      accepting new recipes, no EMI/Zh patch needed.
- [ ] Do not change code of MineColonies itself for this integration.

## Environment gotchas (valuable for future agents)
- `api.foojay.io` unreachable from the Windows PC — install JDK locally (Temurin 21 for
  ModDevGradle `downloadAssets` + Temurin 25 toolchain) instead of hoping auto-provisioning works.
- ModDevGradle pinned asset-task Java = 21 (independent of project Java 25).
- Sync protocol PC <-> NL: `git bundle create .. <branches>` → `scp` → `git fetch <bundle> <branch>`
  + `git branch -f` (branch checkout dance). Never push to GitLab origin.

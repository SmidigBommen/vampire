target: aiventure3d
role: implement
step: verify-0
seen: 1
first_run: aiventure3d-32-20261128-1900
---
**What happened:** The smoke gate failed on the town area: p95 frame time was 66.6 ms against a baseline of 50.1 ms (commit 4fbc1f5) and a limit of 60.1 ms. Wilderness (50.0 ms), dungeon (50.1 ms) and fight (50.1 ms) passed, so the regression is specific to town.

**Cause:** unknown. The evidence shows only the town frame times and that the other three areas passed. It does not show what made town slower or whether the change touched town rendering.

**Rule:** When the smoke frame-time gate fails for one area, profile that area's frame cost in Chromium on an idle host and fix the game code path, without editing execution/frames.mjs or the stored baseline.

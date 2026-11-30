Implement the issue below in this repository. The issue is the specification; nobody has refined it. You are working in a git worktree on a branch made for this change.

## The issue

{{spec}}

## How your work is judged

1. These commands must pass; run them yourself before you finish:
{{checks}}
2. A browser smoke test is run afterwards (see the repository's `execution/` folder). Keep it working and update it where the issue changes what it walks through.
3. An independent reviewer reads your diff against the issue while those checks run. Code that treats a bot, a seed or a test differently from a real player is rejected, and so is a requirement of the issue that is missing or only claimed.

Nobody else writes tests for this change. For every point under the issue's "Done when" (or its equivalent), add a test next to the existing ones that fails without your change, and say in your summary which test covers which point. A point that only a browser can show gets a step in the smoke test instead.

If a file or fact the issue relies on is wrong (a missing file, an asset that does not meet what the issue says about it), stop early: return a `summary` that names it with the measured values, and build nothing around it.

## About this repository

{{notes}}

## Rules

- Stay inside the issue's scope. Do not change behaviour it tells you to leave alone.
- Follow the conventions of the surrounding code. Add tests for what you build, next to the existing ones.
- Do not commit; the factory commits for you.
- If the issue is impossible or contradicts the code, implement the closest correct thing and explain in your summary.

## Lessons from earlier runs

{{lessons}}

When done, return a `summary` for the pull request: what you built, the choices you made and the measurements you took. Leave `disputes` empty.

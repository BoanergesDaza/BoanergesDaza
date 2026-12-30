# Night City README Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A night-city profile README whose SVGs are drawn by code and refreshed daily.

**Architecture:** `data.py` turns GitHub data into one plain dict; `render.py` turns that dict into SVG strings; `build.py` wires them and writes files. A GitHub Action runs `build.py` daily.

**Tech Stack:** Python 3 standard library only, `unittest`, GitHub Actions, GitHub GraphQL.

**Spec:** `docs/superpowers/specs/2026-12-30-readme-ciudad-nocturna-design.md`

## Global Constraints
- No third-party Python packages, image generators, external stat cards or 3D graphic.
- Night-city style: dark blue gradient sky, warm lit windows. No blueprint, no rainbow.
- Readable at 900 px: rendered text at least 13.5 px. Every image has alt text; every SVG has `<title>` and `viewBox`.
- Stars, PRs, issues and current streak are drawn only when greater than zero. No rank.
- Gentle CSS animation only (window twinkle, neuron pulse), off under `prefers-reduced-motion`.
- Labels inside images are in English, like the current README. Existing bio and texts are kept.

## Review Focus
- A year with zero contributions: 52 empty lots, no division by zero.
- No commit languages (`Σc = 0`): the panel says "no data yet".
- One huge week: tallest building stays inside the canvas, 1-commit weeks stay visible.
- API failure or GraphQL `errors`: non-zero exit, previous files untouched.
- Language names with `&` or `<`: escaped, SVG stays valid.

## Task 1: Data

**Files:** Create `scripts/readme_art/__init__.py`, `scripts/readme_art/data.py`, `tests/test_data.py`

**Interfaces — produces:**
- `fetch(user: str, token: str) -> dict` (raw GraphQL `user` object; raises `RuntimeError` on HTTP error or `errors`)
- `summarize(raw: dict) -> dict` with keys `total:int`, `weeks:list[int]` (last 52, oldest first), `longest_streak:int`, `current_streak:int`, `weekly_mean:float` (total/52), `stars:int`, `prs:int`, `issues:int`, `languages:list[[str,int]]` (top 3 by commits, then `"Other"` holding the rest and repos without a language)

GraphQL fields: `contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}} totalPullRequestContributions totalIssueContributions commitContributionsByRepository(maxRepositories:100){repository{primaryLanguage{name}} contributions{totalCount}}}` and `repositories(ownerAffiliations:OWNER,first:100){nodes{stargazerCount}}`.

- [ ] Write tests: `test_keeps_last_52_weeks` (53 weeks in, 52 out, oldest dropped); `test_streaks` (days `1,1,0,1,1,1,0` → longest 3, current 3: a zero on the last day does not break it); `test_languages` (`PowerShell 9, Python 4, JavaScript 3, none 5, Go 1, Rust 1` with Go and Rust below JavaScript → `Other` 7); `test_empty_year` (all zero, `languages == []`); `test_graphql_errors_raise`.
- [ ] Run `python3 -m unittest discover -s tests -v`; expect import failure.
- [ ] Implement `data.py` with `urllib.request`.
- [ ] Run tests; expect PASS. Commit `feat: collect profile stats`.

## Task 2: Drawings and build

**Files:** Create `scripts/readme_art/render.py`, `scripts/build.py`, `tests/test_render.py`, `data/stats.json`, `assets/readme/{hero,equations,skyline,languages,stats}.svg`

**Interfaces — consumes:** `summarize` dict. **Produces:** `hero()`, `equations()`, `skyline(s)`, `languages(s)`, `stats(s)`, each `-> str`; `build.py [--from-json data/stats.json]` (without the flag it fetches using `GITHUB_TOKEN` and `USERNAME`, and rewrites the JSON).

- Widths: hero, equations, skyline `viewBox` 1200; languages and stats 600.
- Equations, verbatim: `K·u = F`, `EI·w'''' = q`, `xₙ₊₁ = xₙ − f(xₙ)/f'(xₙ)`, `θ ← θ − η∇ℒ`, `ℒ = ℒ_data + λ‖EI·û'''' − q‖²`.
- Skyline: one `<g class="building" data-commits="N">` per week with a commit, one `<g class="lot">` per empty week; lit windows = `min(N, windows)`; height proportional to the busiest week with a visible minimum.
- Languages: output layer of a network, `pᵢ = cᵢ / Σc`, edge width by share.

- [ ] Write tests: `test_svgs_parse` (all five parse, have `title` and `viewBox`); `test_skyline_52_slots` (buildings + lots == 52, also for an empty year); `test_outlier_week` (weeks with 1 and 500: every rect has `y >= 0`, the 1-commit building height `>= 20`); `test_no_languages` ("no data yet"); `test_escapes_names` (`C&<`); `test_hidden_zeros` (no "Stars", "PRs", "Issues", "Current streak" at 0; each appears when 2); `test_failed_fetch_keeps_files` (fetch raises → non-zero exit, existing file unchanged).
- [ ] Run tests; expect failure.
- [ ] Implement `render.py` and `build.py`; render everything in memory before writing any file.
- [ ] Seed `data/stats.json` with real values: days from `https://github.com/users/boanergesdaza/contributions`, languages PowerShell 9, Python 4, JavaScript 3, Other 12. If the page is unreachable, say so and leave seeding to the first Action run; never commit invented numbers.
- [ ] Run tests (PASS) and `python3 scripts/build.py --from-json data/stats.json`.
- [ ] Screenshot each SVG with Playwright at 900 px and check overlap, clipping and text size. Commit `feat: draw night city assets`.

## Task 3: README and workflow

**Files:** Modify `README.md`; create `.github/workflows/readme-art.yml`; delete `.github/workflows/profile-3d.yml`, `profile-3d-contrib/`, `assets/readme/section-*.svg`, `assets/astronaut.gif` only if nothing references it.

- Order: hero, LinkedIn button, bio and focus texts, equations, stack badges, skyline, languages + stats at 49% each.
- Workflow: daily cron, `workflow_dispatch`, `push` to `main` on `scripts/**`; `permissions: contents: write`; `actions/checkout@v4`; runs tests, then `build.py` with `USERNAME: ${{ github.repository_owner }}`; commits `data/` and `assets/` only when changed.

- [ ] Make the edits.
- [ ] Run tests, then check that every local image in `README.md` exists and no `github-readme-stats`, `streak-stats` or `profile-3d` text remains; expect none.
- [ ] Commit `feat: switch profile README to night city` and push the branch.
- [ ] Tell the user the daily refresh starts only after merging to `main`, where the first real run must be checked.

# Guidelines

None for the moment.


# The task to work on

## Step 1 (done)

The `main` branch should become more general-purpose, by removing the engine customizations below. The `custom-engine` branch preserves the current behaviour, so the code behind them is deleted, not left unused.

### Kontantinsats, mortgage rate and `KOSTNAD/MÅN`

- Remove the monthly cost from the report: `KOSTNAD/MÅN` in the band, the `INOM 10 000 KR/MÅN` cell, and the assumptions paragraph in *Kort svar*.
- Remove the code behind it (`monthly_cost()`, `fee_after_increase()`, `capped_bid()`, `CASH`, `INTEREST`, `MONTHLY_CAP`, and the tax relief and amortisation constants).
- Announced fee increases (`hojning` in `facts.ASSOCIATION_RISK`) stay: the association's grade uses them.

### `MOTIVERAT VÄRDE`

- Remove it from the whole report: the cell in the band, the *Från bedömt slutpris till motiverat värde* steps, the two columns and their average in *Bedömt mot verkligt slutpris*, and the mentions in the general texts.
- Remove the premium and the association deduction as price terms, with their code. The measures of debt and maintenance that the association's grade is built on stay.
- **The maximum bid becomes J_hög**, the upper bound of *bedömt slutpris*, and its cell says so. At a **fixed price**, the price is tested against the upper bound of *bedömt andrahandsvärde*.
- In the ranking tables, the column *Motiverat mittvärde* is replaced by *Förväntat slutpris*.
- Accepted consequence: the association's debt and upcoming maintenance no longer affect any price. They show in the association's grade, the ranking and the risk texts.

### The filter on the association's grade and "tomträtt"

- Every flat in the run that can still be bought is ranked and gets its own section, whatever its association's grade (*Okänd* included) and whether or not the association owns its land.
- "Tomträtt" does not count against a flat in the ranking. It is still shown under *Markupplåtelse* in the flat's section.
- The red warning against bidding before the accounts are read is shown for every flat graded *Okänd*, not only for those on request.
- *Övriga bostäder* keeps only the table of sold and withdrawn flats.
- Remove the three "tomträtt" entries (-4 %) from `valuation.OBJECT_FACTOR`: no other "tomträtt" flat has one, and the sold flats do not support a general deduction. The entry for `kvarngatan22` stays.

### Scope

- **Code and documentation only.** The flats that the filter used to hide lack pictures, `CAPTIONS`, `RANK_REASONS` and other content. That is filled in during the next `/update-analysis` run, and the build stops until then with the list from `missing_per_property()` (see *Decisions*, point 1).
- `src/common/` is left untouched, `REGLER.md` included: it is mirrored with the house analysis, which still uses *motiverat värde*. The two columns are dropped on this side only, and `AGENTS.md` says where this repository differs from `REGLER.md`.
- `AGENTS.md`, `MODELL.md` and the `update-analysis` skill are updated in the same change.
- The model is checked before and after, see *Decisions*, point 4.

### Decisions

1. **Missing nature rating.** Without the filter, a ranked flat with no entry in `_GREEN_RATING` crashes `build_report.py` with a `KeyError` when `RANK_GRADES` is built, before the galleries are saved and before `missing_per_property()` runs. A missing rating is therefore ranked as `Ej bedömd` (0 points). `missing_per_property()` still reports it as missing, so the build stops and such a flat is never printed.
2. **Outdated texts on flats that have left the list.** Nothing will be done. Some of their texts refer to the old filter ("står utanför urvalet på tomträtten"), but they are no longer printed.
3. **Intro and headers of *Bedömt mot verkligt slutpris*.** The shared intro in `common/final_prices.py` says "De tre sista kolumnerna", but only two remain. This report gets its own intro and headers in `build_report.py`. `src/common/` stays untouched.
4. **Checks, before and after.**
   - `backtest.py` and `backtest.py --downturn`: the results should be identical, since neither uses `OBJECT_FACTOR` or the maximum bid.
   - `method_figures.py`: among the sold flats, only `frejgatan37` should change, because its "tomträtt" entry is removed.
   - The maximum bids of the 58 flats in the run from 2026-12-13, which have since left the list: each should stay the same or fall, never rise.
5. **Wording in the report.**
   - The note under the ranking tables says that for a flat sold at a fixed price, *Förväntat slutpris* is the expected *andrahandsvärde*.
   - *Kort svar* works for a list with a single flat (today it would print "Ett bostäder står i den sparade listan på Booli"), and no longer calls the list a saved list.

## Step 2

Make `/update-analysis` work on a fresh clone of `main`, with no list set, and with other agent CLIs such as OpenAI Codex.

### Comparables in the repo

- The current comparables are committed: `src/raw/slutpriser.json` (sold prices per area) and `src/raw/berikning.json` (fee, build year, asking price and fittings of the comparables).
- `.gitignore` no longer ignores these two files, nor `src/raw/salda.json` (next section). The rest of `src/raw/` (downloaded web pages) stays ignored, so the rule becomes `/src/raw/*` with three exceptions.
- Both files are committed again when a run has updated them.
- Why: without them a fresh clone can never build the report. `enrich.py` imports `valuation.py`, which exits when there are no enriched comparables, and `enrich.py` is what creates them. Downloading everything again would also take about 7 hours.
- `AGENTS.md` and the comment in `.gitignore` say that a fresh clone cannot build the report (decision 2026-12-02). Both are updated.
- `.gitattributes` gets the line `src/raw/*.json text eol=lf`, after the one that exempts `src/raw/` from line-ending conversion. The two price files have Windows line endings today, so without it the first update from a Mac or Linux would show about 178,000 changed lines.

### Sold flats in the repo

- The section *Bedömt mot verkligt slutpris* is in the report from the first run on a fresh clone. It needs the facts from the sold flats' own Booli pages, which are not in git (44 MB with the other flats' pages).
- Those facts are committed in a separate file, `src/raw/salda.json` (89 KB): for each of the 205 sold flats, the fields that `sold.from_html()` reads from its page, such as final price, sale date, asking price, fee and fittings.
- **Reading:** `sold.facts_of()` uses the flat's saved page in `raw/obj/` when there is one, and otherwise its entry in `salda.json`. Nothing else needs to know about the file.
- **Storing:** each successful build of the report adds the flats sold since the last one, and updates those whose page is on disk. It never removes a flat, since a clone lacks the pages of the older ones. The file is committed with the two price files. Its first version is written by calling the same function directly in this pull request, since no report can be built until a list is set.
- The departed flats without a recorded sale are left out. The section does not use them, and with them in the file `final_prices.py` would check Booli for their sales in every user's runs.
- Accepted consequence: every user's report shows these 205 flats, and their own sold flats are added over time.

### The list's address

- On a fresh clone the address of the Booli list is empty. `/update-analysis` then stops before doing anything else and asks the user for the booli.se URL. Once set, it is no longer asked for.
- The address moves from `booli_list.LIST_URL` to a git-ignored file, so that a commit never puts one user's list in everyone's clone.
- `src/lista.json` and `src/visningsstart.json` also belong to one user's run: they are removed from git and ignored.

### The browser

- The skill stops at the start if the agent has no tool that controls the user's own signed-in browser, and says what to install: Claude in Chrome for Claude Code, the Codex Chrome extension for Codex. A browser without the user's sign-in is not enough, since a saved list on Booli requires it.
- The skill and `AGENTS.md` describe the browser by what it must do, and name Claude in Chrome only as an example.

### Codex

- Codex reads the skill from `.agents/skills`, and it is started with `$update-analysis`.
- `disable-model-invocation` in `SKILL.md` is a Claude Code setting. The same rule for Codex goes in `.agents/skills/update-analysis/agents/openai.yaml` (`allow_implicit_invocation: false` under `policy`).

### Claude Code

- Claude Code finds a project's skills only in `.claude/skills`. On this machine that is a link to `.agents/skills`, but git cannot store the link: it tracks a second copy of `SKILL.md` there instead.
- **The second copy leaves git:** `.agents/skills/update-analysis/SKILL.md` becomes the only tracked one. The copy is removed with `git rm --cached`, so the link on this machine stays. Otherwise a fresh clone has a real folder in the link's place, and creating the link fails. `.gitignore` already ignores `/.claude/skills`.
- `README.md` therefore has a paragraph for Claude Code users: create the link once, from the root, before running the skill. Codex users skip it.
  - Windows: `cmd /c "mkdir .claude & mklink /J .claude\skills .agents\skills"`
  - Mac and Linux: `mkdir -p .claude && ln -s ../.agents/skills .claude/skills`
- `AGENTS.md` names the skill by its path in `.agents/skills`.
- `custom-engine` and `friends` still track the copy, so switching to one of them and back to `main` removes the link. The same command creates it again.

### The notes the skill relies on

- Step 4 of the skill says that the broker-specific tricks are "i projektets minne". That is Claude Code's private memory on this machine, so a fresh clone and Codex lack them. The six notes move into the repo, split by when they are needed.
- **In `SKILL.md`, in the steps they concern:** Booli's changing ids (*Att läsa listan*) and Booli's wrong map point (*Att lägga till ett nytt objekt*). They are traps in work done from the list, and could be missed in a separate file.
- **In a new `.agents/skills/update-analysis/maklare.md`:** the brokers' document vaults, how to read the accounts' PDFs, and Nordr's web price. They are looked up one broker at a time, and the list keeps growing, so they are not loaded on every run.
- `SKILL.md` points to `maklare.md` by its full path from the root, and says that new broker tricks are written there, not in an agent's private memory.
- Once their content is in the repo, the six private notes on this machine are deleted, with their lines in the `MEMORY.md` index. Otherwise Claude Code here keeps seeing duplicates that go out of date.

### README

- A minimalistic `README.md` at the root, in Swedish, centered on how the project is used: what it produces, what must be installed (Python, `reportlab`, `Pillow`, `pypdf`, `pymupdf`, a browser extension), and how to run `/update-analysis <date>` (`$update-analysis` in Codex), including the question about the list's URL the first time.
- A paragraph for Claude Code users on creating the link to the skill (see *Claude Code*).
- `pypdf` reads the text of the associations' documents when `pdftotext` is missing, and the agent uses `pymupdf` for tables and scanned accounts.

### Removing the current list

- Remove the current list from the codebase: its address, `lista.json`, the `liljeholmsvagen10` row in `facts.NOT_ANALYSED`, and the mentions of the current and the previous list's address in `AGENTS.md`, the skill and the code comments.
- The departed flats in `facts.ALL` stay: the model's checks and the association grades are built on them.
- The expressions of interest are empty on a fresh clone, unlike the sold prices. The slugs move from `facts.EXPRESSED_INTEREST` in the code to a git-ignored file that `facts.py` reads, so that new entries are never committed. The current 37 move to that file on this machine. They also remain in the git history and in the `custom-engine` and `friends` branches, which are not rewritten.

### Bugs to fix in the same change

1. `source_manifest.py` drops every document that is not on disk from the tracked `src/docs/kallor.json`, which on a fresh clone is all of them, and `--gaps` does so too. The entries of documents not on disk should be kept, and `--gaps` should only read.
2. Messages that name files that no longer exist: `berika.py` (`method_figures.py`, `try_terms.py`) is now `enrich.py`, and `data_objekt.py` (`refresh_listings.py`) is now `facts.py`.
3. The opening comment of `build_report.py` still says that only the flats that pass `SELECTION` are ranked. Step 1 removed that filter, so the comment is corrected.

### Scope

- `src/common/` is left untouched, since it is mirrored with the house analysis.
- The model is not changed.
- `AGENTS.md` and the `update-analysis` skill are updated in the same change.

### Checks

- `backtest.py` and `method_figures.py` give identical results before and after on this machine.
- In a fresh clone: the scripts that need the list stop and ask for the URL; `method_figures.py` and `enrich.py --missing` run without crashing; and no script leaves `kallor.json` changed.
- In a fresh clone, the README's Windows command creates the link, and `.claude/skills/update-analysis/SKILL.md` can be read through it.
- `git ls-files .claude` lists nothing.
- The test against the sold flats gives the same result in the fresh clone as on this machine, flat by flat. (Tried in a scratch clone: identical, 205 sold flats and a mean error of 6.82 %.)

### Decisions

1. The list's address, `lista.json`, `visningsstart.json` and the expressions of interest are git-ignored. `visningslogg.json` stays in git.
2. "The current list" does not include the departed flats.
3. Codex is supported where its Chrome extension works. The extension is set up through the Codex desktop app, and it is not confirmed that it works from the Codex CLI. If it does not, the skill stops there.
4. The three bugs are fixed in this pull request.
5. The README is in Swedish.
6. The three files in `src/raw/` contain addresses and prices copied from Booli. If the GitHub repo is public, they become public too, and remain in the git history.
7. After a run, a commit shares that user's flats through `facts.py` and `visningslogg.json`. This is accepted, and nothing is done about it.
8. Switching to `custom-engine` or `friends`, where the files in `src/raw/` are not tracked, removes them from disk. This is accepted. They are committed on `main`, so switching back restores them, and no special handling is needed.
9. The second copy of `SKILL.md`, in `.claude/skills`, leaves git on `main`. `custom-engine` and `friends` are not changed.

# IPEDS Research Companion, version 3

A Claude conversation that answers questions from federal IPEDS data, flexibly, with every number computed from IPEDS
and its method visible, maintainable by one person. The design is `docs/V3_PROPOSAL.md`. Owner decisions for version 3
are in `DECISIONS.md`; version 2's are in version 2's `dictionary/DECISIONS.md`.

The owner is a statistician and former institutional researcher: strong in R, moderate in SQL, not a software engineer.
Explain decisions in plain language, and explain Python and git terms when they come up.

## Where things stand

- **Stage:** 0 (setup) done when the owner approves it. Next: stage 1, the worked example (one view on real data,
  for the owner to understand before anything is built). Stages and gates: `docs/V3_PROPOSAL.md`, section 11.
- **Version 2 stays live throughout** and is in maintenance mode.

## How we work

- **Propose before building.** `docs/V3_PROPOSAL.md` is the design. Build to it; do not redesign it. For a new feature
  or a change in behaviour, write a short proposal (which layer and which files it touches, what it would cost) and wait.
- **Questions get answers, not edits.** If the owner asks a question or wants to talk something through, answer and
  stop. Change no file until the owner says "go".
- **Stop for review** at the end of every stage, and of every step the owner names. Write a report to
  `docs/reports/STAGE_<n>.md` (what was built, test and evaluation results, line counts, open questions), written so a
  fresh session can start from it with this file and the proposal alone.
- **Measure.** Every change is run against the relevant evaluation sets (proposal, section 7): no drop on the turns
  a change touches; the overall score within the usual range (judged on two runs when in doubt, since runs vary by
  about ±3 turns). Gold answers for new sets are computed independently of the app. Long runs: start them, tell the
  owner, and stop; do not poll.
- **DECISIONS.** Every owner decision gets a dated line with its reason in `DECISIONS.md`, in the same part of the
  work. Nothing decided lives only in a chat or a report.
- **No special-case patches.** A wrong answer is fixed in the concept map, a view definition or the general step,
  with a test; never with a rule for one phrasing.
- **Commit and push only when the owner says so.** Before every push, the **history check**: no keys, credentials,
  logs, data files, session IDs or email addresses in any commit being pushed, and the only author is the owner's
  GitHub **no-reply address** (`user.email` is set for this repository; never commit with a personal address).
- **Never write to shared logs.** Version 2's Google Sheet question log (tabs "questions" and "feedback") and version
  2's `logs\` folder are version 2's live record; version 3 never writes to them, and tests and prototype runs never
  write to any shared log. When version 3 calls version 2's code, it always passes version 2's `Log` an explicit folder
  (version 3's own `logs\`, or a temporary folder for tests and runs): `Log()` with no folder is the only form that
  writes to version 2's `logs\` and, when the sheet settings are set, to the sheet. Never use version 2's page code
  (`page\`), which makes `Log()` with no folder. Version 1's Google Sheet is never written to either.
- **Never commit secrets.** The API key stays in an environment variable or an untracked secrets file. Data, logs and
  credentials are in `.gitignore`.

## Running things

- **`.venv` only.** Version 3 has its own Python environment, `.venv` in this folder (ignored by git). Run everything
  with `.venv\Scripts\python.exe`, never the main Python. Version 2's packages are installed in it from version 2's
  `requirements.txt` at the same pinned versions. **Install nothing else without the owner's approval.**
- Version 2's code is found through `.venv\Lib\site-packages\ipeds_v2.pth`, a one-line file pointing to
  `..\ipeds-research-companion-v2` (DECISIONS.md, 2026-12-07). Check the link: `.venv\Scripts\python.exe scripts\check_v2_link.py`
- Version 3's settings are in `settings.py` (not `config.py`, which is version 2's). Every path is set there, relative
  to this folder and overridable by an environment variable.

## Where things are

- **This folder** is version 3: its own git repository (`github.com/yul13011/ipeds-research-companion-v3`, private).
- **Version 2** is at `..\ipeds-research-companion-v2`. Its code is used, not changed: **version 2 stays untouched**
  while it is in maintenance mode, and Render builds from version 2's repository. The one database
  (`..\ipeds-research-companion-v2\data\ipeds_v2.sqlite`: raw store, catalog and dictionary tables) and the dictionary
  folder live there. Read the database in place; never copy it into this folder or into git; never write to it.
- **Version 1** (retired, kept as history) is: the repository at the top of `IPEDS Project\` (`gradrate-explorer`),
  `..\agent-redesign`, `..\Gradrates`, `..\outputs`, and version 1's Google Sheet. **Never modify any of them** (never
  edit, move, delete or write to anything there) without the owner's approval.
- `..\IPEDS Data` holds IPEDS's original release files and codebooks. Read only.

## Design principles (proposal, section 3)

1. **Every number comes from executed code:** a tested operation, or a query or analysis whose method is shown. Never
   from the model's memory or from arithmetic in its prose.
2. **Code does what has a right answer; the model does what needs judgement.** Code finds variables, applies
   conventions, computes and checks. The model understands the question, plans, chooses tools, asks, and explains.
3. **Tested path first.** When a tested operation can answer, the model uses it. Its own SQL is for what the operations
   can't do.
4. **The raw data is never changed** and is the source of truth. Everything else reads it.
5. **Knowledge is written once, in the dictionary, and reviewed there.** The views are generated from it, the
   operations and checks read it, and none of it lives in the model's instructions.
6. **The model never reads the codebook.** It sees search results, views and tool outputs, all prepared by code.
7. **Honest decline over a confident guess.** When nothing fits reliably, say so, offer the nearest verified figure,
   and log the gap so it can be filled.
8. **Associations, not causes; show the method.** Analytical answers use association language, state the schools,
   years and base, and show their query and code.

## Glossary (proposal, section 13): use these names everywhere

| Term | Meaning |
| --- | --- |
| **Raw store** | IPEDS's survey data, unchanged: one table per survey, releases stacked with a year column |
| **Catalog** | IPEDS's codebook sheets for all releases (tables, variables, code labels); read by the build only |
| **Concept map** | The dictionary: the owner's knowledge connecting questions to IPEDS variables, plus conventions, general rules and topics |
| **Dictionary** | The CSV files in version 2's `dictionary` folder; loaded into the database as `dict_` tables |
| **Semantic layer** | Generated views and shared building blocks that present the raw store as tidy tables |
| **View** | A saved query that looks like a table but stores no data; it reads the raw tables each time it is queried |
| **Derived tables** | NCES's own "frequently used derived variables" tables (`DRV…`) |
| **Search index** | The tables the search reads: the concept map plus the catalog's titles and code labels, prepared by the build |
| **Tested operation** | One of version 2's calculations (look up, trend, rank, list, breakdown, group figure, count, school against group), offered to Claude as the `get_data` tool and tested by version 2's tests |
| **Tested path** | Answering with a tested operation |
| **Analysis path** | Answering with Claude's own SQL on the views, and Python |
| **Topic** | A broad concept mapped to a set of related measures |
| **Convention functions** | Functions any query can call: pooled rate, weighted mean, share of reporting schools, latest year held |
| **Gap** | A question the app could not answer reliably, logged for review |
| **Front door** | A way users reach version 3: the MCP server or the web app |

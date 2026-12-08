# Version 3 proposal: a Claude conversation with IPEDS data

Drafted Dec 6, 2026, by Claude in chat with Eva Li · **the working version 3 proposal since Dec 7, 2026** · the previous version is kept as a backup in version 2's `docs/archive/V3_PROPOSAL_2026-12-06_backup.md` · moved to version 3's repository on Dec 8, 2026

**Related documents:** `V2_IMPROVEMENT_PLAN.md` (version 2's improvements, in version 2's `docs` folder); `dictionary/DECISIONS.md` (every owner decision); the handoff note in the claude.ai Project (`claude/V3_HANDOFF.md`).

**How to read this.** Sections 1–3 say what version 3 is and why. Section 4 describes the architecture, layer by layer. Sections 5–8 describe how it works, how correctness is kept, how it is evaluated and how it is maintained. Sections 9–11 cover cost, risks and the build stages. Section 12 lists decisions made and open. Section 13 defines the terms used throughout; **the same names are used everywhere in this document, and builders should use them too.** Each section opens with a short summary.

---

## 1. What version 3 should be

*Summary: a conversation with Claude that answers questions from IPEDS data, flexibly, with every number computed from IPEDS and its method visible, maintainable by one person.*

### 1.1 Requirements

1. **Feel like a Claude chat:** vague questions, follow-ups, pushback, explanations.
2. **Handle open analysis:** shares, comparisons, trends, correlations, regressions, custom groups.
3. **Never get a number wrong silently:** every figure computed from IPEDS, with its method visible.
4. **Be maintainable by one person:** a new IPEDS year each fall, variables that change, mistakes that are catchable.
5. **Serve the public at modest cost, and expert users more deeply.**

### 1.2 What it is not

- **Not a source of causal conclusions.** IPEDS is observational. Version 3 describes associations and says what would be needed for a causal claim.
- **Not a forecaster.** No predictions of future figures.
- **Not a source of non-IPEDS figures presented as IPEDS.** Anything from outside IPEDS (for example a web-confirmed list of women's colleges) is labelled as such.

### 1.3 Success criteria (measured, section 7)

| Measure | Target for the switch (to be confirmed after the prototype) |
| --- | --- |
| Standard questions (the existing question set) | At least version 2's score (about 94–95%) |
| Conversations (the 31-conversation set) | Clearly above version 2's 52 of 83 turns; held-back third not below version 2 |
| Analysis set (new, section 7) | Agreed level after the prototype; every error visible in the shown method |
| Numbers not traceable to a tool result | Zero (enforced by code) |
| Cost per question | Within the cost ceiling (section 9) |
| Speed | Most answers within about 20 seconds; long work shows progress and can be stopped |

---

## 2. From version 2 to version 3

*Summary: version 2's form-filling design reached its limit; version 3 keeps almost everything version 2 built and replaces only the way a question is turned into a computation.*

### 2.1 What version 2 taught

- **Form-filling has a ceiling.** In version 2, a small model (Haiku) fills in one structured request per question, chosen from a fixed menu of operations. Improvements A, B and C (memory, explanations, look-around) raised the conversation score from 44 to about 52 of 83 turns, short of the target of 66; Sonnet scored no better than Haiku on the same design. The limit is structural.
- **Every new kind of question needed a new operation.** "What percentage of schools…", "is there a relationship between…", "controlling for size" each required new code: the patch-by-patch growth the owner wanted to avoid.
- **Most errors were data-knowledge errors, not language errors:** variables whose year is in the name, public and private variables with identical titles, coded answers, cohorts, rates that must be pooled. Version 2 fixed these one family at a time in step 5.
- **From version 1:** an agent that navigated IPEDS's raw codebooks itself got lost. The codebooks (one workbook per year, 50-plus tables, about 2,600 variables and 12,000 code rows each; the graduation-rate table alone has 42 cohort codes) are too complex to navigate inside a conversation.

### 2.2 What carries over from version 2

| Version 2 piece | Role in version 3 |
| --- | --- |
| The database's 59 survey tables (IPEDS data stacked across ten releases, year as a column, names and values unchanged) | The **raw store** |
| The database's 7 codebook tables (`TABLES`, `VARTABLE`, `VALUESETS`, …) | The **catalog** |
| The dictionary (17 CSV files; `dict_` tables in the database) | The core of the **concept map** |
| The search (`path/shortlist.py`) | The **search tool** |
| The operations (request, resolve, fetch, show) | The **tested operations** tool |
| The school directory, groups, nicknames, main-campus rule | Shared building blocks |
| The evaluation sets (about 400 questions and conversations) | The baseline evaluation |
| Hosting, the dataset pipeline, the question log, feedback, tester link, Stop button | Reused |

### 2.3 What is new, and what is retired

**New:** the **semantic layer** (generated views over the raw store); Claude (Sonnet, Opus for hard analysis) in a conversation loop that chooses tools; read-only SQL on the views and a Python sandbox; checks on model-written SQL and on causal wording; topics in the concept map; the analysis and exploratory evaluation sets; an MCP server as a second front door.

**Retired:** version 2's form-filling instructions and its single-call request; the follow-up merge rules (already removed in version 2); new menu operations (after version 2's step 5, new kinds of questions go to the analysis path).

---

## 3. Design principles

*Summary: eight rules every later section follows.*

1. **Every number comes from executed code:** a tested operation, or a query or analysis whose method is shown. Never from the model's memory or from arithmetic in its prose.
2. **Code does what has a right answer; the model does what needs judgement.** Code finds variables, applies conventions, computes and checks. The model understands the question, plans, chooses tools, asks, and explains.
3. **Tested path first.** When a tested operation can answer, the model uses it. Its own SQL is for what the operations can't do.
4. **The raw data is never changed** and is the source of truth. Everything else reads it.
5. **Knowledge is written once, in the dictionary, and reviewed there.** The views are generated from it, the operations and checks read it, and none of it lives in the model's instructions.
6. **The model never reads the codebook.** It sees search results, views and tool outputs, all prepared by code.
7. **Honest decline over a confident guess.** When nothing fits reliably, say so, offer the nearest verified figure, and log the gap so it can be filled.
8. **Associations, not causes; show the method.** Analytical answers use association language, state the schools, years and base, and show their query and code.

---

## 4. Architecture

*Summary: seven layers. The raw data and IPEDS's codebook are kept exactly as published. The owner's knowledge (the concept map) and the generated views (the semantic layer) make the data understandable and safe to query. Tools, the agent and two front doors sit on top.*

```
 IPEDS data and codebooks, all releases (never changed)
        │  loaded by the build, as in version 2
        ▼
 1. RAW STORE ─────────── one table per survey, releases stacked with a year column;
        │                  names and values exactly as IPEDS publishes them
        │
 2. CATALOG ───────────── IPEDS's codebook sheets for all releases (tables, variables,
        │                  code labels). Read by the build only
        │
 3. CONCEPT MAP ───────── the dictionary: plain names, synonyms, terms, subjects, groups,
        │                  rates, conventions, general rules by kind of variable, topics.
        │                  Drafted by Claude, reviewed by the owner; grows from use
        ▼
 4. SEMANTIC LAYER ────── views generated by survey from the concept map and the catalog,
        │                  starting from NCES's derived tables; shared building blocks
        │                  (institutions, groups, convention functions). Views store nothing
        ▼
 5. TOOLS ─────────────── search · find schools and groups · tested operations · describe
        │                  a view · read-only SQL on views · Python sandbox · explain ·
        │                  what IPEDS has
        ▼
 6. AGENT ─────────────── Claude in a loop: plans, chooses tools (tested path first),
        │                  answers; code checks every number and causal wording
        ▼
 7. FRONT DOORS ───────── MCP server (owner and expert users) · web app (the public)
```

### 4.1 Raw store

- **What it is:** IPEDS's survey data, exactly as published.
- **What it contains:** one table per survey component (`ADM`, `GR`, `C_A`, `EFA`, `OM`, `F_F1A`, `F_F2`, `F_F3`, `COST2_NETPRICE`, the derived tables `DRV…`, and so on), with each release's table stacked and a `year` column added (2024 = the 2024-25 release). Variable names, codes and values are unchanged. Version 2's database holds 59 such tables, about 33 million rows, for the ten releases 2015-16 to 2024-25.
- **Where it comes from:** version 2's database (`ipeds_v2.sqlite`), loaded from each release's Access file in `IPEDS Data`. Version 3 uses version 2's file; it does not keep a second copy.
- **How it is built:** by version 2's build (`build/build_dictionary.py --full`).
- **How it is maintained:** each fall, the new release is loaded by the same build.
- **Used at question time:** **yes.** Every number is read from it, through the views or the tested operations.
- **Where a variable was renamed between releases,** both names appear as columns; the concept map links them.

### 4.2 Catalog

- **What it is:** IPEDS's own codebook: for every table and variable, its title, description and code labels, for every release.
- **What it contains:** the sheets of each release's documentation workbook (`IPEDS202425Tablesdoc.xlsx` and so on): `tables` (about 50 tables a release), `varTable` (about 2,600 variables), `valueSets` (about 12,000 code rows, with how many schools reported each code), `newVariables`. In version 2's database: `TABLES`, `VARTABLE` (23,991 rows across releases), `VALUESETS` (124,493 rows) and related tables.
- **Where it comes from:** loaded unchanged by version 2's build; a year column is the only addition.
- **How it is used:** **by the build only.** It supplies IPEDS's titles, descriptions and code labels to the search index and to the views, and it shows what changed in each new release (new, renamed and retired variables).
- **Used at question time:** **no.** The model never reads it (principle 6). When a tool shows IPEDS's definition of a variable, it is the copy the build made.

### 4.3 Concept map

- **What it is:** the knowledge that connects how people ask questions to where IPEDS stores the answers, plus the conventions for computing correctly. It is version 2's dictionary, extended.
- **What it contains:**
  - **plain names and synonyms** for measures; **terms** (everyday words and their readings); **subjects** (e.g. computer science = CIP 11.01 + 11.07); **groups** and **nicknames**; the **main-campus rule**;
  - **rates** as numerator and denominator; **category sets** (income bands, race by gender, Outcome Measures cohorts);
  - **conventions:** rates pooled from counts; "average" of dollar amounts = mean per school; net price weighted by aided students; shares of schools use the schools that reported the variable as the base; no year asked = the latest year held;
  - **general rules by kind of variable,** so new concepts follow the conventions without a row of their own (any rate built from counts is pooled; a public/private twin takes each school's own form);
  - **topics** (new): a broad concept mapped to a set of related measures (e.g. "admissions outcomes" = admission rate, applicants, yield, share submitting test scores), so a broad question unfolds into its measures;
  - **outside-IPEDS topics** (what IPEDS does not collect, and where to look), **concepts** and the **glossary**.
- **Where it comes from:** version 2's `dictionary` folder (`measures.csv`, `terms.csv`, `category_codes.csv`, `rates.csv`, `school_groups.csv`, `concepts.csv`, `outside_ipeds.csv`, …), which the build loads into the database as `dict_` tables.
- **How it is built and grown:** Claude Code drafts new rows from the catalog and its knowledge of IPEDS; the owner reviews them. It is **not a gate:** a question about an unmapped concept goes to the search and, if needed, an honest decline that logs the gap; frequent gaps become new reviewed rows (section 8).
- **What should change from version 2:** keep IPEDS's own text (titles, descriptions) in the catalog and the owner's knowledge in the concept map, rather than mixing both in `measures.csv`; make year and form explicit columns where they matter.
- **Used at question time:** **yes,** through the search index, the tested operations, the convention functions, the checks and the explanations.

### 4.4 Semantic layer

- **What it is:** a set of **views**: saved queries that present the raw store as tidy, readable tables. A view stores no data; each time it is queried, it reads the raw tables. So it adds almost no size and cannot go out of date.
- **What it contains:**
  - **Views by survey,** generated systematically rather than one concept at a time:
    - NCES's **derived tables** (`DRVADM`, `DRVEF`, `DRVEF12`, `DRVC`, `DRVGR`, `DRVOM`, `DRVF`, `DRVHR`, `DRVAL`, `DRVCOST`; 501 variables in 2024-25) presented with readable names and years handled. These are figures NCES has already computed and publishes (e.g. graduation rates, admission rate, percent by race, per-FTE finance ratios);
    - the **hard raw tables** (`GR`, `C_A`, `EFA`, `OM`, the finance forms, net price) reshaped so that codes become labelled columns (cohort type, award level, race, gender, income band) and counts sit beside rates.
  - **Shared building blocks:** `institutions` (one row per school and year: name, state, sector, level, main campus, HBCU, Title IV status, which surveys it reported to); **groups**; **convention functions** (pooled rate, weighted mean, share of reporting schools, latest year held).
- **Rule for figures:** for one school, or each school, use NCES's derived figure (authoritative, matches College Navigator); for groups, combined subgroups or combinations NCES does not publish (e.g. race by gender), pool from the raw counts, and check that the two agree for single schools within rounding.
- **Known limits of the derived tables:** rates without the counts behind them; only the combinations NCES chose; one cohort per release; whole-number rounding; child-campus figures derived from allocation factors (NCES's note), which can differ from the raw tables.
- **How it is built:** a build script writes each view's SQL from the concept map and the catalog. Every column records its raw source.
- **How it is verified:** at every build, each view must pass identity checks (parts add to totals; rates equal numerator over denominator; income bands weight back to the all-incomes figure) and match NCES's published figures and the tested operations for sample schools and years. A failure stops the build.
- **How it is maintained:** regenerated automatically when the raw store or the concept map changes.
- **Stored tables:** only if a topic proves too slow as a view, and then rebuilt at every build from the same definition.
- **Used at question time:** **yes.** Claude's own SQL queries the views.

### 4.5 Tools

| Tool | What it does | Built from |
| --- | --- | --- |
| **search** (`find_measures`) | Returns a short ranked list of candidate measures, terms, topics and sets for some words: plain description, relevant codes only, years held, and which view or operation to use | Version 2's search, reading the search index (concept map plus the catalog's titles and code labels) |
| **find schools and groups** (`find_schools`) | Names, nicknames, main campuses, systems, groups; returns IDs, official names, group members | Version 2's directory, groups, main-campus rule |
| **tested operations** (`get_data`) | Runs one of version 2's operations (look up, trend, rank, list, breakdown, group figure, split, count, share of reporting schools, school against group) with its fields (measures, schools or groups, period, `schools_shown`, `years_shown`, breakdown, filters) | Version 2's request, resolve, fetch and show code |
| **describe a view** (`describe_data`) | A view's columns in plain words, universe, years, codes, applicable conventions | Generated from the concept map |
| **read-only SQL** (`run_query`) | Runs Claude's SQL on the views; returns rows and the SQL | Read-only connection; views only; time limit (20 s, as version 2); row cap |
| **Python sandbox** (`analyze`) | Statistics and charts on query results: shares, distributions, correlations, regressions | No network; session files only; time and memory limits |
| **explain** | A concept, glossary entry, measure definition or code label, with its source | Concept map; catalog text copied by the build |
| **what IPEDS has** (`what_exists`) | Whether IPEDS collects something, the years held, and where to look if not | Outside-IPEDS topics; years-held tables |

**How a tool call works:** each tool has a description and a set of fields. Claude replies with a tool call (the tool's name and the fields filled in); code checks the fields, runs the tool and returns the result to Claude. For example, "Ivy League graduation rates over the last 10 years, each school" becomes one call to `get_data` with operation = group, the measure from the search, group = Ivy League, period = 2015–2024, `schools_shown` = each, `years_shown` = each. The computation is version 2's tested code.

**Analysis recipes** (tested methods for group comparison, before and after with a comparison group, correlation) are **not** part of the design yet. Claude can carry out these analyses with SQL and Python; whether recipes are needed for consistency is decided after the prototype (section 12).

### 4.6 Agent

- **Model:** Claude Sonnet for the conversation; Opus for hard analysis if measurements support it; possibly Haiku for simple lookups. Chosen by measurement (section 9).
- **Loop:** read the conversation; decide; call tools; read the results; repeat as needed; answer. Section 5 gives the order of preference.
- **Instructions:** how to work (tested path first, plan first for broad or causal questions, state schools, years and base, association language, honest decline), not IPEDS facts (principle 5).
- **Memory:** the whole conversation, including its own tool calls and results, trimmed to recent turns plus a summary when long. Offers are remembered; questions about an earlier answer are answered from its result.

### 4.7 Front doors

| | MCP server | Web app |
| --- | --- | --- |
| What it is | The tools offered to Claude's own app (Claude Desktop, Claude Code, claude.ai custom connectors) | The owner's page, open to anyone with the link |
| Conversation | Claude's app | Built with the Claude Agent SDK |
| Page (chat, tables, charts, Stop, "How I got this answer", feedback) | Claude's app | Built; much reused from version 2 |
| Checks on the reply (section 6) | **Not possible:** the reply is written inside Claude's app; tools guarantee what they return, and tool descriptions instruct Claude to state only returned figures and show queries | All checks on every reply |
| Cost guard, question log, tester link | Not needed (users' own Claude) | Reused from version 2 |
| Who it suits | The owner and expert users who can judge answers and read a query | The public |

### 4.8 Which layers are used at question time

| Layer | Used at question time? |
| --- | --- |
| Raw store | **Yes:** every number is read from it, through the views or the tested operations |
| Catalog | No: build time only |
| Concept map | **Yes:** through the search, operations, convention functions, checks and explanations |
| Semantic layer | **Yes:** Claude's own SQL queries the views |
| Tools, agent, front doors | **Yes** |

---

## 5. How a question is answered

*Summary: Claude decides how to answer; tested operations come first; its own SQL is for what they can't do; broad or causal questions get a plan first; when nothing fits reliably, the app says so and logs the gap.*

### 5.1 The order of preference

**Tested path:**
1. **A tested operation,** whenever one fits: a school's figure, a trend, a ranking, a list, a breakdown, a group figure, a count or share of schools, a school against its group.

**Analysis path:**

2. **Claude's own SQL on the views** (and Python for statistics), when no operation fits: correlations, regressions, custom groups, unusual combinations, multi-step analysis.

**Before either, when needed:**

3. **Plan first** for broad, exploratory or causal questions: propose the measures and approach, and ask one question, before running.

**When nothing fits reliably:**

4. **Honest decline:** say what IPEDS has or doesn't, offer the nearest verified figure, and log the gap (section 8).

Code checks the order in testing: a question that a tested operation could answer but that was answered with Claude's own SQL is flagged.

### 5.2 Worked example 1: a standard question

*"Yale's graduation rate over the last 10 years."*
1. Claude calls **search** ("graduation rate"): the bachelor's 6-year rate.
2. Claude calls **tested operations**: operation = trend, school = Yale, period = the last ten releases, `years_shown` = each.
3. Code runs version 2's tested calculation and returns the table with "Interpreted as".
4. Claude writes a short answer around it; the number check passes.

The result is the same as version 2's: common questions keep version 2's reliability.

### 5.3 Worked example 2: an analysis question

*"Is admission rate related to graduation rate at private nonprofits?"*
1. **search:** the `admissions` view (admission rate) and the `grad_rates` view (bachelor's 6-year rate).
2. **find schools and groups:** private nonprofit, four-year, reporting admissions.
3. **read-only SQL** (written by Claude) joins the two views for those schools, in one year, through `institutions`.
4. **Python sandbox:** the correlation, the number of schools, a scatter chart.
5. The answer gives the correlation, the number of schools and the year, describes it as an association, and shows the query and code. It is labelled as the analysis path.

### 5.4 Worked example 3: a broad, causal question

*"What is the impact of the test-optional policy on admissions rate?"*

**Turn 1, plan first:**
1. Claude recognises a causal question ("impact") and broad concepts.
2. **search:** "test-optional policy" → the admissions view's test policy (required / optional / blind, every fall from 2015); "admissions rate" → the admission rate, and the topic "admissions outcomes" (applicants, yield, share submitting scores).
3. **read-only SQL:** how many schools had each policy each fall, showing when schools switched (most for fall 2021).
4. Claude replies with a plan: IPEDS can't show the causal effect, but can compare the change in admission rate before and after for schools that switched against schools that kept requiring tests; it asks which schools to include.

**Turn 2, after the user chooses private nonprofit four-year schools:**

5. **read-only SQL and Python:** switchers and stayers defined; the same schools in both years; admission rates pooled from counts; the change for each group and the difference between them; a check that the two groups are comparable before the switch.
6. The answer gives the table and plain sentences, with the required caveats (schools chose their policy; the COVID shock coincides with the switch; a small comparison group), the method shown, and next steps offered.

### 5.5 What the user sees

- The answer, with tables and charts from tool results.
- **"Interpreted as":** the schools, measures, years and base used.
- **The path used** (tested operation, or custom analysis), and for custom analysis the query and code, in "How I got this answer".
- Progress steps while working, and a Stop button.
- Thumbs and comments (web app).

---

## 6. Correctness: how numbers are kept right

*Summary: errors are prevented at build time by verified views and at question time by checks on every reply and every model-written query.*

### 6.1 At build time

- **Views verified:** identity checks, NCES published figures, and agreement with the tested operations for sample schools and years (section 4.4). A failure stops the build.
- **Dictionary and database in step:** the app refuses to start if the code's dictionary differs from the database's (as in version 2), and a pre-push check blocks a push whose dictionary differs from the published dataset.
- **Every concept-map row checked** against the catalog: each named variable exists for that release and table, and holds the kind of value claimed.

### 6.2 At question time

| Check | What it catches | Action |
| --- | --- | --- |
| **Number check** | A number in the reply not found in any tool result (years, counts of schools and the user's own numbers excepted) | The reply is corrected or replaced by a plain version written by code |
| **SQL checks** on Claude's queries | An average taken over a rate column; mixed years within a figure; a public variable used for a private school; a share without a stated base | Flagged to Claude, which must fix the query before answering |
| **Causal-language check** | "Impact", "effect", "caused" without the association caveat | The caveat is required |
| **Claims about IPEDS** | "IPEDS doesn't collect X" not backed by `what_exists` or `explain` | Removed |
| **Internal tags** | Shortlist tags (e.g. G1, M3) leaking into the reply | Removed (as version 2) |
| **Path label and method shown** | An analysis answer without its query | Required |

---

## 7. Evaluation

*Summary: every change is measured against fixed sets of questions with known answers; the prototype must answer specific questions about the design.*

### 7.1 The sets

| Set | Size | Source |
| --- | --- | --- |
| Question set | about 250 turns | Version 2 (`docs/evaluation/questions.csv`) |
| Conversations | 31 conversations, 83 turns, 10 held back | Version 2 |
| Questions about the answer, finance, coverage, manual-testing | about 200 turns | Version 2 |
| **Analysis set** (new) | about 30 questions: shares, comparisons, correlations, regressions, custom groups | Drafted by Claude Code as a separate file; answers computed independently by SQL on the raw store; reviewed by the owner |
| **Exploratory set** (new) | about 15 broad or causal questions | Graded on the plan, the measures chosen, the caveats and the method, not only the figures |

### 7.2 Metrics

- Accuracy by set; the held-back conversations reported separately.
- Cost and time per question.
- The share of questions answered by the tested path, the analysis path, a plan, or a decline.
- For the analysis path: whether the method was sound and consistent between runs.

### 7.3 Rules

- Run the relevant sets on every change; **no drop on the turns a change touches, overall score within the usual range** (judged on two runs when in doubt, since model runs vary by about ±3 turns).
- Gold answers for new sets are computed independently of the app.

### 7.4 What the prototype must measure

1. How often questions land on the views or the tested operations.
2. How often the search finds the right measure.
3. How often the app must decline, and why.
4. Whether Claude's own analyses are consistent and correct without analysis recipes.
5. Cost and speed per question, by model.

---

## 8. Maintenance

*Summary: one person can maintain version 3 because the raw data and codebook are loaded unchanged, the views are generated, and the owner's work is reviewing a short list of flagged changes.*

### 8.1 Each new IPEDS release (each fall)

1. **Load** the release's data and codebook (the build, as in version 2).
2. **Compare codebooks:** list new, renamed and retired variables and changed code labels.
3. **Propose concept-map updates:** most rows extend themselves (IPEDS's naming is regular); Claude Code proposes rows for what changed.
4. **Owner review** of the proposed rows only.
5. **Regenerate the views** and run the build checks (section 6.1).
6. **Run the evaluation sets.**
7. **Publish** the new dataset revision and deploy.

### 8.2 The learning loop

- Logged gaps (honest declines) and thumbs-down feedback are reviewed regularly.
- A frequent gap becomes a proposed concept-map row or view column, reviewed by the owner, then part of the next build.
- New questions from real users that worked well or badly are added to the evaluation sets.

### 8.3 Where things live

- **Version 3's code and documents:** `ipeds-research-companion-v3` (its own folder and repository). Version 2's code is installed into it as a package.
- **The raw store, catalog and dictionary:** in version 2 (one source of truth); version 3 reads version 2's database file.
- **Decisions:** `DECISIONS.md` in each repository, for its own decisions.

---

## 9. Models, cost and hosting

*Summary: a capable model costs more per question than version 2; the cost is controlled by tested operations, prompt caching, model choice by task and a spending guard.*

- **Models:** Sonnet for the loop; Opus for complex analysis if measurements justify it; Haiku possibly for simple lookups. Chosen from the prototype's measurements.
- **Cost:** version 2 costs about $0.0013 a question. Version 3 is expected to cost perhaps a few cents a question (several tool calls on a larger model), to be measured. The **cost ceiling** per question and per day is an owner decision after the prototype; the spending guard (version 2: $2 a day, 40 questions per conversation) is reused and adjusted.
- **Speed:** standard questions a few seconds; analysis perhaps 5 to 20 seconds, with progress shown and a Stop button.
- **Database engine:** version 2 uses SQLite. DuckDB is designed for analytical queries and could be much faster for views over large tables; benchmark both in the prototype before deciding.
- **Hosting:** Render, as version 2. Version 3 reads the same database; when hosted, its build installs version 2's code from GitHub, pinned to a tested version. A Render disk attaches to one service only, so sharing the database means either one service for both versions or a second disk.
- **The MCP server:** locally first, on the owner's PC beside the database, connected to Claude Desktop (the official Python MCP package, installed in `.venv` with approval); online later as a custom connector. Read-only public data, so no logins; the same time limits and request caps as the app.

---

## 10. Risks and safeguards

| Risk | Safeguard |
| --- | --- |
| A plausible but wrong query by Claude (wrong denominator, mixed years, averaged rates, near-miss variable) | Broad, verified views; convention functions; SQL checks; the method shown and labelled; the analysis set run regularly |
| Claude uses its own SQL where a tested operation fits | Instruction plus a flag in testing; measured on the evaluation sets |
| The model gets lost in IPEDS's complexity (version 1's failure) | Designed out: the model never reads the codebook; the search and the views digest it |
| A question nothing can answer reliably | Honest decline, nearest verified figure, gap logged (section 8.2) |
| Associations read as causes | Association language required and checked; plans for causal questions; caveats in the answer |
| Inconsistent methods between runs | Measured in the prototype; analysis recipes added only if needed |
| Cost per question | Tested operations for common questions; prompt caching; model by task; spending guard |
| Slower answers | Progress steps and Stop button; tested operations are fast |
| Unsafe queries or code | Read-only database; views only; time and row limits; Python sandbox with no network |
| No reply checks on the MCP route | Expert users only; tools return only verified results; queries shown |
| A view or concept-map row is wrong | Build checks against identities, NCES figures and tested operations; every column traced to its raw source |
| The concept map lags behind IPEDS changes | The annual procedure lists what changed; the build fails if a mapped variable no longer exists |

---

## 11. Build stages

*Summary: set up, understand the semantic layer on one real example, build a small MCP prototype, decide, then build the app and widen the views.*

Version 2 stays live throughout. Each stage stops for owner review.

| Stage | What | Gate |
| --- | --- | --- |
| **0. Setup** | The `ipeds-research-companion-v3` folder and repository; version 2's code installed as a package; settings pointing to version 2's database; this document moved in; `CLAUDE.md` for version 3; the top-level README; the credentials check | Owner approves the setup |
| **1. Worked example** | One view on real data (net price for a few schools): the raw table, the view's SQL and a query's result side by side | Owner understands and approves the semantic-layer design |
| **2. V3.0a MCP prototype** | The tools module (search, find schools, tested operations, describe, read-only SQL); the first views (admissions, enrollment, graduation rates, net price) with build checks; the MCP server connected to Claude Desktop; a test harness (Claude through the API with the same tools); the analysis and exploratory sets; SQLite against DuckDB benchmark | **Decision gate:** the section 7.4 measurements, and the owner's own testing, show the design works |
| **3. V3.0 Web app** | The conversation loop (Claude Agent SDK); the Python sandbox; all checks (section 6); explain, what IPEDS has, memory of results; the page (reused from version 2) with the path, query and code shown | Success criteria (section 1.3) met locally |
| **4. V3.1 Broad views** | Views for every survey (completions, finance with the three forms, staff, aid, Outcome Measures, cost); concept-map topics; version 2's remaining step 5.5 items as shared logic (discount rate, non-Pell rate, women's colleges list, mergers, the SAT rule) | Evaluation sets pass; no regression |
| **5. V3.2 Outside knowledge** | Web search for lists IPEDS lacks (confirmed by the owner); suggesting measures for a goal | The relevant questions pass |
| **6. V3.3 Switch** | Hosting; the switch test (all sets, real users' questions, cost and speed on the host, owner test); point the live link to version 3; version 2 remains the way back | Owner approves the switch |

---

## 12. Decisions

### 12.1 Made

| Decision | Date |
| --- | --- |
| Build version 3 as a Claude conversation with IPEDS data, tested operations first, Claude's own SQL for the rest | Dec 4, 2026 |
| Two front doors on one set of tools: MCP server and web app | Dec 2, 2026 |
| Version 3 in its own folder and repository; version 2's code installed as a package; one database and dictionary, in version 2 | Dec 6, 2026 |
| The raw data and codebook are never changed | Dec 6, 2026 |
| The semantic layer is views generated from the concept map and catalog, verified at every build; stored tables only where a view is too slow | Dec 6, 2026 |
| The model never reads the codebook; the search and the views prepare it | Dec 6, 2026 |
| The concept map is drafted by Claude and reviewed by the owner; it grows from use and is not a gate | Dec 6, 2026 |
| No new menu operations in version 2 after its step 5 | Dec 4, 2026 |

### 12.2 Open

| Question | When |
| --- | --- |
| Analysis recipes: needed for consistency, or not? | After the prototype (section 7.4) |
| SQLite or DuckDB | After the prototype's benchmark |
| Models by task, and the cost ceiling per question and per day | After the prototype |
| May Claude ever query the raw tables directly (with checks), or only the views? Default: views only | After the prototype |
| Success-criteria targets (section 1.3) | After the prototype |

---

## 13. Glossary

| Term | Meaning in this document |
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

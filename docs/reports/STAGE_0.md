# Stage 0 report: setup

Dates: 2026-12-07 to 2026-12-08. Stage 0 of `docs/V3_PROPOSAL.md`, section 11. No version 3 features were built.
Decisions are in `DECISIONS.md` (2026-12-07 and 2026-12-08). A fresh session can start from `CLAUDE.md`, the proposal
and this report.

## 1. What was set up

| Step | Result |
| --- | --- |
| 1. Folder and environment | `ipeds-research-companion-v3\` with its own `.venv` (Python 3.12.10, the same as version 2). Version 2's 65 pinned packages installed from version 2's `requirements.txt`, no failures, `pip check` clean, every version identical to version 2's `.venv`. Nothing else installed. |
| 1. Link to version 2 | `.venv\Lib\site-packages\ipeds_v2.pth`: one line, `..\..\..\..\ipeds-research-companion-v2`. Version 2's modules (`config`, `path`, `page`, `tools`, `build`) import from version 2's own folder. No file added to version 2. |
| 1. Settings | `settings.py`: version 2's folder and database found relative to this folder (`..\ipeds-research-companion-v2\data\ipeds_v2.sqlite`), overridable by `IPEDS_V2_ROOT` and `IPEDS_LOCAL_DB` (the same variable as version 2). No machine-specific path. Named `settings.py` because version 2's `config.py` is importable here. |
| 1. Check | `scripts\check_v2_link.py`: confirms version 2's code comes from version 2's folder and both versions name the same database, then runs one tested operation with no model call and a temporary log folder. Result: rank, Ivy League, total enrollment, top 3: Columbia 35,173; Harvard 30,259; Penn 29,109 (0.1 to 0.6 s). |
| 1. No database copy | No `.sqlite`, `.db`, `.duckdb` or `.parquet` file in version 3 except five 2 to 9 KB sample files inside the altair and pyarrow packages. Folder size 380 MB, of which 21 KB is outside `.venv`. |
| 2. Git | Repository initialised on `main`; `.gitignore` excludes `.venv`, data files (`*.db`, `*.sqlite`, `*.duckdb`, `*.parquet`, `*.xlsx`, `*.csv` outside `docs\` and `tests\`, …), logs, `.env` and key and credentials files. `user.email` is the owner's GitHub no-reply address for this repository. Remote: `github.com/yul13011/ipeds-research-companion-v3` (created by the owner). Commits `e8f6634` (setup) and `0e34fec` (step 3) pushed after a clean history check. |
| 3. Documents | `docs\V3_PROPOSAL.md` moved here (identical to version 2's copy, including its uncommitted edits; one header line now says the Dec 6 backup is in version 2's `docs/archive`). Version 2's `docs\V3_PROPOSAL.md` is a one-line pointer under the same name. `CLAUDE.md` written: the working rules, version 1's parts, the shared-logs rule, the eight design principles and the glossary. |
| 4. Indexes | `IPEDS Project\README.md` (the folders and their status) and version 2's `docs\README.md` (current plans, reports by stage, evaluation, archive). |
| 5. Security check | Section 3 below. |

Also: `V3_PROPOSAL_NEW.md` (an outdated duplicate, never tracked) deleted from version 2's `docs` to the Recycle Bin.

## 2. Files left uncommitted

| Repository | File | Why |
| --- | --- | --- |
| Version 1, top of `IPEDS Project\` (`gradrate-explorer`) | `README.md` (shows as modified: the repository tracked an earlier README) | Owner: leave uncommitted in version 1 |
| Version 2 | `docs/V3_PROPOSAL.md` (the pointer, modified) | Owner: goes in with version 2's next maintenance push |
| Version 2 | `docs/README.md` (new) | Same |
| Version 3 | `docs/reports/STAGE_0.md` (this report) | Not yet approved for commit |

Version 2's working copy also has two untracked files that were there before stage 0: `docs/V2_IMPROVEMENT_PLAN.md`
and `docs/archive/V3_PROPOSAL_2026-12-06_backup.md`. Version 1's top-level working copy has its own earlier
uncommitted changes (the move of the Graduation Rate Explorer's files into `Gradrates\`, and an edited `.gitignore`).

## 3. Security check (report only; nothing changed)

Every commit on every branch, local and remote-tracking, was searched for key or credentials file names (service
account, credentials, secret, `.env`, `.pem`, `.key`, `.p12`, `.pfx`, key `.json` files, the two key files' names)
and for key contents (`"private_key"`, `BEGIN PRIVATE KEY`, `"type": "service_account"`, `sk-ant-api`).

| Repository | Commits searched | Key files | Key contents | GitHub visibility |
| --- | --- | --- | --- | --- |
| Version 1, top of `IPEDS Project\` (`gradrate-explorer`) | 11 local, plus the 4 remote-only commits on `main` checked through GitHub's API | None ever | None: only the placeholder `sk-ant-...` in README and app text | **Public** |
| Version 1, `agent-redesign` (`IPEDS-research_companion`) | 81 | None ever | None: commit `d18d37d` has a placeholder (`-----BEGIN PRIVATE KEY-----\n...`) in setup instructions | **Public** |
| Version 2 (`ipeds-research-companion-v2`) | 78 | None ever | None | **Public** |
| Version 3 (`ipeds-research-companion-v3`) | 2 | None ever | None | **Public** |

- **`Service Account Key\` was never committed** to version 1's top-level repository and so was never pushed. It holds
  two key files (`grad-rate-150-feedback-….json`, `ipeds-research-companion-….json`); their contents were not read.
- **It is kept out of git only by the uncommitted `.gitignore`.** The `Service Account Key/` rule is in the working
  copy of version 1's top-level `.gitignore`, not in its committed version. If those working changes were ever discarded,
  the folder would show as new files, and `git add -A` there would commit both keys to a public repository.
- **All four repositories are public** (GitHub's API, 2026-12-08: `"private": false`, `"visibility": "public"` for each),
  although version 2 and version 3 were understood to be private.
- **22 of version 2's 78 commits (Nov 15 to 22) carry the owner's personal email address** as author; with version 2
  public, that address is visible on GitHub. The other 56 use the no-reply address. Version 3's commits use only the
  no-reply address.

## 4. Version 2's logging, and the stage 2 test

What was checked (version 2's `path/log.py` and every caller in `path\`, `page\`, `tools\`):

- Version 2's question-path functions never make their own log; the caller passes one in (version 2's `Log`).
- `Log()` with **no folder** is the only form that writes to version 2's `logs\`, and the only form that writes to
  version 2's Google Sheet, which it does only when `IPEDS_V2_QUESTIONS_SHEET` and `IPEDS_V2_GSHEETS_CREDENTIALS` are
  both set. Neither is set on the owner's PC (process or user environment). `Log(<folder>)` writes only to that folder.
- Version 2's page code (`page\ui.py`, `page\components.py`) makes `Log()` with no folder. Version 3 never uses it.
- The database is always opened read-only (`mode=ro`).
- Version 2's `logs\` was last written on 2026-12-06, before stage 0: the link check wrote nothing there.

**Proposed for stage 2 (not built):** a test in version 3's test suite that fails if any version 3 code makes
version 2's `Log` without a folder, or imports version 2's `page` package. It would run version 3's tools with the two
sheet variables set to dummy values and assert that no sheet call is attempted and nothing is written to version 2's
`logs\`.

## 5. Open questions for the owner

1. **Visibility.** All four repositories are public. Should version 2 and version 3 (and version 1's two) be made
   private? Only the owner can change this, on GitHub (Settings → General → Danger Zone → Change visibility). Note
   that Render deploys from version 2's repository: if it is made private, Render needs access to it, which it may
   already have through the owner's connected GitHub account.
2. **Version 1's `.gitignore`.** Commit the `Service Account Key/` rule in version 1's top-level repository so it
   cannot be lost? (A change to version 1: needs the owner's approval.)
3. **Commit this report** to version 3?

Next stage: stage 1, the worked example (one view on real data, for the owner to understand before anything is built).

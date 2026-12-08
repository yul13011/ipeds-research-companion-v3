# Owner decisions, version 3

One dated line per decision, with its reason. Newest at the bottom. Version 3's own decisions only; version 2's stay in
version 2's `dictionary/DECISIONS.md`. The design decisions behind version 3 are in `docs/V3_PROPOSAL.md`, section 12.

## 2026-12-07: stage 0 (setup)

- **Version 2's code is linked, not installed as a package.** A one-line file, `.venv\Lib\site-packages\ipeds_v2.pth`,
  holds the relative path `..\..\..\..\ipeds-research-companion-v2`, so version 2's modules (`config`, `path`, `page`,
  `tools`, `build`) import from version 2's own folder. No packaging file was added to version 2. Reason: version 2
  stays untouched while it is in maintenance mode, and Render builds from version 2's repository. Not chosen:
  `pip install -e`, which needs a `pyproject.toml` in version 2. Checked by `scripts/check_v2_link.py`.
- **Version 2's packages in version 3's `.venv`.** Installed from version 2's `requirements.txt`, at the same pinned
  versions. Reason: version 2's code needs them; one set of versions for both. Anything else is installed only with
  the owner's approval.
- **Version 3's settings file is `settings.py`, not `config.py`.** Reason: version 2's `config.py` is importable here,
  and version 2's code runs `import config`; a version 3 file with the same name would be loaded in its place.
- **One database, in version 2.** `settings.V2_DB` points to `..\ipeds-research-companion-v2\data\ipeds_v2.sqlite`
  (the same `IPEDS_LOCAL_DB` environment variable as version 2), read in place, never copied. Reason: one source of
  truth (V3_PROPOSAL.md, sections 4.1 and 8.3).
- **`V3_PROPOSAL_NEW.md` deleted from version 2's `docs`.** An outdated duplicate, never tracked in git. Sent to the
  Recycle Bin. Only `V3_PROPOSAL.md` moves to version 3.

## 2026-12-08: stage 0, steps 2 and 3

- **Settings by relative path.** `settings.py` finds version 2 and its database relative to this folder
  (`..\ipeds-research-companion-v2\data\ipeds_v2.sqlite`), overridable by `IPEDS_V2_ROOT` and `IPEDS_LOCAL_DB`; no
  machine-specific path in the file. Reason: owner decision; the repository works wherever the folders sit side by side.
- **Repository.** `github.com/yul13011/ipeds-research-companion-v3`, private, created by the owner; commits use the
  owner's GitHub no-reply address. `.xlsx` files stay excluded by `.gitignore`. Version 2's history is left as it is.
- **The proposal moved.** `docs/V3_PROPOSAL.md` now lives here; version 2's `docs/V3_PROPOSAL.md` is a one-line pointer
  under the same name, so version 2's documents that cite it still lead to it. `V2_IMPROVEMENT_PLAN.md` and the
  archive (including the 2026-12-06 backup) stay in version 2.
- **What version 1 is.** The repository at the top of `IPEDS Project\` (`gradrate-explorer`), `..\agent-redesign`,
  `..\Gradrates`, `..\outputs`, and version 1's Google Sheet. None of them is modified without the owner's approval.
- **No writes to shared logs.** Version 2's Google Sheet (tabs "questions" and "feedback") and version 2's `logs\` are
  version 2's live record; version 3, its tests and its prototype runs never write to them. Version 3 always gives
  version 2's `Log` an explicit folder (which also turns the sheet off) and never uses version 2's page code. Reason:
  owner decision; keeps version 2's record clean.
- **Version 2's changed `docs/V3_PROPOSAL.md` (the pointer) stays uncommitted in version 2** until version 2's next
  maintenance push.

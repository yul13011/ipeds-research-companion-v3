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

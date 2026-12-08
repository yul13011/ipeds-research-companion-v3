"""Where things are for version 3 (named settings.py, not config.py, because version 2's config.py is importable here). Every path version 3 uses is set here and nowhere else."""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent

# Paths are relative to this folder: no machine-specific path is written here. Each can be overridden by the
# environment variable named beside it.
# Version 2's folder, next to this one. Its code is found through .venv\Lib\site-packages\ipeds_v2.pth (DECISIONS.md).
V2_ROOT = Path(os.environ.get("IPEDS_V2_ROOT", ROOT.parent / "ipeds-research-companion-v2"))

# The one database (raw store, catalog, dictionary tables) lives in version 2 and is read in place.
# Version 3 never copies it and never writes to it (V3_PROPOSAL.md, sections 4.1 and 8.3).
# Default: ..\ipeds-research-companion-v2\data\ipeds_v2.sqlite. Override: IPEDS_LOCAL_DB, the same environment
# variable as version 2's config.py, so both versions always agree on the file.
V2_DB = Path(os.environ.get("IPEDS_LOCAL_DB", V2_ROOT / "data" / "ipeds_v2.sqlite"))

# Version 2's dictionary folder: the core of the concept map. Read, not copied.
V2_DICTIONARY = V2_ROOT / "dictionary"

# Version 3's own local logs. Untracked.
LOG_DIR = Path(os.environ.get("IPEDS_V3_LOG_DIR", ROOT / "logs"))

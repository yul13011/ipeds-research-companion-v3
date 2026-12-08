"""Stage 0 check: version 2's code imports from its own folder, and one of its tested operations runs
on version 2's database. No model call (the written summary is turned off), nothing written outside a
temporary folder.  Run:  .venv\\Scripts\\python.exe scripts\\check_v2_link.py
"""
import os
import sys
import tempfile
from pathlib import Path

os.environ["IPEDS_SUMMARY"] = "0"                       # no model call: the summary step is skipped
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import settings                                        # version 3's settings
import config                                          # version 2's settings, found through the .pth file
from path import answer, request as rq                 # version 2's question path
from path.log import Log

v2 = settings.V2_ROOT.resolve()
assert Path(config.__file__).resolve().parent == v2, f"config.py came from {config.__file__}, not {v2}"
assert config.LOCAL_DB.resolve() == settings.V2_DB.resolve(), (config.LOCAL_DB, settings.V2_DB)
assert settings.V2_DB.exists(), settings.V2_DB
print("version 2's code from:", v2)
print("database:", settings.V2_DB, f"({settings.V2_DB.stat().st_size / 1e9:.2f} GB)")

# One tested operation: rank the Ivy League by total enrollment (the measure and request shape of version 2's tests).
request = rq.empty("rank")
request.update(measures=[dict(id="DRVEF.ENRTOT", row=[])], groups=["Ivy League"], sort=dict(order="highest", limit=3))
with tempfile.TemporaryDirectory() as d:
    page = answer.run_direct(request, {}, Log(d), settings.V2_DB.as_posix(), "the three largest Ivies")
print("operation: rank, Ivy League, total enrollment, top 3 ->", page["kind"], f"in {page['seconds']} s")
print(page["table"]["columns"])
for row in page["table"]["rows"]:
    print(row)

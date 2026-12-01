"""Render the finished layout of blake3_top to a PNG image.

Usage (inside the LibreLane nix-shell, from ~/blake3):
    python3 asic/render_layout.py                  # latest run -> asic/layout.png
    python3 asic/render_layout.py RUN_DIR out.png  # a specific run / output file

Uses KLayout (part of the LibreLane environment; elsewhere `pip install klayout`).
Colors come from the sky130 KLayout layer properties when they can be found,
otherwise KLayout's defaults are used.
"""

import glob
import os
import sys
from pathlib import Path

import klayout.db as db
import klayout.lay as lay

HERE = Path(__file__).resolve().parent

run = Path(sys.argv[1]) if len(sys.argv) > 1 else sorted((HERE / "runs").glob("RUN_*"))[-1]
out = Path(sys.argv[2]) if len(sys.argv) > 2 else HERE / "layout.png"

gds_files = sorted(run.glob("final/gds/*.gds"))
if not gds_files:
    sys.exit(f"No GDS found in {run}/final/gds: the run may not have finished.")
gds = gds_files[0]

view = lay.LayoutView()
view.load_layout(str(gds), True)

# sky130 colors: search the PDK installed by LibreLane (ciel) or $PDK_ROOT
patterns = [
    os.path.expanduser("~/.ciel/ciel/sky130/versions/*/sky130A/libs.tech/klayout/tech/sky130A.lyp"),
    os.path.join(os.environ.get("PDK_ROOT", "/nonexistent"), "sky130A/libs.tech/klayout/tech/sky130A.lyp"),
]
lyp = next((f for p in patterns for f in sorted(glob.glob(p))), None)
if lyp:
    view.load_layer_props(lyp)

view.max_hier()          # show every level of the hierarchy (cells, not just boxes)
view.zoom_fit()
view.set_config("background-color", "#ffffff")
view.set_config("grid-visible", "false")
view.save_image(str(out), 2400, 2400)

print(f"Rendered {gds.name} from {run.name} -> {out}" + ("" if lyp else " (default colors: sky130 .lyp not found)"))

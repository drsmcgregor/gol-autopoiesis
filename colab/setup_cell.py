#@title Setup { display-mode: "form" }
# Paste as the first cell of a notebook. Needs a Colab secret named GH_TOKEN
# (fine-grained token, read-only "Contents" access to this repo only).
import os, subprocess, sys
from google.colab import userdata

UPDATE = False  #@param {type:"boolean"}
# UPDATE ticked: fetch latest changes from GitHub and reload them
REPO = "drsmcgregor/gol-autopoiesis"
DIR = "/content/gol-autopoiesis"

if os.path.isdir(DIR):
    if UPDATE:
        subprocess.run(["git", "-C", DIR, "pull", "-q", "--ff-only"], check=True)
else:
    url = f"https://x-access-token:{userdata.get('GH_TOKEN')}@github.com/{REPO}.git"
    subprocess.run(["git", "clone", "-q", url, DIR], check=True)
if DIR not in sys.path:
    sys.path.insert(0, DIR)

for name in [m for m in sys.modules if m == "gol_autopoiesis" or m.startswith("gol_autopoiesis.")]:
    del sys.modules[name]  # drop any already-imported copy so changes take effect

import gol_autopoiesis as ga
from gol_autopoiesis import gol, draw
print("gol_autopoiesis at", subprocess.run(["git", "-C", DIR, "log", "-1", "--format=%h %ad", "--date=short"],
                                          capture_output=True, text=True).stdout.strip())

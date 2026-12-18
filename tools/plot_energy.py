"""Plot per-second energy of every analysed song into one PNG (for picking sections)."""
import glob
import json
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

files = sorted(glob.glob(sys.argv[1] + "/*.beats.json"))
fig, axes = plt.subplots(len(files), 1, figsize=(18, 2.6 * len(files)))
for ax, f in zip(axes, files):
    d = json.load(open(f))
    e = d["energy_per_sec"]
    ax.plot(range(len(e)), e, color="darkorange")
    ax.set_title(f"{d['file']}  {d['tempo_bpm']} BPM", fontsize=11)
    ax.set_xticks(range(0, len(e) + 1, 10))
    ax.grid(alpha=0.3)
plt.tight_layout()
plt.savefig(sys.argv[2], dpi=55)

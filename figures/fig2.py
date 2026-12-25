"""NullDDI step 20 v1.0: manuscript figures (PNAS sizes: 1 column 8.7 cm, 2 columns 17.8 cm). Numbers are read
from the run reports v7, v9, v12a_v2, v13, v15, v16, v17 (typed here once, each with its source)."""
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
INK, INK2, GREY, LGREY, ACC, GRID = "#0b0b0b", "#52514e", "#9a9893", "#d9d7d2", "#2a78d6", "#e8e6e1"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 7, "axes.edgecolor": GREY, "axes.labelcolor": INK2,
                     "xtick.color": INK2, "ytick.color": INK2, "axes.spines.top": False, "axes.spines.right": False})
CM = 1 / 2.54
def save(fig, name):
    for ext in ("pdf", "png"):
        fig.savefig(f"{name}.{ext}", dpi=600 if ext == "png" else None, bbox_inches="tight")
# ---------- Fig 2: directionality in four series (v7, v9, PK-DDI DB excludes the self-pair)
rows = [("NullDDI, FDA labels\n(final reference, 955 pairs)", 14.2, 79.6, 6.2),
        ("FDA labels, rules only\n(1,160 pairs)", 12.5, 63.3, 24.2),
        ("EMA product information,\nrules only (329 pairs)", 17.9, 61.4, 20.7),
        ("PK-DDI DB, manual curation\n(Jang 2022; 2,289 pairs)", 23.4, 76.6, 0.0)]
fig, ax = plt.subplots(figsize=(11.4 * CM, 5.6 * CM))
for i, (lab, both, one, und) in enumerate(rows[::-1]):
    y = i
    ax.barh(y, both, color=GREY, height=0.62, edgecolor="white", lw=1.5)
    ax.barh(y, one, left=both, color=ACC, height=0.62, edgecolor="white", lw=1.5)
    ax.barh(y, und, left=both + one, color=LGREY, height=0.62, edgecolor="white", lw=1.5)
    ax.text(both / 2, y, f"{both:.0f}%", ha="center", va="center", color="white", fontsize=6.5)
    ax.text(both + one / 2, y, f"{one:.0f}%", ha="center", va="center", color="white", fontsize=7, fontweight="bold")
ax.set_yticks(range(4)); ax.set_yticklabels([r[0] for r in rows[::-1]], fontsize=6.5)
ax.set_xlim(0, 100); ax.set_xlabel("Share of documented non-interacting pairs (%)")
ax.xaxis.grid(True, color=GRID, lw=0.6); ax.set_axisbelow(True)
ax.set_title("Most documented non-interactions cover one direction only", loc="left", fontsize=8, color=INK, pad=14)
for x, t, c in ((5, "both directions", GREY), (40, "one direction only", ACC), (90, "direction unresolved", INK2)):
    ax.text(x, 3.52, t, color=c, fontsize=6.3, ha="center", va="bottom", fontweight="bold" if c == ACC else None)
save(fig, "Fig2_directionality"); plt.close(fig)

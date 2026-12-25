"""NullDDI Fig. 4. Panels C and D use the ordered step 23 refits."""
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

# ---------- Fig 4
fig, axs = plt.subplots(1, 4, figsize=(17.8 * CM, 7.3 * CM), gridspec_kw={"width_ratios": [1.05, 0.85, 1.1, 0.85], "wspace": 1.0})
# A: LLM warnings N1 vs N2 (stable answers)
llm = [("Sonnet 5.5", 6.6, 1.1), ("Haiku 5.5", 10.6, 1.8), ("GPT-6.2 Sol", 5.1, 1.1), ("Gemini 4 Carbon", 5.5, 1.9)]
ax = axs[0]
for i, (m, n1, n2) in enumerate(llm[::-1]):
    ax.plot([n2, n1], [i, i], color=LGREY, lw=2, zorder=1)
    ax.scatter([n2], [i], color=GREY, s=22, zorder=2); ax.scatter([n1], [i], color=ACC, s=22, zorder=3)
ax.set_yticks(range(4)); ax.set_yticklabels([m for m, *_ in llm[::-1]], fontsize=6.3)
ax.set_xlim(0, 12); ax.set_ylim(-0.6, 3.9); ax.set_xlabel("Warned on a documented\nnon-interaction (%)")
ax.text(6.6, 3.35, "one direction", color=ACC, fontsize=5.8, ha="center"); ax.text(1.1, 3.35, "both", color=INK2, fontsize=5.8, ha="center")
ax.set_title("A  Language models", loc="left", fontsize=7, color=INK)
ax.xaxis.grid(True, color=GRID, lw=0.6); ax.set_axisbelow(True)
# B: restricted statements: Sonnet 5.5 three answers (step 19) vs gpt-oss-120b four answers (step 28), stable answers
ax = axs[1]
cats = ["none", "sentence", "record"]; xs = range(3)
son = [77.3, 97.3, 97.3]; oss_u = [68.0, 40.7, 1.3]; oss_c = [0.0, 32.7, 93.3]
ax.plot(xs, son, color=GREY, marker="o", ms=4, lw=1.2, label="Sonnet 5.5, 3 answers:\n\"no interaction\"")
ax.plot(xs, oss_u, color=ACC, marker="o", ms=4, lw=1.2, ls=(0, (2, 1.5)), mfc="white", label="gpt-oss, 4 answers:\n\"no interaction\"")
ax.plot(xs, oss_c, color=ACC, marker="o", ms=4, lw=1.4, label="gpt-oss, 4 answers: \"only\nunder stated conditions\"")
ax.set_xticks(list(xs)); ax.set_xticklabels(cats, fontsize=5.4, rotation=30); ax.set_ylim(0, 102)
ax.set_ylabel("Share of 150 restricted\nstatements (%)")
ax.legend(loc="upper center", bbox_to_anchor=(0.45, -0.30), fontsize=4.8, frameon=False, handlelength=2.2, labelspacing=0.5)
ax.set_xlim(-0.3, 2.3); ax.yaxis.grid(True, color=GRID, lw=0.6); ax.set_axisbelow(True)
ax.set_xlabel("Evidence given"); ax.set_title("B  Restricted statements", loc="left", fontsize=7, color=INK)

# C: predictors with PK positives (step 23, predictors_pk.json)
ax = axs[2]
pred = [('Logistic\nregression', 1.257861635220126, 6.686868686868687, 10.151515151515152), ('Gradient\nboosting', 0.5660377358490566, 4.171717171717171, 6.313131313131313), ('DeepDDI-style\nMLP', 5.9748427672955975, 22.11111111111111, 27.27272727272727)]
for i, (m, r, dm, d) in enumerate(pred[::-1]):
    ax.plot([r, d], [i, i], color=LGREY, lw=2, zorder=1)
    ax.scatter([r], [i], color=GREY, s=22, zorder=2)
    ax.scatter([dm], [i], facecolor="white", edgecolor=GREY, linewidth=1.1, s=22, zorder=3)
    ax.scatter([d], [i], color=ACC, s=22, zorder=4)
ax.set_yticks(range(3)); ax.set_yticklabels([m for m, *_ in pred[::-1]], fontsize=6.0)
ax.set_xlim(0, 32); ax.set_ylim(-0.6, 3.15); ax.set_xlabel("Called interaction at\n90% sensitivity (%)")
from matplotlib.lines import Line2D
H = [Line2D([], [], marker="o", ls="", color=GREY, ms=4, label="random pairs"),
     Line2D([], [], marker="o", ls="", mfc="white", mec=GREY, mew=1.1, ms=4, label="same drugs, random"),
     Line2D([], [], marker="o", ls="", color=ACC, ms=4, label="documented negatives")]
ax.legend(handles=H, loc="upper center", bbox_to_anchor=(0.5, 1.02), fontsize=5.0, frameon=False, handletextpad=0.2, borderaxespad=0.2, labelspacing=0.25)
ax.set_title("C  Prediction models", loc="left", fontsize=7, color=INK)
ax.xaxis.grid(True, color=GRID, lw=0.6); ax.set_axisbelow(True)
# D: remedy, relative change in calls on unseen documented pairs (gradient boosting)
ax = axs[3]
splits = ["pair", "drug-\ndisjoint", "strict"]
pkc = [-21.599999999999998, 17.170256164662877, 73.6312509343835]
sic = [-28.740581270182997, -14.176955087965837, -0.5372365727615458]
import numpy as np
x = np.arange(3)
ax.bar(x - 0.19, pkc, width=0.36, color=ACC, label="PK")
ax.bar(x + 0.19, sic, width=0.36, color=GREY, label="broad")
ax.axhline(0, color=INK2, lw=0.6)
ax.set_xticks(x); ax.set_xticklabels(splits, fontsize=5.4)
ax.set_ylabel("Change in calls on unseen\ndocumented pairs (%)"); ax.set_ylim(-40, 100)
ax.legend(fontsize=5.0, frameon=False, loc="upper left", handlelength=0.8, title="positives", title_fontsize=5.0)
ax.set_title("D  Documented negatives\n     in training", loc="left", fontsize=7, color=INK)
ax.yaxis.grid(True, color=GRID, lw=0.6); ax.set_axisbelow(True)
save(fig, "Fig4_models"); plt.close(fig)
print("ok")

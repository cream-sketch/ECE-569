"""Draw the report's exact injection schematic and representation diagram."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, FancyBboxPatch

out = Path(__file__).resolve().parents[1] / "figures"
out.mkdir(exist_ok=True)
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9,
                     "pdf.fonttype": 42, "ps.fonttype": 42})
fig, ax = plt.subplots(figsize=(7.1, 3.25))
ax.set_xlim(0, 7.1)
ax.set_ylim(0, 4.0)
ax.axis("off")
blue, orange, ink = "#1D5B8F", "#D7782A", "#263542"
ax.text(0.02, 3.82, "(a) Injection with one raw resource", weight="bold", color=ink)
ydata, yres, xcx = 3.26, 2.58, 2.08
ax.text(.17, ydata, r"Data $|\psi\rangle$", va="center")
ax.text(.17, yres, r"Resource $|T\rangle$", va="center")
ax.plot([1.45, 6.02], [ydata, ydata], color=ink, lw=1.05)
ax.plot([1.45, 3.08], [yres, yres], color=ink, lw=1.05)
ax.plot([xcx, xcx], [yres, ydata], color=ink, lw=1.05)
ax.add_patch(Circle((xcx, ydata), .045, color=ink))
ax.add_patch(Circle((xcx, yres), .11, facecolor="white", edgecolor=ink, lw=1.05))
ax.plot([xcx-.11, xcx+.11], [yres, yres], color=ink, lw=1.05)
ax.plot([xcx, xcx], [yres-.11, yres+.11], color=ink, lw=1.05)
ax.add_patch(Rectangle((3.08, yres-.20), .56, .4, facecolor="#EDF3F8", edgecolor=blue))
ax.text(3.36, yres, r"$M_Z$", ha="center", va="center", color=blue)
ax.add_patch(Rectangle((4.64, ydata-.22), .56, .44, facecolor="#FDF0E4", edgecolor=orange, zorder=3))
ax.text(4.92, ydata, r"$S^m$", ha="center", va="center", color=ink, zorder=4)
for dy in [-.025, .025]:
    ax.plot([3.64, 4.92+dy, 4.92+dy], [yres+dy, yres+dy, ydata-.22], color=ink, lw=.8)
ax.text(4.08, yres-.23, r"$m\in\{0,1\}$", ha="center", fontsize=8)
ax.text(6.1, ydata, r"$T|\psi\rangle$", va="center", fontsize=10)
ax.text(5.53, yres-.04, "up to global phase", va="center", fontsize=8, color="#53606A")
ax.plot([.02, 7.05], [2.08, 2.08], color="#D5DDE3", lw=.8)
ax.text(.02, 1.84, "(b) Exact ideal transformation of the factory", weight="bold", color=ink)

items = [(.04, "Original", "Encode / 15 T / decode", "15 working wires"),
         (2.63, "Full Pauli form", "15 Pauli rotations", "15 working wires"),
         (5.20, "Compressed", "15 Pauli rotations", "5 working wires")]
for i, (x, title, line1, line2) in enumerate(items):
    color = orange if i == 2 else blue
    ax.add_patch(FancyBboxPatch((x,.40), 1.83, 1.03,
        boxstyle="round,pad=0.025,rounding_size=0.05",
        facecolor="#FDF4EC" if i == 2 else "#F0F5F9", edgecolor=color, lw=.9))
    ax.text(x+.915, 1.19, title, ha="center", weight="bold", color=color, fontsize=8.8)
    ax.text(x+.915, .89, line1, ha="center", fontsize=8.2)
    ax.text(x+.915, .62, line2, ha="center", fontsize=8.3)
for x1, x2, label in [(1.94, 2.55, "Clifford\nconjugation"),
                       (4.52, 5.12, "Fixed-zero\nrestriction")]:
    ax.annotate("", xy=(x2,.87), xytext=(x1,.87),
                arrowprops={"arrowstyle":"->", "color":ink, "lw":1.1})
    ax.text((x1+x2)/2, 1.08, label, ha="center", va="bottom", fontsize=7.6, linespacing=1.2)
ax.text(3.55,.08,"15 raw magic states per attempt in every representation",
        ha="center", fontsize=8.5, color=ink)
fig.subplots_adjust(left=0,right=1,top=1,bottom=0)
fig.savefig(out / "fig_method.pdf", bbox_inches="tight", pad_inches=.02)

import json
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

PHOTON_PHASE = "#2a78d6"
WHOLE_RUN = "#eb6834"
CYCLES = "#1baf7a"
IDEAL = "#8a8985"
TEXT = "#52514e"
GRID = "#e4e3df"
PHASE_COLORS = {"setup": "#b9b8b3", "zeroing": "#d9d8d4", "photons": "#2a78d6", "copy back": "#f4a582",
                "save": "#eb6834", "other": "#e4e3df"}
COLORS = {64: PHOTON_PHASE, 32: WHOLE_RUN}
MACHINE_COLORS = [PHOTON_PHASE, WHOLE_RUN, CYCLES, "#8b5cf6"]


def styled_axes(ax, title, xlabel, ylabel):
    ax.set_title(title, color=TEXT, fontsize=11, loc="left")
    ax.set_xlabel(xlabel, color=TEXT)
    ax.set_ylabel(ylabel, color=TEXT)
    ax.grid(color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(colors=TEXT)
    for spine in ax.spines.values():
        spine.set_color(GRID)


def save_figure(fig, folder, name, data):
    fig.tight_layout()
    fig.savefig(os.path.join(folder, name + ".png"), dpi=150)
    plt.close(fig)
    with open(os.path.join(folder, name + ".json"), "w") as file:
        json.dump(data, file, indent=2)

"""Draws figures/intro/trend.png from Karl Rupp's microprocessor trend data (CC BY 4.0, figures/intro/trend/*.dat,
https://github.com/karlrupp/microprocessor-trend-data). Run: python3 make_trend_chart.py"""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

DECK = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(DECK, "figures", "intro", "trend")
SERIES = [
    ("transistors", "transistores [× 10³]", "#1f4e8c", 4e7),
    ("specint", "desempenho de um núcleo\n[SPECint × 10³]", "#1baf7a", 1e5),
    ("frequency", "clock [MHz]: ~4 GHz", "#1b1b1b", 3e3),
    ("watts", "potência [W]", "#c25e00", 400),
    ("cores", "núcleos [número]", "#2a78d6", 40),
]
LABEL_YEAR = 2023.5
DENNARD_END = 2005


def points(name):
    with open(os.path.join(DATA, name + ".dat")) as file:
        rows = [line.split() for line in file if line.strip() and not line.startswith("#")]
    return [float(row[0]) for row in rows], [float(row[1]) for row in rows]


def draw():
    figure, axis = plt.subplots(figsize=(11.6, 6.2))
    axis.axvspan(DENNARD_END, 2022.8, color="#e3eefb", zorder=0)
    axis.axvline(DENNARD_END, color="#2a78d6", linewidth=1.5, linestyle="--", zorder=1)
    axis.text(DENNARD_END - 0.8, 3e7, "~2005: fim da\nescala de Dennard", color="#1f4e8c", fontsize=15,
              fontweight="bold", va="top", ha="right")
    for name, label, color, label_height in SERIES:
        years, values = points(name)
        axis.scatter(years, values, s=26, color=color, alpha=0.85, edgecolors="white", linewidths=0.4, zorder=3)
        axis.text(LABEL_YEAR, label_height, label, color=color, fontsize=14, fontweight="bold", va="center")
    peak_year, peak_mhz = max(zip(*points("frequency")), key=lambda point: point[1] if point[0] < 2006 else 0)
    axis.annotate(f"{peak_mhz / 1000:.1f} GHz em {peak_year:.0f}".replace(".", ","), (peak_year, peak_mhz),
                  xytext=(-150, 60), textcoords="offset points", fontsize=14, fontweight="bold", color="#1b1b1b",
                  arrowprops={"arrowstyle": "->", "color": "#1b1b1b", "linewidth": 1.5})
    axis.axhline(4000, xmin=0.55, xmax=0.77, color="#1b1b1b", linewidth=1, linestyle=":")
    axis.set_yscale("log")
    axis.set_xlim(1970, 2036)
    axis.set_ylim(0.5, 1e8)
    axis.set_yticks([1, 10, 100, 1e3, 1e4, 1e5, 1e6, 1e7, 1e8])
    axis.set_yticklabels(["1", "10", "100", "1 mil", "10 mil", "100 mil", "1 milhão", "10 milhões", "100 milhões"])
    axis.set_ylabel("valor, na unidade de cada série [escala log₁₀]", fontsize=12, color="#5f5f5f")
    axis.set_xlabel("ano de lançamento do processador", fontsize=12, color="#5f5f5f")
    axis.set_xticks(range(1970, 2030, 10))
    axis.tick_params(labelsize=13)
    axis.grid(True, which="major", color="#e4e3df", linewidth=0.8)
    for side in ("top", "right"):
        axis.spines[side].set_visible(False)
    figure.tight_layout()
    figure.savefig(os.path.join(DECK, "figures", "intro", "trend.png"), dpi=150)


if __name__ == "__main__":
    draw()

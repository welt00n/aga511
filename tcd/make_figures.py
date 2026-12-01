"""Draws the figures of the TCD and the talk, in Portuguese, from the measurements' own files: one message per figure,
fonts large enough for a projector. Writes tcd/figures/ and copies each figure into cuda_class/deck/figures/.
Run: python tcd/make_figures.py"""
import json
import math
import os
import shutil

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.ticker import FuncFormatter  # noqa: E402
from PIL import Image  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EP4 = os.path.join(ROOT, "EP4")
MEASURES = {"laptop": "runs/measure/2026-11-22_20-25-24-Welton-all", "A30": "runs/measure/2026-11-23_16-18-11-pituna-all"}
STAR_2048 = "runs/make/2026-11-23_02-19-28-2048-f300-gpu32-snr10"
LADDER = "runs/make/2026-11-23_04-02-09-ladder-1024-f300-gpu32-n1e09-n1e13"
TCD_FIGURES = os.path.join(ROOT, "tcd", "figures")
DECK_FIGURES = os.path.join(ROOT, "cuda_class", "deck", "figures")
BLUE, ORANGE, GREEN, GRAY, INK, MUTED, GRID = "#2a78d6", "#eb6834", "#1baf7a", "#8a8985", "#1b1b1b", "#5f5f5f", "#e4e3df"
LADDER_LABELS = [("10⁹", "0,19", "0,19"), ("10¹⁰", "0,59", "0,59"), ("10¹¹", "1,87", "1,88"), ("10¹²", "5,90", "5,93"),
                 ("10¹³", "18,67", "18,77")]
STAR_VIEWS = [("observer_mu0047_i1.5708_frame_0.png", 1.5708), ("observer_mu0071_i1.0411_frame_0.png", 1.0411),
              ("observer_mu0088_i0.5293_frame_0.png", 0.5293), ("observer_mu0094_i0.1452_frame_0.png", 0.1452)]
PHASES = [("setup", "preparar", GRAY), ("photons", "fótons", BLUE), ("copy back", "copiar", "#f4a582"),
          ("save", "salvar a imagem", ORANGE), ("other", "outro", GRID)]

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 17, "axes.titlesize": 18, "axes.titleweight": "bold",
    "axes.titlelocation": "left", "axes.labelsize": 17, "xtick.labelsize": 15, "ytick.labelsize": 15,
    "legend.fontsize": 15, "legend.frameon": False, "axes.edgecolor": GRAY, "axes.labelcolor": INK,
    "xtick.color": MUTED, "ytick.color": MUTED, "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.9,
    "axes.axisbelow": True, "axes.spines.top": False, "axes.spines.right": False, "lines.linewidth": 3,
    "lines.markersize": 9, "savefig.dpi": 160, "savefig.bbox": "tight", "savefig.pad_inches": 0.15,
})


def comma(value, digits=1):
    return f"{value:.{digits}f}".replace(".", ",")


COMMA_TICKS = FuncFormatter(lambda value, _: f"{value:g}".replace(".", ","))


def load(machine, part):
    with open(os.path.join(EP4, MEASURES[machine], "parts", part + ".json")) as file:
        return json.load(file)


def save(fig, name):
    os.makedirs(TCD_FIGURES, exist_ok=True)
    path = os.path.join(TCD_FIGURES, name + ".png")
    fig.savefig(path)
    plt.close(fig)
    shutil.copy(path, os.path.join(DECK_FIGURES, name + ".png"))
    print(f"tcd/figures/{name}.png (and the deck's)")


def occupancy_panel(ax, machine, title):
    rows = load(machine, "occupancy")["rows"]
    for precision, color in (("fp64", BLUE), ("fp32", ORANGE)):
        x = [row["occupancy"] for row in rows[precision]]
        y = [row["cycles_vs_baseline"] for row in rows[precision]]
        ax.plot(x, y, "o-", color=color,
                label=f"FP{precision[2:]} (sem limite: {rows[precision][0]['registers']} registradores)")
    ax.axhline(1, color=GRAY, linewidth=1.2, linestyle=":")
    ax.set_ylim(0.8, 1.48)
    ax.set_xlim(0.2, 1.05)
    ax.set_title(title)
    ax.set_xlabel("ocupação")
    ax.set_ylabel("ciclos (sem limite = 1)")
    ax.xaxis.set_major_formatter(COMMA_TICKS)
    ax.yaxis.set_major_formatter(COMMA_TICKS)
    ax.legend(loc="upper left", fontsize=14)


def occupancy_figures():
    titles = {"laptop": "Laptop: mais ocupação não acelera", "A30": "A30: em FP64, até 14% menos ciclos"}
    for machine, name in (("laptop", "ocupacao_laptop"), ("A30", "ocupacao_a30")):
        fig, ax = plt.subplots(figsize=(9, 5.4))
        occupancy_panel(ax, machine, titles[machine])
        save(fig, name)
    fig, axes = plt.subplots(1, 2, figsize=(15, 5.6))
    for ax, machine in zip(axes, ("laptop", "A30")):
        occupancy_panel(ax, machine, titles[machine])
    save(fig, "ocupacao")


def clock_panel(ax, machine, title, limits):
    """The SMs' clock during the photon phase, FP64 and FP32: why the photons' speedup in seconds falls below the one in
    cycles. The speedup in seconds is the one in cycles times f(n)/f(1)."""
    scaling = load(machine, "scaling")
    for precision, color, style in (("fp64", BLUE, "o-"), ("fp32", ORANGE, "s--")):
        strong = scaling[f"strong-{precision}"]
        sms = strong["sms"]
        ghz = [strong["sm_clock_during_photons_mhz"][str(n)] / 1000 for n in sms]
        ax.plot(sms, ghz, style, color=color, label=f"FP{precision[2:]}")
        ax.annotate(f"{comma(ghz[-1], 2)} GHz", (sms[-1], ghz[-1]), xytext=(8, -6), textcoords="offset points",
                    fontsize=15, color=color, fontweight="bold")
    ax.set_xlim(0, max(sms) * 1.3)
    ax.set_ylim(*limits)
    ax.set_title(title)
    ax.set_xlabel("SMs")
    ax.set_ylabel("o clock durante os fótons (GHz)")
    ax.yaxis.set_major_formatter(COMMA_TICKS)
    ax.legend(loc="lower left")


def amdahl_figure(machine, name, title, photons_label, clock_title, clock_limits):
    strong = load(machine, "scaling")["strong-fp64"]
    sms = strong["sms"]
    largest = max(sms)
    p = strong["amdahl_whole_run"]["p"]
    fig, (ax, clock_ax) = plt.subplots(1, 2, figsize=(16, 5.8), gridspec_kw={"width_ratios": [1.55, 1]})
    clock_panel(clock_ax, machine, clock_title, clock_limits)
    ax.plot([1, largest], [1, largest], "--", color=GRAY, linewidth=1.8, label="ideal")
    series = [("speedup_cycles", "fótons, em ciclos", GREEN), ("speedup_photon_phase", "fótons, em segundos", BLUE),
              ("speedup_whole_run", "execução inteira", ORANGE)]
    ends = {key: strong[key][str(largest)] for key, _, _ in series}
    for key, label, color in series:
        values = [strong[key][str(n)] for n in sms]
        ax.plot(sms, values, "o-", color=color, label=label)
        # the two photon series end within a few tenths of each other: the higher label goes above, the lower below
        if key == "speedup_whole_run":
            rise = -6
        else:
            other = ends["speedup_photon_phase" if key == "speedup_cycles" else "speedup_cycles"]
            rise = 8 if values[-1] >= other else -22
        ax.annotate(f"{comma(values[-1])}×", (sms[-1], values[-1]), xytext=(10, rise),
                    textcoords="offset points", fontsize=15, color=color, fontweight="bold")
    curve = [n / 4 for n in range(4, 4 * largest + 1)]
    ax.plot(curve, [1 / ((1 - p) + p / n) for n in curve], ":", color=ORANGE, linewidth=1.8,
            label=f"Amdahl, p = {comma(p, 3)}")
    ax.set_xlim(0, largest * 1.16)
    ax.set_ylim(0, largest * 1.12)
    ax.set_title(title)
    ax.set_xlabel(f"SMs ({photons_label}, FP64, 1024², 4 observadores)")
    ax.set_ylabel("aceleração sobre 1 SM")
    ax.legend(loc="upper left")
    fig.subplots_adjust(wspace=0.28)
    save(fig, name)


def phases_figure():
    phases = load("laptop", "scaling")["strong-fp64"]["phases"]
    fig, ax = plt.subplots(figsize=(11, 3.8))
    for row, sms in enumerate(("1", "36")):
        whole = phases[sms]["whole"]
        left = 0
        for key, label, color in PHASES:
            seconds = phases[sms][key] + (phases[sms]["zeroing"] if key == "other" else 0)
            share = seconds / whole
            ax.barh(row, share, left=left, color=color, edgecolor="white", linewidth=2,
                    label=label if row == 0 else None)
            if share > 0.08:
                ax.text(left + share / 2, row, f"{share:.0%}".replace(".", ","), ha="center", va="center",
                        color="white", fontsize=16, fontweight="bold")
            left += share
        ax.text(1.01, row, f"{comma(whole)} s", va="center", fontsize=15, color=INK)
    ax.set_yticks([0, 1], ["1 SM", "36 SMs"])
    ax.set_xlim(0, 1)
    ax.xaxis.set_major_formatter(FuncFormatter(lambda value, _: f"{value:.0%}"))
    ax.invert_yaxis()
    ax.grid(False)
    shares = [phases[sms]["photons"] / phases[sms]["whole"] for sms in ("1", "36")]
    ax.set_title(f"Os fótons: {shares[0]:.0%} do tempo em 1 SM, {shares[1]:.0%} em 36 (FP64, N = 4·10⁹)")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.18), ncol=5, fontsize=14)
    save(fig, "fases")


def problem_size_figure():
    fig, ax = plt.subplots(figsize=(10, 5.6))
    for machine, style, fill in (("laptop", "-", None), ("A30", "--", "white")):
        part = load(machine, "scaling")["problem-size-fp32"]
        sizes = part["sizes"]
        for key, label, color in (("p_photon_phase", "fótons", BLUE), ("p_whole_run", "execução inteira", ORANGE)):
            values = [part[key][str(size)] for size in sizes]
            ax.plot(sizes, values, style, marker="o", color=color, markerfacecolor=fill or color,
                    label=f"{label}, {machine}")
            # the laptop's labels go below their points and the A30's above: the two machines end close together
            ax.annotate(comma(values[-1], 3), (sizes[-1], values[-1]), xytext=(10, 4 if machine == "A30" else -20),
                        textcoords="offset points", fontsize=14, color=color)
    ax.set_xscale("log")
    ax.set_xticks([2e10, 5e10, 1e11], ["2·10¹⁰", "5·10¹⁰", "10¹¹"])
    ax.minorticks_off()
    ax.set_xlim(1.7e10, 1.45e11)
    ax.set_ylim(0.9, 1.004)
    ax.yaxis.set_major_formatter(COMMA_TICKS)
    ax.set_title("A fração paralela da execução inteira cresce com N")
    ax.set_xlabel("fótons, N (FP32; o mesmo N em 1 SM e em todos)")
    ax.set_ylabel("fração paralela, p")
    ax.legend(loc="lower right", ncol=2, fontsize=13)
    save(fig, "p_de_n")


def costs_figure():
    rows = [row for row in load("laptop", "costs")["rows"] if row["frames"] == 300]
    free = {"laptop": load("laptop", "costs")["memory_for_image"] / 1e9, "A30": load("A30", "costs")["memory_for_image"] / 1e9}
    fig, (memory, blur) = plt.subplots(1, 2, figsize=(15, 5.6))
    sizes = sorted({row["size"] for row in rows})
    width = 0.38
    for offset, observers, color in ((-width / 2, 4, BLUE), (width / 2, 7, ORANGE)):
        chosen = [next(row for row in rows if row["size"] == size and row["observers"] == observers) for size in sizes]
        positions = [index + offset for index in range(len(sizes))]
        memory.bar(positions, [row["bytes"] / 1e9 for row in chosen], width * 0.92, color=color,
                   label=f"{observers} observadores")
    for machine, gigabytes, style in (("laptop", free["laptop"], "--"), ("A30", free["A30"], ":")):
        memory.axhline(gigabytes, color=INK, linestyle=style, linewidth=1.6)
        memory.text(-0.45, gigabytes + 1.2, f"livre no {machine}: {comma(gigabytes)} GB", fontsize=13, color=INK)
    memory.set_xticks(range(len(sizes)), [f"{size}²" for size in sizes])
    memory.set_xlabel("tamanho da imagem (300 quadros)")
    memory.set_ylabel("a imagem (GB)")
    memory.set_title("A memória decide os passes")
    memory.legend(loc="upper left")
    memory.yaxis.set_major_formatter(COMMA_TICKS)
    blur_rows = sorted((row for row in load("laptop", "costs")["rows"] if row["size"] == 1024 and row["observers"] == 4),
                       key=lambda row: row["frames"])
    frames = [row["frames"] for row in blur_rows]
    for key, label, color in (("pole_blur_px", "na caixa do polo", ORANGE), ("equator_blur_px", "no equador", BLUE)):
        values = [row[key] for row in blur_rows]
        blur.plot(frames, values, "o-", color=color, label=label)
        for frame, value in zip(frames, values):
            blur.annotate(comma(value), (frame, value), xytext=(6, 6), textcoords="offset points", fontsize=13,
                          color=color)
    blur.set_yscale("log")
    blur.set_yticks([2, 5, 10, 20, 50, 100, 200], ["2", "5", "10", "20", "50", "100", "200"])
    blur.minorticks_off()
    blur.set_xlabel("quadros por rotação")
    blur.set_ylabel("borrão (pixels)")
    blur.set_title("Mais quadros, menos borrão (1024²)")
    blur.legend(loc="upper right")
    fig.subplots_adjust(wspace=0.28)
    save(fig, "custos")


def star_strip_figure():
    fig, axes = plt.subplots(1, 4, figsize=(16, 4.6))
    for ax, (file, inclination) in zip(axes, STAR_VIEWS):
        image = Image.open(os.path.join(EP4, STAR_2048, file)).convert("RGB").resize((700, 700), Image.LANCZOS)
        ax.imshow(image)
        ax.set_title(f"i = {round(math.degrees(inclination))}°", loc="center", fontsize=18)
        ax.axis("off")
    fig.subplots_adjust(left=0.01, right=0.99, bottom=0.01, top=0.8, wspace=0.05)
    fig.suptitle("A estrela em 2048², o quadro 0 visto pelos quatro observadores", fontsize=18, fontweight="bold",
                 x=0.01, ha="left")
    save(fig, "estrela_2048")


def ladder_figure():
    strip = Image.open(os.path.join(EP4, LADDER, "snr_ladder_frame_0.png")).convert("RGB")
    width, height = strip.size
    panel = width // len(LADDER_LABELS)
    fig, axes = plt.subplots(1, len(LADDER_LABELS), figsize=(16, 4.9))
    for index, (ax, (photons, measured, predicted)) in enumerate(zip(axes, LADDER_LABELS)):
        ax.imshow(strip.crop((index * panel, 70, (index + 1) * panel, height)))
        ax.set_title(f"N = {photons}\nSNR {measured}\nprevista {predicted}", loc="center", fontsize=15)
        ax.axis("off")
    fig.subplots_adjust(left=0.01, right=0.99, bottom=0.01, top=0.72, wspace=0.05)
    fig.suptitle("A escada de SNR, a 1024²: dez vezes os fótons, √10 vezes a SNR (medida na borda)", fontsize=18,
                 fontweight="bold", x=0.01, ha="left")
    save(fig, "escada_snr")


if __name__ == "__main__":
    occupancy_figures()
    amdahl_figure("laptop", "amdahl_laptop", "Laptop: os fótons escalam, a execução inteira não", "N = 4·10⁹",
                  "O clock em 36 SMs: o FP32 cai", (2.5, 3.0))
    amdahl_figure("A30", "amdahl_a30", "A30: a execução inteira para no disco", "N = 3·10⁹",
                  "O clock cai com os SMs (FP64: −13%)", (1.2, 1.5))
    phases_figure()
    problem_size_figure()
    costs_figure()
    star_strip_figure()
    ladder_figure()

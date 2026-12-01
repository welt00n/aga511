"""Draws EP3's two charts of the first class (deck_old: ep3_error.png, ep3_amdahl.png) in Portuguese. The analysis is
EP3's own (EP3/buffon.py, on the run's results.csv): only the text it writes on the figures is translated, and the
decimal point becomes a comma. The run's own folder is left untouched. Run in WSL: python3 make_ep3_figures.py"""
import os
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
RUN = HERE.parent / "EP3" / "runs" / "2026-11-08_20-36-22-gpu-fp64"
OUT = HERE / "deck_old" / "figures"
sys.path.insert(0, str(HERE.parent / "EP3"))

import buffon  # noqa: E402
from matplotlib import axes, figure, ticker  # noqa: E402

# the phrases EP3 writes, longest first; the numbers inside them are handled by decimal_commas
PHRASES = [
    ("Real error of each run", "Erro real de cada execução"),
    ("Real error, root mean square over the runs", "Erro real, média quadrática das execuções"),
    ("Experimental error", "Erro experimental"),
    (", estimated from each run alone", ", estimado de cada execução sozinha"),
    ("Weighted fit to the real error", "Ajuste ponderado ao erro real"),
    ("Real and experimental error vs N", "Erro real e erro experimental contra N"),
    ("Needles thrown, N", "Agulhas lançadas, N"),
    ("Error in", "Erro em"),
    ("Run time vs N", "Tempo de execução contra N"),
    ("Whole run (measured)", "Execução inteira (medida)"),
    ("Needle loop (measured)", "Laço das agulhas (medido)"),
    ("Time (s)", "Tempo (s)"),
    ("Model:", "Modelo:"),
    ("Theory:", "Teoria:"),
    ("Amdahl's law for other values of p", "Lei de Amdahl para outros valores de p"),
    ("Speedup vs number of SMs", "Aceleração contra o número de SMs"),
    ("Number of SMs used, n", "Número de SMs usados, n"),
    ("Speedup $S(n)", "Aceleração $S(n)"),
    ("Parallel fraction p vs N", "Fração paralela p contra N"),
    ("Parallel fraction $p$ (Amdahl fit", "Fração paralela $p$ (ajuste de Amdahl"),
    (": Amdahl fit", ": ajuste de Amdahl"),
    ("Whole run", "Execução inteira"),
    ("Needle loop only", "Só o laço das agulhas"),
]
DECIMAL = re.compile(r"(?<=\d)\.(?=\d)")


def decimal_commas(text):
    """3.14 → 3,14 in text; inside $...$, 3{,}14, which mathtext spaces as a decimal comma."""
    pieces = text.split("$")
    return "$".join(DECIMAL.sub("{,}" if index % 2 else ",", piece) for index, piece in enumerate(pieces))


def portuguese(text):
    if not isinstance(text, str):
        return text
    for english, translated in PHRASES:
        text = text.replace(english, translated)
    return decimal_commas(text)


def translating(method, position):
    def wrapper(self, *args, **kwargs):
        args = list(args)
        if position is not None and len(args) > position:
            args[position] = portuguese(args[position])
        if "label" in kwargs:
            kwargs["label"] = portuguese(kwargs["label"])
        return method(self, *args, **kwargs)
    return wrapper


for name, position in (("set_title", 0), ("set_xlabel", 0), ("set_ylabel", 0), ("text", 2), ("annotate", 0),
                       ("plot", None), ("errorbar", None), ("scatter", None), ("axvspan", None), ("axhline", None)):
    setattr(axes.Axes, name, translating(getattr(axes.Axes, name), position))
figure.Figure.suptitle = translating(figure.Figure.suptitle, 0)
buffon.device_scope = lambda config: ("um núcleo de CPU" if buffon.is_cpu(config)
                                      else f"todos os {config['sm_counts'][-1]} SMs")
COMMA_TICKS = ticker.FuncFormatter(lambda value, _: f"{value:g}".replace(".", ","))
WANTED = {"error.png": "ep3_error.png", "amdahl.png": "ep3_amdahl.png"}


def save_figure(fig, path):
    """EP3's save_figure, to deck_old/figures, with decimal commas on the linear axes; prediction.png is not used."""
    name = WANTED.get(Path(path).name)
    if name:
        for ax in fig.axes:
            for axis, scale in ((ax.xaxis, ax.get_xscale()), (ax.yaxis, ax.get_yscale())):
                if scale == "linear":
                    axis.set_major_formatter(COMMA_TICKS)
        fig.tight_layout()
        fig.savefig(OUT / name, dpi=200, bbox_inches="tight")
        print(f"deck_old/figures/{name}")
    buffon.plt.close(fig)


buffon.save_figure = save_figure


def main():
    config, results = buffon.load_run(RUN)
    buffon.analyse_error(results, config, RUN)
    buffon.analyse_amdahl(results, config, RUN)


if __name__ == "__main__":
    main()

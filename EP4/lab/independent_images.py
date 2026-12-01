import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


COMPARED_SIDE = 128


def block_side(size):
    side = max(1, size // COMPARED_SIDE)
    while size % side:
        side -= 1
    return side


def in_blocks(image, side):
    *leading, rows, columns = image.shape
    blocks = image.reshape(*leading, rows // side, side, columns // side, side)
    return blocks.sum(axis=(-3, -1))


def chi2_between_independent_images(a, b, minimum_counts=20):
    a = a.astype(np.float64)
    b = b.astype(np.float64)
    total = a + b
    used = total >= minimum_counts
    if not used.any():
        raise ValueError(f"no pixel has {minimum_counts} photons for the χ² test: use more photons")
    residuals = (a[used] - b[used]) / np.sqrt(total[used])
    chi2 = float(np.sum(residuals ** 2))
    dof = int(used.sum())
    return {"chi2": chi2, "dof": dof, "chi2_per_dof": chi2 / dof,
            "sigma_from_1": (chi2 - dof) / np.sqrt(2 * dof), "residuals": residuals}


def relative_noise_per_lit_pixel(image):
    lit = image[image > 0]
    return float(1 / np.sqrt(lit.mean())) if lit.size else float("nan")


RESIDUAL = r"$(a - b)\,/\sqrt{a + b}$"


def decimal_comma(value, digits):
    return f"{value:.{digits}f}".replace(".", ",")


def plot_independent_comparison(a, b, chi2, labels, title, path):
    # the figure's text is in Portuguese, as the talk and the TCD that show it
    a_observer_0 = a[0].astype(np.float64)
    b_observer_0 = b[0].astype(np.float64)
    total = a_observer_0 + b_observer_0
    residual = np.divide(a_observer_0 - b_observer_0, np.sqrt(total), out=np.zeros_like(total), where=total > 0)
    brightest = np.percentile(np.concatenate([a_observer_0.ravel(), b_observer_0.ravel()]), 99.9)

    fig, axes = plt.subplots(1, 4, figsize=(18, 4.5))
    for ax, picture, label in zip(axes[:2], (a_observer_0, b_observer_0), labels):
        shown = ax.imshow(picture, origin="lower", cmap="hot", vmin=0, vmax=brightest)
        ax.set_title(f"{label}\n(observador 0, todos os quadros somados)")
        fig.colorbar(shown, ax=ax, label="fótons por pixel")
    shown = axes[2].imshow(residual, origin="lower", cmap="RdBu_r", vmin=-4, vmax=4)
    axes[2].set_title(f"o resíduo de cada pixel\n{RESIDUAL}")
    fig.colorbar(shown, ax=axes[2], label=r"$\sigma$")
    x = np.linspace(-5, 5, 400)
    axes[3].hist(chi2["residuals"], bins=100, range=(-5, 5), density=True, alpha=0.7, label="medido")
    axes[3].plot(x, np.exp(-x ** 2 / 2) / np.sqrt(2 * np.pi), "k--", label="normal padrão")
    dof = f"{chi2['dof']:,}".replace(",", " ")
    axes[3].set_title(f"os resíduos: $\\chi^2/\\mathrm{{gl}}$ = {decimal_comma(chi2['chi2_per_dof'], 4)}\n"
                      f"({dof} graus de liberdade)")
    axes[3].set_xlabel(RESIDUAL)
    axes[3].yaxis.set_major_formatter(plt.FuncFormatter(lambda value, _: f"{value:g}".replace(".", ",")))
    axes[3].legend()
    fig.suptitle(title)
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)

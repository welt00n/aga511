import os
import numpy as np
from lab.star import describe_star, phases_table

from lab import check_images, engine, independent_images


def compare_independent(config, processor, precision, folder):
    both = dict(config, photons=2 * config["photons"])
    chunks = engine.describe_engine(both, "cpu", precision)[0]["CHUNKS"]
    cpu_chunks, gpu_chunks = (0, chunks // 2), (chunks // 2, chunks)
    cpu_folder, gpu_folder = os.path.join(folder, "cpu"), os.path.join(folder, "gpu")
    cpu = check_images.run(both, cpu_folder, "cpu", precision, cpu_chunks)
    gpu = check_images.run(both, gpu_folder, "gpu", precision, gpu_chunks)
    gpu_image, cpu_image = check_images.frames_summed(gpu_folder), check_images.frames_summed(cpu_folder)
    check_images.delete(cpu_folder, gpu_folder)
    block = independent_images.block_side(config["size"])
    chi2 = independent_images.chi2_between_independent_images(independent_images.in_blocks(gpu_image, block),
                                                              independent_images.in_blocks(cpu_image, block))
    passed = abs(chi2["sigma_from_1"]) < 3
    span = lambda chunks: "[" + ", ".join(f"{chunk:,}".replace(",", " ") for chunk in chunks) + ")"
    independent_images.plot_independent_comparison(gpu_image, cpu_image, chi2, (f"GPU, pedaços {span(gpu_chunks)}",
                                                                                f"CPU sequencial, pedaços {span(cpu_chunks)}"),
                                                   "A GPU contra a CPU sequencial: fótons independentes da mesma estrela",
                                                   os.path.join(folder, "comparison.png"))
    results = [f"The same star (seed {config['seed']}: the same spots), different chunks: chunks {cpu_chunks} on the "
               f"CPU, {gpu_chunks} on the GPU. Each chunk is its own random stream, so the photons are independent.",
               "", describe_star(config), "",
               *phases_table([(f"GPU, chunks {gpu_chunks}", gpu), (f"CPU (sequential), chunks {cpu_chunks}", cpu)]), "",
               f"- χ²/dof = {chi2['chi2_per_dof']:.4f} over {chi2['dof']} blocks of {block}×{block} pixels "
               f"({chi2['sigma_from_1']:+.2f} σ from 1)",
               "", "| observer | GPU | CPU | difference (σ) |", "|---|---|---|---|"]
    totals = []
    for observer, (a, b) in enumerate(zip(gpu_image.sum(axis=(1, 2)), cpu_image.sum(axis=(1, 2)))):
        sigma = float((int(a) - int(b)) / np.sqrt(a + b))
        results.append(f"| {observer} | {a} | {b} | {sigma:+.2f} |")
        totals.append({"observer": observer, "gpu": int(a), "cpu": int(b), "difference_sigma": sigma})
    headline = (f"χ²/dof = {chi2['chi2_per_dof']:.4f}: "
                + ("the same physics within noise" if passed else "THE IMAGES DIFFER"))
    data = {"photons": config["photons"], "precision": precision, "seed": config["seed"],
            "chunks": {"cpu": list(cpu_chunks), "gpu": list(gpu_chunks)},
            "chi2_per_dof": chi2["chi2_per_dof"], "dof": chi2["dof"], "sigma_from_1": chi2["sigma_from_1"],
            "block_pixels": block, "observer_totals": totals}
    return check_images.outcome(passed, headline, results, ["comparison.png"], [cpu, gpu], data)


def check_split(config, processor, precision, folder):
    full_folder, first_folder, second_folder = (os.path.join(folder, name) for name in ("full", "first", "second"))
    full = check_images.run(config, full_folder, processor, precision)
    chunks = full["CHUNKS"]
    middle = chunks // 2
    first = check_images.run(config, first_folder, processor, precision, (0, middle))
    second = check_images.run(config, second_folder, processor, precision, (middle, chunks))
    identical = check_images.halves_add_up(first_folder, second_folder, full_folder)
    check_images.delete(full_folder, first_folder, second_folder)
    results = [describe_star(config) + f", chunk size {config['chunk_size']}", "",
               *phases_table([(f"[0, {chunks})", full), (f"[0, {middle})", first), (f"[{middle}, {chunks})", second)]),
               "", f"- recorded: {first['RECORDED']} + {second['RECORDED']} = "
               f"{first['RECORDED'] + second['RECORDED']} vs {full['RECORDED']}"]
    headline = ("two halves = the full run, bit for bit" if identical else "the halves DIFFER from the full run")
    data = {"identical": bool(identical), "chunks": chunks,
            "recorded": {"first": first["RECORDED"], "second": second["RECORDED"], "full": full["RECORDED"]}}
    return check_images.outcome(identical, headline, results, summaries=[full], data=data)


def check_passes(config, processor, precision, folder):
    one_folder, many_folder = os.path.join(folder, "one-pass"), os.path.join(folder, "passes")
    one_pass = check_images.run(dict(config, observers_per_pass=None), one_folder, processor, precision)
    passes = check_images.run(dict(config, observers_per_pass=1), many_folder, processor, precision)
    identical = check_images.comparison(one_folder, many_folder)["identical"]
    check_images.delete(one_folder, many_folder)
    same_counts = not check_images.differing_counts(one_pass, passes)
    results = [describe_star(config), "",
               *phases_table([("1 pass", one_pass), (f"{passes['PASSES']} passes of 1 observer", passes)]), "",
               "- counts: " + ("the same" if same_counts else ", ".join(check_images.differing_counts(one_pass,
                                                                                                      passes)))]
    headline = (f"1 pass = {passes['PASSES']} passes, bit for bit" if identical and same_counts
                else "the passes DIFFER from one pass")
    data = {"identical": bool(identical), "same_counts": same_counts, "passes": passes["PASSES"]}
    return check_images.outcome(identical and same_counts, headline, results, summaries=[one_pass], data=data)


def compare_precision(config, processor, precision, folder):
    fp64_folder, fp32_folder = os.path.join(folder, "fp64"), os.path.join(folder, "fp32")
    fp64 = check_images.run(config, fp64_folder, processor, 64)
    fp32 = check_images.run(config, fp32_folder, processor, 32)
    moved = check_images.comparison(fp64_folder, fp32_folder)["moved"]
    noise = independent_images.relative_noise_per_lit_pixel(check_images.frames_summed(fp64_folder))
    check_images.delete(fp64_folder, fp32_folder)
    ratio = fp32["PHOTONS_PER_SECOND"] / fp64["PHOTONS_PER_SECOND"]
    results = ["The same seed: the same random numbers, so the same photons.", "", describe_star(config), "",
               *phases_table([("FP64", fp64), ("FP32", fp32)]), "",
               f"- FP32 / FP64 speed: {ratio:.2f}",
               f"- photons that land in another pixel in FP32: {moved:.2e}",
               f"- Poisson noise per lit pixel (frames summed): {noise:.2e}"]
    headline = f"FP32 moves {moved:.2e} of the photons (noise {noise:.2e}); {ratio:.2f}× the speed of FP64"
    data = {"photons": config["photons"], "processor": processor, "moved": float(moved), "noise": float(noise),
            "speed_ratio": ratio, "fp64_photons_per_second": fp64["PHOTONS_PER_SECOND"],
            "fp32_photons_per_second": fp32["PHOTONS_PER_SECOND"]}
    return check_images.outcome(None, headline, results, summaries=[fp64], data=data)


def compare_gpu(config, processor, precision, folder):
    cpu_folder, gpu_folder = os.path.join(folder, "cpu"), os.path.join(folder, "gpu")
    cpu = check_images.run(config, cpu_folder, "cpu", precision)
    gpu = check_images.run(config, gpu_folder, "gpu", precision)
    compared = check_images.comparison(cpu_folder, gpu_folder)
    check_images.delete(cpu_folder, gpu_folder)
    differences = check_images.differing_counts(cpu, gpu)
    images = ("the images are identical, bit for bit" if compared["identical"] else
              f"{compared['differing_pixels']} pixels differ ({compared['moved']:.2e} of the photons moved)")
    results = ["The same seed: the same random numbers, so the same photons. A check of correctness, not of speed.",
               "", describe_star(config), "", *phases_table([("CPU (sequential)", cpu), ("GPU", gpu)]), "",
               "- counts: " + ("the same" if not differences else ", ".join(differences)),
               f"- images: {images}"]
    headline = f"the GPU vs the sequential CPU: {images}"
    data = {"photons": config["photons"], "precision": precision, "identical": compared["identical"],
            "differing_pixels": compared["differing_pixels"], "moved": compared["moved"],
            "same_counts": not differences}
    return check_images.outcome(compared["identical"] if precision == 64 else None, headline, results, summaries=[cpu,
                                                                                                                  gpu],
                                data=data)


CHECKS = {"independent": compare_independent, "split": check_split, "passes": check_passes,
          "precision": compare_precision, "gpu": compare_gpu}


def run_check(name, config, processor, precision, folder):
    os.makedirs(folder, exist_ok=True)
    result = CHECKS[name](config, processor, precision, folder)
    return dict(result, name=name, processor=processor, precision=precision)

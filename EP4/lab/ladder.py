import math
import os

from lab import (engine, environment, files, frames, launch_lines, make, mp4, observer_files, plan, plan_display,
                 prediction, runs, snr, star, video_around, videos)


LADDER_INCLINATION = 1.0472


def ladder_photons(text):
    if ":" in text:
        low, high = (round(math.log10(float(value))) for value in text.split(":"))
        return [10 ** exponent for exponent in range(low, high + 1)]
    return sorted(int(float(value)) for value in text.split(","))


def ladder_label(photons):
    return f"n{photons:.0e}".replace("+", "")


SUPERSCRIPTS = str.maketrans("0123456789-", "⁰¹²³⁴⁵⁶⁷⁸⁹⁻")


def power_of_ten(value):
    """10⁹ for 1e9, 2,5·10¹⁰ for 2.5e10: how the video's labels write N."""
    exponent = math.floor(math.log10(value))
    mantissa = value / 10 ** exponent
    power = "10" + str(exponent).translate(SUPERSCRIPTS)
    return power if abs(mantissa - 1) < 1e-9 else f"{mantissa:.2g}".replace(".", ",") + "·" + power


def closest_view(views, inclination):
    return min(views, key=lambda view: abs(view["inclination"] - inclination))


def show_ladder(config, processor, precision, rungs, loops):
    total, peak = 0, 0
    print(f"\nThe SNR ladder: {star.describe_star(dict(config, photons=rungs[-1]))}, on {processor}{precision}")
    for photons in rungs:
        _, expected_snr, _ = make.photons_and_snr(dict(config, photons=photons), processor, precision, None)
        star_options = {name: config[name] for name in make.STAR_OPTIONS}
        predicted = prediction.predict(plan.point(processor, precision, photons, config["sms"], **star_options))
        total += predicted["seconds"]
        peak = max(peak, predicted["disk_bytes"])
        print(f"  N = {photons:.0e}: SNR at the limb ≈ {expected_snr:.2f}, {plan_display.duration(predicted['seconds'])}, "
              f"{predicted['passes']} pass(es)")
    views = make.planned_views(config, processor, precision)
    around = video_around.around_layout(views)["size"]
    ladder = videos.ladder_size([dict(views[0], labels=[]) for _ in rungs])
    media = len(rungs) * mp4.media_bytes(*around, config["frames"], loops) + \
        mp4.media_bytes(*ladder, config["frames"], loops)
    print(f"  total: {plan_display.duration(total)} of runs, then the videos; at most "
          f"{(peak + len(rungs) * peak / len(views)) / 1e9:.1f} GB of raw images on disk (deleted after)")
    print(f"  videos: per N the around video ({around[0]}×{around[1]}); the ladder ({ladder[0]}×{ladder[1]}), "
          f"the observer nearest i = {math.degrees(LADDER_INCLINATION):.0f}° at every N; ~{media / 1e6:.0f} MB, "
          f"each repeated {loops}×")


def ladder_rung(config, photons, processor, precision, nmu, run, loops):
    folder = run.path(ladder_label(photons))
    os.makedirs(folder, exist_ok=True)
    rung = dict(config, photons=photons)
    summary = engine.run_engine(rung, os.path.join(folder, "observers"), processor, precision)
    run.add_machine(summary)
    exposure = snr.center_count(photons, config["size"], config["frames"], nmu, config["limb"])
    views = frames.views_of(os.path.join(folder, "observers"),
                            observer_files.observer_records(os.path.join(folder, "observers")), exposure)
    kept = closest_view(views, LADDER_INCLINATION)
    snr_rows = snr.snr_check(os.path.join(folder, "observers"), kept["record"], photons, nmu, config["limb"])
    video_around.around_video(views, folder, loops)
    for view in views:
        if view is not kept:
            os.remove(os.path.join(folder, "observers", view["record"]["IMAGE"]))
    limb = snr_rows[1]
    kept["labels"] = [f"N = {power_of_ten(photons)}",
                      f"SNR na borda {limb['snr_from_count']:.2f} (prevista {limb['snr_predicted']:.2f})".replace(".", ",")]
    print(f"  N = {photons:.0e}: {summary['PHOTONS_TIME']:.3g} s, SNR at the limb {limb['snr_from_count']:.2f}",
          flush=True)
    return {"photons": photons, "folder": os.path.basename(folder), "summary": summary, "snr": snr_rows,
            "observer": kept["record"]["IMAGE"]}, kept


def ladder_lines(config, rungs_done):
    lines = [star.describe_star(config), "", "The same star and seed at every N: each smaller run is exactly the first "
             "chunks of the larger ones, so the rungs are nested like partial sums.", "",
             "| N | photons (s) | SNR limb: from the measured count / predicted | "
             "SNR center: from the measured count / predicted | around video |",
             "|---|---|---|---|---|"]
    for rung in rungs_done:
        center, limb = rung["snr"]
        lines.append(f"| {rung['photons']:.0e} | {rung['summary']['PHOTONS_TIME']:.3g} | "
                     f"{limb['snr_from_count']:.2f} / {limb['snr_predicted']:.2f} | "
                     f"{center['snr_from_count']:.2f} / {center['snr_predicted']:.2f} | "
                     f"[{rung['folder']}/observers_around.mp4]({rung['folder']}/observers_around.mp4) |")
    return lines + ["", "The ladder: [snr_ladder.mp4](snr_ladder.mp4)"]


def ladder(config, processor, precision, rungs, loops=5, yes=False, plan_only=False):
    found = environment.checks_for(needs_gpu=processor == "gpu", needs_video=True)
    if not environment.show(found):
        return False
    launch_lines.show_launch()
    try:
        nmu = make.photons_and_snr(dict(config, photons=rungs[0]), processor, precision, None)[2]
    except RuntimeError as error:
        print("\nThe engine refused this star: " + str(error).strip().splitlines()[-1])
        return False
    show_ladder(config, processor, precision, rungs, loops)
    if plan_only or not plan_display.confirmed(yes):
        return True
    label = f"ladder-{config['size']}-f{config['frames']}-{processor}{precision}-{ladder_label(rungs[0])}-{ladder_label(rungs[-1])}"
    asked = dict(config, processor=processor, precision=precision, ladder=rungs, loops=loops,
                 ladder_inclination=LADDER_INCLINATION)
    with runs.Run("make", label, asked) as run:
        rungs_done, kept = [], []
        for photons in rungs:
            rung, view = ladder_rung(config, photons, processor, precision, nmu, run, loops)
            rungs_done.append(rung)
            kept.append(view)
        videos.ladder_video(kept, run.folder, loops)
        for rung, view in zip(rungs_done, kept):
            os.remove(os.path.join(run.path(rung["folder"], "observers"), view["record"]["IMAGE"]))
        files.save_json({"rungs": rungs_done, "loops": loops}, run.path("ladder.json"))
        top = rungs_done[-1]["snr"][1]
        headline = (f"{len(rungs)} rungs, N = {rungs[0]:.0e} … {rungs[-1]:.0e}: SNR at the limb "
                    f"{rungs_done[0]['snr'][1]['snr_from_count']:.2f} … {top['snr_from_count']:.1f}")
        stills = ["snr_ladder_frame_0.png"] + [f"{rung['folder']}/observers_around_frame_0.png" for rung in rungs_done]
        run.finish(headline, ladder_lines(config, rungs_done), stills)
    return True

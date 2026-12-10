import math
import os
from lab.gpu_monitor import GpuMonitor

from lab import (engine, environment, files, frames, launch_lines, mp4, observer_files, plan, plan_display, prediction,
                 runs, snr, star, video_around, videos)


NOISY_SNR = 3
STAR_OPTIONS = ("seed", "limb", "spots", "observers", "size", "frames", "nmu", "chunk_size", "observers_per_pass")


def photons_and_snr(config, processor, precision, wanted_snr):
    nmu = engine.describe_engine(dict(config, photons=1), processor, precision)[0]["NMU"]
    if wanted_snr:
        return snr.photons_for_snr(wanted_snr, config["size"], config["frames"], nmu, config["limb"]), wanted_snr, nmu
    limb_mu = math.sqrt(1 - sum(snr.LIMB_RING) ** 2 / 4)
    counts = snr.expected_counts(config["photons"], config["size"], config["frames"], nmu, config["limb"], limb_mu)
    return config["photons"], math.sqrt(counts), nmu


def planned_views(config, processor, precision):
    observers = engine.describe_engine(dict(config, photons=1), processor, precision)[1]
    return [{"inclination": observer["INCLINATION_BIN_CENTER"], "record": {"SIZE": config["size"]}}
            for observer in observers]


def video_sizes(config, processor, precision):
    views = planned_views(config, processor, precision)
    sizes = {"each observer": (config["size"], config["size"])}
    sizes["observers_grid.mp4"] = videos.grid_size(views)
    sizes["observers_around.mp4"] = video_around.around_layout(views)["size"]
    return sizes


def media_bytes(config, processor, precision, loops):
    sizes = video_sizes(config, processor, precision)
    each = len(config["observers"]) * mp4.media_bytes(*sizes.pop("each observer"), config["frames"], loops)
    return each + sum(mp4.media_bytes(width, height, config["frames"], loops) for width, height in sizes.values())


def show_prediction(config, processor, precision, expected_snr, nmu, each, loops):
    predicted = prediction.predict(each)
    seconds = config["frames"] / mp4.FRAMES_PER_SECOND
    print(f"\nThe pictures: {star.describe_star(config)}, nmu {nmu}, on {processor}{precision}")
    print(f"  N = {config['photons']:.3e} → SNR at the limb ring ≈ {expected_snr:.1f}"
          + ("  (noisy: raise --snr or -n)" if expected_snr < NOISY_SNR else ""))
    print(f"  predicted: {plan_display.duration(predicted['seconds'])} ({predicted['speed']:.3g} photons/s, "
          f"{predicted['speed_source']}); {predicted['passes']} pass(es), "
          f"{predicted['device_bytes'] / 1e9:.2f} GB on the device")
    print(f"  videos: one rotation = {config['frames']} frames = {seconds:g} s at {mp4.FRAMES_PER_SECOND} fps, "
          f"repeated {loops}× = {seconds * loops:g} s each; one per observer, then all of them side by side, "
          "then around the star")
    for name, (width, height) in video_sizes(config, processor, precision).items():
        print(f"    {name}: {width}×{height}")
    print(f"  disk: {predicted['disk_bytes'] / 1e9:.2f} GB of raw images while it runs (deleted after), "
          f"~{media_bytes(config, processor, precision, loops) / 1e6:.0f} MB of mp4 kept")
    print("  pictures aren't measurements: no minimum N applies")


def observer_videos(views, observers_folder, config, nmu, output_folder, loops):
    observers = []
    for view in views:
        media = videos.observer_video(view, output_folder, loops)
        observers.append({"image": view["record"]["IMAGE"], "media": os.path.basename(media),
                          "snr": snr.snr_check(observers_folder, view["record"], config["photons"], nmu,
                                               config["limb"])})
        print(f"  {os.path.basename(media)}", flush=True)
    return observers


def combined_videos(views, output_folder, loops):
    made = [videos.grid_video(views, output_folder, loops), video_around.around_video(views, output_folder, loops)]
    for path in made:
        print(f"  {os.path.basename(path)}", flush=True)
    return [os.path.basename(path) for path in made]


def make(config, processor, precision, wanted_snr=None, loops=5, yes=False, plan_only=False):
    found = environment.checks_for(needs_gpu=processor == "gpu", needs_video=True)
    if not environment.show(found):
        return False
    launch_lines.show_launch()
    try:
        photons, expected_snr, nmu = photons_and_snr(config, processor, precision, wanted_snr)
    except RuntimeError as error:
        print("\nThe engine refused this star: " + str(error).strip().splitlines()[-1])
        return False
    config = dict(config, photons=photons)
    star_options = {name: config[name] for name in STAR_OPTIONS}
    show_prediction(config, processor, precision, expected_snr, nmu,
                    plan.point(processor, precision, photons, config["sms"], **star_options), loops)
    if plan_only or not plan_display.confirmed(yes):
        return True
    label = (f"{config['size']}-f{config['frames']}-{processor}{precision}"
             + (f"-snr{wanted_snr:g}" if wanted_snr else ""))
    asked = dict(config, processor=processor, precision=precision, snr_at_the_limb=wanted_snr, loops=loops)
    with runs.Run("make", label, asked) as run:
        observers_folder = run.path("observers")
        with GpuMonitor(interval_ms=1000) as monitor:
            summary = engine.run_engine(config, observers_folder, processor, precision)
        run.add_machine(summary)
        exposure = snr.center_count(photons, config["size"], config["frames"], nmu, config["limb"])
        views = frames.views_of(observers_folder, observer_files.observer_records(observers_folder), exposure)
        observers = observer_videos(views, observers_folder, config, nmu, run.folder, loops)
        combined = combined_videos(views, run.folder, loops)
        observer_files.delete_observer_images(observers_folder)
        files.save_json({"summary": summary, "gpu_monitor": monitor.summary(), "observers": observers,
                         "combined_videos": combined, "loops": loops}, run.path("make.json"))
        stills = ["observers_around_frame_0.png", "observers_grid_frame_0.png"] + \
                 [observer["image"].removesuffix(".bin") + "_frame_0.png" for observer in observers]
        lines = [star.describe_star(config), "",
                 f"Videos: one rotation ({config['frames']} frames at {mp4.FRAMES_PER_SECOND} fps), repeated "
                 f"{loops}×. All observers: [observers_around.mp4](observers_around.mp4), "
                 "[observers_grid.mp4](observers_grid.mp4).", "",
                 *star.phases_table([(f"{processor}{precision}", summary)]), "", *snr.snr_table(observers)]
        run.finish(snr.snr_headline(summary, observers), lines, stills)
    return True

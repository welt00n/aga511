import subprocess

from lab import build, key_values, speeds


DEFAULT_OBSERVERS = [1.5708, 1.0472, 0.5236, 0.0]


def default_star_config(photons, **changes):
    config = {"photons": photons, "seed": 42, "limb": 1.0, "spots": 3, "observers": DEFAULT_OBSERVERS,
              "size": 200, "frames": 150, "nmu": None, "chunk_size": 1024, "observers_per_pass": None,
              "sms": None, "variant": None}
    config.update(changes)
    return config


def engine_command(config, output_dir, processor, precision, chunk_range):
    binary = build.build_engine(processor, precision, variant=config.get("variant"))
    command = [binary, "-n", config["photons"], "-s", config["seed"],
               "-a", config["limb"], "--spots", config["spots"],
               "--observers", ",".join(f"{i:.17g}" for i in config["observers"]),
               "--size", config["size"], "--frames", config["frames"],
               "--chunk-size", config["chunk_size"], "--output-dir", output_dir, "--code-hash", build.code_hash()]
    if config["nmu"] is not None:
        command += ["--nmu", config["nmu"]]
    if config["observers_per_pass"] is not None:
        command += ["--observers-per-pass", config["observers_per_pass"]]
    if config.get("sms") is not None:
        command += ["--sms", config["sms"]]
    if chunk_range is not None:
        command += ["--first-chunk", chunk_range[0], "--last-chunk", chunk_range[1]]
    return [str(item) for item in command]


def engine_output(command):
    result = subprocess.run(command, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(f"Error running the engine:\n{' '.join(command)}\n{result.stderr}")
    return result.stdout


def run_engine_output(config, output_dir, processor="cpu", precision=64, chunk_range=None):
    output = engine_output(engine_command(config, output_dir, processor, precision, chunk_range))
    if config.get("variant") is None:
        for summary in key_values.lines_of_kind(output, "SUMMARY"):
            speeds.remember_engine_run(summary)
    return output


def run_engine(config, output_dir, processor="cpu", precision=64, chunk_range=None):
    return key_values.lines_of_kind(run_engine_output(config, output_dir, processor, precision, chunk_range),
                                    "SUMMARY")[0]


def describe_engine(config, processor="cpu", precision=64):
    output = engine_output(engine_command(config, ".", processor, precision, None) + ["--describe"])
    return key_values.lines_of_kind(output, "CONFIG")[0], key_values.lines_of_kind(output, "OBSERVER")

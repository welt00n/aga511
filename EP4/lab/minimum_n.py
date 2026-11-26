import functools
import json
import math

from lab import engine, speeds


AT_LEAST_SECONDS = 1.0
AT_LEAST_CHUNKS_PER_THREAD = 32
NICE_STEPS = (1, 1.5, 2, 3, 4, 5, 6, 8, 10)
MINIMUM_RULE = (
    "A run measures speed only if the GPU is busy long enough and evenly enough. Two rules, the larger wins: "
    f"(1) at least {AT_LEAST_SECONDS:g} s of photons, so that the launch and the clock's ramp-up don't dominate; "
    f"(2) at least {AT_LEAST_CHUNKS_PER_THREAD} chunks per resident thread, so that every SM gets a fair share and the "
    "slowest one doesn't decide the time (at 10⁷ photons on the laptop: 9 766 chunks for 27 648 threads, and pass "
    "times varied 0.6–1.6×; research/pass_order.py).")


@functools.cache
def described(processor, precision, sms, variant, star_json):
    config = engine.default_star_config(1, sms=sms, variant=variant, **json.loads(star_json))
    return engine.describe_engine(config, processor, precision)[0]


def describe(each):
    return described(each["processor"], each["precision"], each["sms"], each["variant"],
                     json.dumps(each["star"], sort_keys=True))


def resident_threads(launch):
    if launch["PROCESSOR"] != "GPU":
        return launch["COMPUTE_UNITS"]
    return launch["COMPUTE_UNITS"] * launch["THREADS_PER_BLOCK"] * launch["BLOCKS_PER_UNIT"]


def minimum_photons(processor, precision, sms=None, variant=None):
    launch = described(processor, precision, sms, variant, "{}")
    speed, source = speeds.speed_of(processor, precision, sms)
    by_time = AT_LEAST_SECONDS * speed
    by_work = AT_LEAST_CHUNKS_PER_THREAD * resident_threads(launch) * launch["CHUNK_SIZE"]
    return {"minimum": int(max(by_time, by_work)), "by_time": int(by_time), "by_work": int(by_work),
            "speed": speed, "speed_source": source, "resident_threads": resident_threads(launch)}


def nice_above(value):
    exponent = math.floor(math.log10(value))
    for step in NICE_STEPS:
        if step * 10 ** exponent >= value:
            return int(step * 10 ** exponent)


def reference_photons(processor, precision, seconds):
    minimum = minimum_photons(processor, precision)
    return nice_above(max(minimum["minimum"], seconds * minimum["speed"]))


def validity(each):
    if each["photons"] >= minimum_photons(each["processor"], each["precision"], each["sms"])["minimum"]:
        return "valid"
    return "INVALID"

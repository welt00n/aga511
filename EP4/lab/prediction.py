from lab import minimum_n, speeds


SERIAL_SECONDS = 0.6
DISK_BYTES_PER_SECOND = 1e9


def predict(each):
    speed, source = speeds.speed_of(each["processor"], each["precision"], each["sms"])
    launch = minimum_n.describe(each)
    disk_bytes = launch["OBSERVER_BYTES"] * launch["OBSERVERS"]
    seconds = launch["PASSES"] * each["photons"] / speed + SERIAL_SECONDS + disk_bytes / DISK_BYTES_PER_SECOND
    return {"seconds": seconds, "speed": speed, "speed_source": source, "passes": launch["PASSES"],
            "device_bytes": launch["IMAGE_BYTES"], "disk_bytes": disk_bytes}

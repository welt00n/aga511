from lab import engine, files, minimum_n, prediction


def point(processor, precision, photons, sms=None, variant=None, repeat=1, **star):
    return {"processor": processor, "precision": precision, "sms": sms, "photons": int(photons),
            "variant": variant, "repeat": repeat, "star": star}


def key(each):
    name = f"{each['processor']}{each['precision']}"
    name += f"-{each['variant']}" if each["variant"] else ""
    name += f"-sms{each['sms']:02d}" if each["sms"] else ""
    name += f"-n{each['photons']:.2e}-r{each['repeat']}"
    if each["star"]:
        name += "-" + "-".join(f"{option}{value}" for option, value in sorted(each["star"].items()))
    return name.replace("+", "")


def star_config(each):
    return engine.default_star_config(each["photons"], sms=each["sms"], variant=each["variant"], **each["star"])


class Plan:
    def __init__(self):
        self.entries = {}
        self.tasks = []

    def add(self, each, part):
        name = key(each)
        if name not in self.entries:
            self.entries[name] = {"key": name, "point": each, "parts": [], "prediction": prediction.predict(each),
                                  "validity": minimum_n.validity(each)}
        if part not in self.entries[name]["parts"]:
            self.entries[name]["parts"].append(part)
        return name

    def add_task(self, part, name, seconds, detail):
        self.tasks.append({"part": part, "name": name, "seconds": seconds, "detail": detail})

    def keys_of(self, part):
        return [name for name, entry in self.entries.items() if part in entry["parts"]]

    def points(self):
        return list(self.entries.values())

    def total_seconds(self):
        return (sum(entry["prediction"]["seconds"] for entry in self.entries.values())
                + sum(task["seconds"] for task in self.tasks))

    def invalid(self):
        return [entry for entry in self.entries.values() if entry["validity"] == "INVALID"]

    def shared(self):
        return [entry for entry in self.entries.values() if len(entry["parts"]) > 1]

    def as_data(self):
        return {"points": self.points(), "tasks": self.tasks, "total_seconds": self.total_seconds(),
                "minimum_rule": minimum_n.MINIMUM_RULE}

    def save(self, path):
        files.save_json(self.as_data(), path)

from lab import build, checks, minimum_n, plan, speeds


COST_SIZES = (512, 1024, 2048)
COST_FRAMES = (150, 300, 600, 1000)
COST_OBSERVERS = (4, 7)
COST_SNR = 10
KERNEL_VARIANTS = ("scene_in_global", "no_fma", "sections")
REGISTER_CAPS = {64: [None, 72, 64, 56, 48, 40, 32], 32: [None, 64, 56, 48, 40, 32]}
SM_STEPS = (1, 2, 3, 4, 6, 9, 12, 18, 24, 36, 48)
PROBLEM_FACTORS = (0.4, 1, 2)
DIGEST_PHOTONS = 2 * 10 ** 10
VALIDATION_PHOTONS = 10 ** 8

for caps in REGISTER_CAPS.values():
    for cap in caps:
        if cap:
            build.GPU_VARIANTS[f"registers_{cap}"] = [f"-maxrregcount={cap}"]


def all_sms():
    return minimum_n.described("gpu", 64, None, None, "{}")["COMPUTE_UNITS_TOTAL"]


def sm_counts():
    total = all_sms()
    return [n for n in SM_STEPS if n < total] + [total]


def on(sms):
    return None if sms == all_sms() else sms


def reference_photons(seconds):
    return {f"gpu{precision}": minimum_n.reference_photons("gpu", precision, seconds) for precision in build.PRECISIONS}


def reference(settings, processor, precision):
    return settings["photons"][f"{processor}{precision}"]


def repeats(settings):
    return range(1, settings["repeats"] + 1)


def star(settings):
    return settings.get("star", {})


def measured(settings, processor, precision, photons, sms=None, repeat=1):
    return plan.point(processor, precision, photons, sms, repeat=repeat, **star(settings))


def baseline(settings, precision, repeat):
    return measured(settings, "gpu", precision, reference(settings, "gpu", precision), repeat=repeat)


def add_speed(the_plan, settings):
    for repeat in repeats(settings):
        for precision in build.PRECISIONS:
            the_plan.add(baseline(settings, precision, repeat), "speed")
            the_plan.add(dict(baseline(settings, precision, repeat), sms=1), "speed")


def add_kernel(the_plan, settings):
    for repeat in repeats(settings):
        for precision in build.PRECISIONS:
            the_plan.add(baseline(settings, precision, repeat), "kernel")
            for variant in KERNEL_VARIANTS:
                the_plan.add(dict(baseline(settings, precision, repeat), variant=variant), "kernel")


def register_variant(cap):
    return f"registers_{cap}" if cap else None


def add_occupancy(the_plan, settings):
    for repeat in repeats(settings):
        for precision, caps in REGISTER_CAPS.items():
            for cap in caps if repeat % 2 else caps[::-1]:
                the_plan.add(dict(baseline(settings, precision, repeat), variant=register_variant(cap)), "occupancy")


def add_scaling(the_plan, settings):
    for repeat in repeats(settings):
        for precision in build.PRECISIONS:
            photons = reference(settings, "gpu", precision)
            for sms in sm_counts():
                the_plan.add(measured(settings, "gpu", precision, photons, on(sms), repeat), f"strong-fp{precision}")
                the_plan.add(measured(settings, "gpu", precision, photons * sms // all_sms(), on(sms), repeat),
                             f"weak-fp{precision}")
        for photons in problem_sizes(settings):
            for sms in (1, all_sms()):
                the_plan.add(measured(settings, "gpu", 32, photons, on(sms), repeat), "problem-size-fp32")


def problem_sizes(settings):
    return [minimum_n.nice_above(factor * reference(settings, "gpu", 32)) for factor in PROBLEM_FACTORS]


def validation_checks(settings):
    gpu64 = reference(settings, "gpu", 64)
    return [("independent", "gpu", 64, VALIDATION_PHOTONS), ("precision", "gpu", 64, gpu64),
            ("gpu", "gpu", 64, VALIDATION_PHOTONS), ("gpu", "gpu", 32, VALIDATION_PHOTONS)]


def check_seconds(name, processor, precision, photons):
    gpu = photons / speeds.speed_of("gpu", precision)[0]
    if name == "precision":
        return photons / speeds.speed_of("gpu", 64)[0] + photons / speeds.speed_of("gpu", 32)[0] + 2
    return photons / speeds.speed_of("cpu", precision)[0] + gpu + 2


def add_validation(the_plan, settings):
    for precision in build.PRECISIONS:
        the_plan.add(measured(settings, "gpu", precision, DIGEST_PHOTONS), "digests")
    for name, processor, precision, photons in validation_checks(settings):
        the_plan.add_task("validation", f"{name}-{processor}{precision}", check_seconds(name, processor, precision,
                                                                                        photons),
                          f"{checks.CHECKS[name].__name__} at N = {photons:.1e} (N set by the statistics)")


def add_costs(the_plan, settings):
    return None


ADD = {"costs": add_costs, "validation": add_validation, "kernel": add_kernel, "occupancy": add_occupancy,
       "speed": add_speed,
       "scaling": add_scaling}


def measurement_plan(settings):
    the_plan = plan.Plan()
    for part in settings["parts"]:
        ADD[part](the_plan, settings)
    return the_plan

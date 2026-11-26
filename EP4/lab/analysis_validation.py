import os

from lab import checks, engine, part_plans


def analyse_validation(folder, settings, results):
    found = []
    for name, processor, precision, photons in part_plans.validation_checks(settings):
        config = engine.default_star_config(photons, **part_plans.star(settings))
        result = checks.run_check(name, config, processor, precision,
                                  os.path.join(folder, "validation", f"{name}-{processor}{precision}"))
        found.append({key: result[key] for key in ("name", "processor", "precision", "passed", "headline", "data")})
        print(f"  validation {name}-{processor}{precision}: {result['headline']}", flush=True)
    digests = {f"{result['processor']}{result['precision']}": result["IMAGE_DIGEST"] for result in results
               if "digests" in result["parts"]}
    return {"checks": found, "digests": digests, "digest_photons": part_plans.DIGEST_PHOTONS}

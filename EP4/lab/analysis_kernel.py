from lab import build, compiled_kernel, instruction_mix, part_plans, part_results


def analyse_kernel(folder, settings, results):
    data = {"resources": {}, "variants": {}, "sections": {}}
    for precision in build.PRECISIONS:
        base = part_results.one_of(results, settings, precision)
        summary = base[0]["SUMMARY"]
        data["resources"][f"fp{precision}"] = {
            "registers": summary["REGISTERS_PER_THREAD"], "spill_bytes": compiled_kernel.spill_bytes(precision, None),
            "local_bytes": summary["LOCAL_BYTES_PER_THREAD"], "constant_bytes": summary["CONSTANT_BYTES"],
            "threads_per_block": summary["THREADS_PER_BLOCK"], "blocks_per_sm": summary["BLOCKS_PER_UNIT"],
            "occupancy": summary["OCCUPANCY"]}
        rows = [dict(part_results.run_row(base, base), variant="baseline",
                     spill_bytes=compiled_kernel.spill_bytes(precision, None))]
        for variant in part_plans.KERNEL_VARIANTS:
            group = part_results.one_of(results, settings, precision, variant)
            rows.append(dict(part_results.run_row(group, base), variant=variant,
                             spill_bytes=compiled_kernel.spill_bytes(precision, variant)))
        data["variants"][f"fp{precision}"] = rows
        sections = part_results.one_of(results, settings, precision, "sections")[0]["SECTIONS"]
        data["sections"][f"fp{precision}"] = [{"name": s["NAME"], "share": s["SHARE"]} for s in sections]
    data["instruction_mix"] = {name: mix["units"] for name, mix in
                               instruction_mix.mixes_as_data(instruction_mix.mixes_of_the_kernel()).items()}
    return data

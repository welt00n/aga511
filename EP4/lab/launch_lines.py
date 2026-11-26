from lab import build, device, gpu_monitor, minimum_n, occupancy


def gpu_line(limits, launch):
    warps = limits["MAX_THREADS_PER_SM"] // limits["WARP_SIZE"]
    return (f"  {limits['NAME']}, cc {launch['COMPUTE_CAPABILITY']}, {launch['COMPUTE_UNITS_TOTAL']} SMs; per SM: "
            f"{limits['MAX_THREADS_PER_SM']} threads ({warps} warps of {limits['WARP_SIZE']}), "
            f"{limits['REGISTERS_PER_SM']} registers, at most {limits['MAX_BLOCKS_PER_SM']} blocks")


def spaced(number):
    return f"{number:,}".replace(",", " ")


def launch_line(precision, limits, launch):
    threads_per_sm = launch["THREADS_PER_BLOCK"] * launch["BLOCKS_PER_UNIT"]
    warps = threads_per_sm // limits["WARP_SIZE"]
    allowed = min(occupancy.warps_allowed_by_registers(launch["REGISTERS_PER_THREAD"], limits),
                  occupancy.max_warps(limits))
    whole = " (blocks fit only whole)" if warps < allowed else ""
    return (f"  FP{precision}: {launch['REGISTERS_PER_THREAD']} registers per thread (they allow {allowed} warps per SM) "
            f"→ {launch['THREADS_PER_BLOCK']} threads per block × {launch['BLOCKS_PER_UNIT']} block(s) per SM = "
            f"{warps} warps per SM{whole}, occupancy {launch['OCCUPANCY']:.2f}; "
            f"{spaced(threads_per_sm * launch['COMPUTE_UNITS_TOTAL'])} threads in all")


def launch_lines(limits, launches):
    return (["\nThe GPU and the launch (the occupancy API sizes the blocks from the registers; one grid fills "
             "every SM once):", gpu_line(limits, launches[64])]
            + [launch_line(precision, limits, launch) for precision, launch in launches.items()])


def show_launch():
    if not gpu_monitor.gpu_is_visible():
        return
    limits = device.limits()
    launches = {precision: minimum_n.described("gpu", precision, None, None, "{}") for precision in build.PRECISIONS}
    if limits:
        print("\n".join(launch_lines(limits, launches)))

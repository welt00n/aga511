import math


REGISTER_STEP = 8
PARTITIONS_PER_SM = 4


def registers_per_warp(registers, device):
    return math.ceil(registers / REGISTER_STEP) * REGISTER_STEP * device["WARP_SIZE"]


def max_warps(device):
    return device["MAX_THREADS_PER_SM"] // device["WARP_SIZE"]


def warps_allowed_by_registers(registers, device):
    registers_per_partition = device["REGISTERS_PER_SM"] // PARTITIONS_PER_SM
    return PARTITIONS_PER_SM * (registers_per_partition // registers_per_warp(registers, device))


def occupancy_allowed_by_registers(registers, device):
    return min(warps_allowed_by_registers(registers, device), max_warps(device)) / max_warps(device)


def occupancy_row(registers, spills, device):
    warps = min(warps_allowed_by_registers(registers, device), max_warps(device))
    return {"registers": registers, "spill_bytes": spills,
            "registers_per_warp": registers_per_warp(registers, device),
            "warps_allowed_by_registers": warps_allowed_by_registers(registers, device),
            "max_warps": max_warps(device), "threads_per_sm": warps * device["WARP_SIZE"],
            "occupancy_at_most": occupancy_allowed_by_registers(registers, device)}

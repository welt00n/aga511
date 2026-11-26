import os
import re
import subprocess
import tempfile

from lab import build, files, occupancy, paths


KNOWN_TARGETS = {
    "80": {"NAME": "A30 (NVIDIA's Ampere tuning guide)", "COMPUTE_CAPABILITY": 80, "SMS": 56,
           "REGISTERS_PER_SM": 65536, "MAX_THREADS_PER_SM": 2048, "MAX_BLOCKS_PER_SM": 32, "WARP_SIZE": 32},
}
KERNEL_ENTRY = "Compiling entry function '_Z13trace_photons"


def kernel_resources(report):
    part = report[report.find(KERNEL_ENTRY):]
    registers = re.search(r"Used (\d+) registers", part)
    spills = re.search(r"(\d+) bytes spill stores", part)
    return int(registers.group(1)), int(spills.group(1)) if spills else 0


def spill_bytes(precision, variant=None):
    report = files.read_text(build.binary_path("gpu", precision, variant) + ".report") or ""
    return kernel_resources(report)[1] if KERNEL_ENTRY in report else None


def compiled_resources(precision, architecture):
    with tempfile.TemporaryDirectory() as folder:
        command = [build.NVCC, *build.FLAGS, *build.architecture_flags(architecture),
                   *(["-DSTAR_FP32"] if precision == 32 else []), "-cubin", "-Xptxas", "-v", "gpu/gpu.cu",
                   "-o", os.path.join(folder, "gpu.cubin")]
        result = subprocess.run(command, cwd=paths.ENGINE_FOLDER, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(f"compiling for sm_{architecture} failed:\n{result.stderr}")
    return kernel_resources(result.stderr)


def target_occupancy(architecture):
    device = KNOWN_TARGETS[architecture]
    rows = {}
    for precision in build.PRECISIONS:
        registers, spills = compiled_resources(precision, architecture)
        rows[f"fp{precision}"] = occupancy.occupancy_row(registers, spills, device)
    return {"target": f"sm_{architecture}", "device": device, "precisions": rows}

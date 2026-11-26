import functools
import glob
import hashlib
import os
import re
import shutil
import subprocess

from lab import files, paths


DEFAULT_CUDA = "/usr/local/cuda"


def cuda_tool(name):
    for home in (DEFAULT_CUDA, os.environ.get("CUDA_HOME"), os.environ.get("CUDA_PATH")):
        if home and os.path.exists(os.path.join(home, "bin", name)):
            return os.path.join(home, "bin", name)
    return shutil.which(name) or os.path.join(DEFAULT_CUDA, "bin", name)


NVCC = cuda_tool("nvcc")
SHARED_SOURCES = ["main.cu", "run/options.cu", "run/work.cu", "run/pass.cu", "physics/scene.cu",
                  "physics/observers.cu", "run/image.cu", "run/observer_files.cu", "run/report.cu",
                  "random/rng_test.cu"]
PROCESSOR_SOURCES = {"cpu": ["cpu/cpu.cu", "cpu/cpu_device.cu"],
                     "gpu": ["gpu/gpu.cu", "gpu/gpu_image.cu", "gpu/gpu_sms.cu", "gpu/gpu_device.cu",
                             "random/gpu_rng_test.cu"]}
PROCESSORS = ("cpu", "gpu")
PRECISIONS = (64, 32)
FLAGS = ["-O2", "-std=c++17", "-I.", "-Xcompiler", "-Wall"]
GPU_VARIANTS = {
    "sections": ["-DSTAR_SECTION_TIMERS"],
    "scene_in_global": ["-DSTAR_SCENE_IN_GLOBAL"],
    "registers_64": ["-maxrregcount=64"],
    "registers_40": ["-maxrregcount=40"],
    "no_fma": ["--fmad=false"],
}


def binary_name(processor, precision, variant=None):
    return f"star_{processor}{precision}" + (f"_{variant}" if variant else "")


def binary_path(processor, precision, variant=None):
    return os.path.join(paths.BUILD_FOLDER, binary_name(processor, precision, variant))


def variant_flags(processor, variant):
    if variant is None:
        return []
    if processor != "gpu" or variant not in GPU_VARIANTS:
        raise ValueError(f"no {processor} variant called {variant}; GPU variants: {', '.join(GPU_VARIANTS)}")
    return GPU_VARIANTS[variant]


NATIVE_SINCE = (11, 6)


@functools.lru_cache(maxsize=None)
def nvcc_release():
    found = re.search(r"release (\d+)\.(\d+)", nvcc_version())
    return (int(found.group(1)), int(found.group(2))) if found else (0, 0)


@functools.lru_cache(maxsize=None)
def gpu_compute_capability():
    result = subprocess.run([shutil.which("nvidia-smi") or "nvidia-smi", "--query-gpu=compute_cap",
                             "--format=csv,noheader"], capture_output=True, text=True)
    first = result.stdout.split()[0] if result.returncode == 0 and result.stdout.split() else ""
    return first.replace(".", "") if re.fullmatch(r"\d+\.\d+", first) else None


def architecture_flags(architecture):
    if architecture == "native" and nvcc_release() < NATIVE_SINCE and gpu_compute_capability():
        architecture = gpu_compute_capability()
    if architecture == "native":
        return ["-arch=native"]
    return ["-gencode", f"arch=compute_{architecture},code=sm_{architecture}"]


def nvcc_command(processor, precision, architecture="native", variant=None):
    precision_flags = ["-DSTAR_FP32"] if precision == 32 else []
    report_flags = ["-Xptxas", "-v"] if processor == "gpu" else []
    sources = SHARED_SOURCES + PROCESSOR_SOURCES[processor]
    return [NVCC, *FLAGS, *architecture_flags(architecture), *precision_flags, *variant_flags(processor, variant),
            *report_flags, *sources, "-o", binary_path(processor, precision, variant)]


def engine_sources():
    sources = glob.glob(os.path.join(paths.ENGINE_FOLDER, "**", "*.cu*"), recursive=True)
    return sorted(path for path in sources if not path.startswith(paths.BUILD_FOLDER + os.sep))


@functools.cache
def code_hash():
    digest = hashlib.sha256()
    for path in engine_sources():
        digest.update(os.path.relpath(path, paths.ENGINE_FOLDER).encode())
        with open(path, "rb") as file:
            digest.update(file.read())
    return digest.hexdigest()[:12]


@functools.cache
def nvcc_version():
    return subprocess.run([NVCC, "--version"], capture_output=True, text=True).stdout


def build_hash(command):
    digest = hashlib.sha256()
    digest.update(code_hash().encode())
    digest.update(" ".join(command).encode())
    digest.update(nvcc_version().encode())
    return digest.hexdigest()[:12]


@functools.cache
def build_engine(processor="cpu", precision=64, architecture="native", verbose=False, variant=None):
    command = nvcc_command(processor, precision, architecture, variant)
    binary = binary_path(processor, precision, variant)
    wanted_hash = build_hash(command)
    if os.path.exists(binary) and files.read_text(binary + ".hash") == wanted_hash:
        return binary
    os.makedirs(paths.BUILD_FOLDER, exist_ok=True)
    if verbose:
        print(" ".join(command))
    result = subprocess.run(command, cwd=paths.ENGINE_FOLDER, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(f"Error building {os.path.basename(binary)}:\n{result.stdout}{result.stderr}")
    files.write_text(binary + ".report", result.stderr)
    files.write_text(binary + ".hash", wanted_hash)
    return binary


def build_all(architecture="native"):
    return [build_engine(processor, precision, architecture, verbose=True)
            for processor in PROCESSORS for precision in PRECISIONS]

import functools
import os
import subprocess
import tempfile

from lab import build, paths


LIMITS_SOURCE = r"""
#include <cstdio>
#include <cuda_runtime.h>

int main() {
    cudaDeviceProp p;
    if (cudaGetDeviceProperties(&p, 0) != cudaSuccess) return 1;
    printf("NAME=%s\n", p.name);
    printf("COMPUTE_CAPABILITY=%d%d\n", p.major, p.minor);
    printf("SMS=%d\n", p.multiProcessorCount);
    printf("REGISTERS_PER_SM=%d\n", p.regsPerMultiprocessor);
    printf("MAX_THREADS_PER_SM=%d\n", p.maxThreadsPerMultiProcessor);
    printf("MAX_BLOCKS_PER_SM=%d\n", p.maxBlocksPerMultiProcessor);
    printf("WARP_SIZE=%d\n", p.warpSize);
    printf("SHARED_MEMORY_PER_SM=%zu\n", p.sharedMemPerMultiprocessor);
    return 0;
}
"""


def parse_limits(text):
    pairs = (line.split("=", 1) for line in text.splitlines() if "=" in line)
    return {key: value if key == "NAME" else int(value) for key, value in pairs}


@functools.cache
def limits():
    binary = os.path.join(paths.BUILD_FOLDER, "device_limits")
    if not os.path.exists(binary):
        os.makedirs(paths.BUILD_FOLDER, exist_ok=True)
        with tempfile.NamedTemporaryFile("w", suffix=".cu", delete=False) as source:
            source.write(LIMITS_SOURCE)
        subprocess.run([build.NVCC, source.name, "-o", binary], check=True, capture_output=True)
        os.remove(source.name)
    result = subprocess.run([binary], capture_output=True, text=True)
    return parse_limits(result.stdout) if result.returncode == 0 else None

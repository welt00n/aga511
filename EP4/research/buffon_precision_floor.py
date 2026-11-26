import math
import os
from decimal import Decimal, getcontext
from fractions import Fraction

import common
from lab import build, key_values

getcontext().prec = 40
TRUE_PI = Decimal("3.14159265358979323846264338327950288")
ALL_PAIRS = 2 ** 64
NEEDLE_K = math.pi * math.sqrt(math.pi / 2 - 1)
EP3_RUNS = os.path.join(common.EP4_FOLDER, "..", "EP3", "runs")
EP3_MEASURED = {64: ("2026-11-08_20-36-22-gpu-fp64", "3.1415942", "0.0000024", "9.71e11"),
                32: ("2026-11-08_21-28-23-gpu-fp32", "3.1415926", "0.0000014", "3.07e12"),
                16: ("2026-11-08_21-42-03-gpu-fp16", "3.1412144", "0.0000014", "3.07e12")}

ENUMERATION = r"""
#include <stdio.h>
#include <curand_kernel.h>
#include <cuda_fp16.h>

const double PI = M_PI;
const double L = 1.0;
const double D = 1.0;
const unsigned long long DRAWS = 1ULL << 32;
const int CHECKED_DRAWS = 64;

struct Fp64 {
    double reach;
    __device__ Fp64(unsigned int angle_draw) {
        double theta = _curand_uniform_double(angle_draw) * (PI/2.0);
        reach = (L/2.0) * sin(theta);
    }
    __device__ bool crosses(unsigned int centre_draw) const {
        double x = _curand_uniform_double(centre_draw) * (D/2.0);
        return x <= reach;
    }
};

struct Fp32 {
    float reach;
    __device__ Fp32(unsigned int angle_draw) {
        float theta = _curand_uniform(angle_draw) * (float) (PI/2.0);
        reach = (float) (L/2.0) * sinf(theta);
    }
    __device__ bool crosses(unsigned int centre_draw) const {
        float x = _curand_uniform(centre_draw) * (float) (D/2.0);
        return x <= reach;
    }
};

struct Fp16 {
    __half reach;
    __device__ Fp16(unsigned int angle_draw) {
        __half theta = __hmul(__float2half(_curand_uniform(angle_draw)), __float2half((float) (PI/2.0)));
        reach = __hmul(__float2half((float) (L/2.0)), hsin(theta));
    }
    __device__ bool crosses(unsigned int centre_draw) const {
        __half x = __hmul(__float2half(_curand_uniform(centre_draw)), __float2half((float) (D/2.0)));
        return __hle(x, reach);
    }
};

template <typename Needle>
__device__ unsigned long long crossing_centres(const Needle &needle) {
    unsigned long long low = 0, high = DRAWS;
    while (low < high) {
        unsigned long long middle = (low + high) / 2;
        if (needle.crosses((unsigned int) middle)) {
            low = middle + 1;
        } else {
            high = middle;
        }
    }
    return low;
}

template <typename Needle>
__device__ bool crossing_is_a_prefix(const Needle &needle, unsigned long long count) {
    bool below = count == 0 || needle.crosses((unsigned int) (count - 1));
    bool above = count == DRAWS || !needle.crosses((unsigned int) count);
    return below && above;
}

template <typename Needle>
__global__ void count_all_pairs(unsigned long long *crossings, unsigned long long *broken) {
    unsigned long long stride = (unsigned long long) gridDim.x * blockDim.x;
    unsigned long long mine = 0, my_broken = 0;
    for (unsigned long long angle = blockIdx.x * blockDim.x + threadIdx.x; angle < DRAWS; angle += stride) {
        Needle needle((unsigned int) angle);
        unsigned long long count = crossing_centres(needle);
        mine += count;
        my_broken += crossing_is_a_prefix(needle, count) ? 0 : 1;
    }
    atomicAdd(crossings, mine);
    atomicAdd(broken, my_broken);
}

__global__ void compare_with_curand(int *same_float, int *same_double) {
    curandStatePhilox4_32_10_t raw, as_float, as_double;
    curand_init(42, 7, 0, &raw);
    curand_init(42, 7, 0, &as_float);
    curand_init(42, 7, 0, &as_double);
    *same_float = *same_double = 1;
    for (int i = 0; i < CHECKED_DRAWS; i++) {
        unsigned int bits = curand(&raw);
        *same_float &= curand_uniform(&as_float) == _curand_uniform(bits);
        *same_double &= curand_uniform_double(&as_double) == _curand_uniform_double(bits);
    }
}

template <typename Needle>
void count(const char *name, unsigned long long *crossings, unsigned long long *broken) {
    cudaMemset(crossings, 0, sizeof(unsigned long long));
    cudaMemset(broken, 0, sizeof(unsigned long long));
    cudaEvent_t start, stop;
    cudaEventCreate(&start);
    cudaEventCreate(&stop);
    cudaEventRecord(start);
    count_all_pairs<Needle><<<4096, 256>>>(crossings, broken);
    cudaEventRecord(stop);
    cudaEventSynchronize(stop);
    float milliseconds;
    cudaEventElapsedTime(&milliseconds, start, stop);
    unsigned long long host_crossings, host_broken;
    cudaMemcpy(&host_crossings, crossings, sizeof(host_crossings), cudaMemcpyDeviceToHost);
    cudaMemcpy(&host_broken, broken, sizeof(host_broken), cudaMemcpyDeviceToHost);
    printf("PRECISION=%s CROSSINGS=%llu NOT_A_PREFIX=%llu SECONDS=%.2f ERROR=%s\n", name, host_crossings,
           host_broken, milliseconds / 1000, cudaGetErrorString(cudaGetLastError()));
}

int main() {
    int *flags;
    unsigned long long *crossings, *broken;
    cudaMalloc(&flags, 2 * sizeof(int));
    cudaMalloc(&crossings, sizeof(unsigned long long));
    cudaMalloc(&broken, sizeof(unsigned long long));
    compare_with_curand<<<1, 1>>>(flags, flags + 1);
    int same[2];
    cudaMemcpy(same, flags, sizeof(same), cudaMemcpyDeviceToHost);
    printf("CURAND_UNIFORM_IS_ONE_DRAW=%s CURAND_UNIFORM_DOUBLE_IS_ONE_DRAW=%s\n",
           same[0] ? "YES" : "NO", same[1] ? "YES" : "NO");
    count<Fp64>("64", crossings, broken);
    count<Fp32>("32", crossings, broken);
    count<Fp16>("16", crossings, broken);
    return 0;
}
"""


def enumerate_on_gpu():
    folder = common.scratch_folder("buffon_precision_floor")
    source, binary = os.path.join(folder, "enumerate.cu"), os.path.join(folder, "enumerate")
    with open(source, "w") as file:
        file.write(ENUMERATION)
    common.run([build.NVCC, source, "-o", binary, "-O2", "-arch=native"])
    lines = [key_values.parse_key_values(line) for line in common.run([binary]).splitlines()]
    return lines[0], {line["PRECISION"]: line for line in lines[1:]}


def pi_the_needles_converge_to(crossings):
    probability = Fraction(crossings, ALL_PAIRS)
    estimate = Fraction(2) / probability
    return Decimal(estimate.numerator) / Decimal(estimate.denominator)


def decimals_reachable(bias):
    return math.floor(-math.log10(abs(bias))) if bias else None


def report(transforms, counts):
    print("1. How EP3 turns cuRAND's bits into a uniform (checked on the GPU, 64 draws of a Philox state):")
    print(f"   curand_uniform        = one 32-bit draw × 2^-32 + 2^-33: {transforms['CURAND_UNIFORM_IS_ONE_DRAW']}")
    print(f"   curand_uniform_double = one 32-bit draw × 2^-32 + 2^-32: {transforms['CURAND_UNIFORM_DOUBLE_IS_ONE_DRAW']}")
    print("   So every uniform, even in FP64, takes one of 2^32 values: a needle is one of 2^64 (centre, angle) pairs.")
    print("\n2. Every pair counted (2^32 angles × a binary search over the 2^32 centres), EP3's own arithmetic:")
    for precision in (64, 32, 16):
        line = counts[precision]
        if line["NOT_A_PREFIX"] != 0 or line["ERROR"] != "no":
            print(f"   FP{precision}: the count is not valid ({line})")
            continue
        limit = pi_the_needles_converge_to(line["CROSSINGS"])
        bias = float(limit - TRUE_PI)
        needles_to_see_it = (2 * NEEDLE_K / abs(bias)) ** 2
        print(f"   FP{precision}: {line['CROSSINGS']:,} of 2^64 pairs cross ({line['SECONDS']:.1f} s on the GPU)")
        print(f"      with infinitely many needles, π → {limit:.15f}; bias {bias:+.3e} "
              f"→ at most {decimals_reachable(bias)} correct decimals")
        print(f"      the bias shows at 2σ after ~{needles_to_see_it:.1e} needles (error = {NEEDLE_K:.3f}/√N)")
        run, value, sigma, needles = EP3_MEASURED[precision]
        pull = (Decimal(value) - limit) / Decimal(sigma)
        print(f"      EP3 measured ({needles} needles, {run}): π = {value} ± {sigma}, {float(pull):+.1f}σ from this limit")


with common.recorded(__file__):
    print("What is the best π each precision of EP3 can ever give? The needle uses two uniforms from cuRAND;")
    print("with infinitely many needles, the estimate converges to 2/P, where P is the exact fraction of all")
    print("possible (centre, angle) draws that cross. We count P exactly, assuming an ideal generator.\n")
    report(*enumerate_on_gpu())

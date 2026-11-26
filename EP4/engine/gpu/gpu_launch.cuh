#ifndef GPU_LAUNCH_CUH
#define GPU_LAUNCH_CUH

#include "gpu/gpu_device.cuh"
#include "run/run.cuh"

typedef struct {
    int threads_per_block;
    int blocks_per_sm;
    int blocks;
    bool cooperative;
} Launch;

template <typename Kernel>
static Launch choose_launch(Kernel kernel) {
    Launch launch;
    int smallest_full_grid;
    check(cudaOccupancyMaxPotentialBlockSize(&smallest_full_grid, &launch.threads_per_block, kernel, 0, 0),
          "choosing the block size");
    check(cudaOccupancyMaxActiveBlocksPerMultiprocessor(&launch.blocks_per_sm, kernel, launch.threads_per_block, 0),
          "counting blocks per SM");
    launch.blocks = launch.blocks_per_sm * gpu_attribute(cudaDevAttrMultiProcessorCount);
    launch.cooperative = gpu_attribute(cudaDevAttrCooperativeLaunch) == 1;
    return launch;
}

static double run_kernel(const void *kernel, Launch launch, void **arguments) {
    cudaEvent_t started, finished;
    check(cudaEventCreate(&started), "creating an event");
    check(cudaEventCreate(&finished), "creating an event");
    check(cudaEventRecord(started), "recording the kernel's start");
    if (launch.cooperative) {
        check(cudaLaunchCooperativeKernel(kernel, launch.blocks, launch.threads_per_block, arguments, 0, 0),
              "launching the kernel");
    } else {
        check(cudaLaunchKernel(kernel, launch.blocks, launch.threads_per_block, arguments, 0, 0),
              "launching the kernel");
    }
    check(cudaEventRecord(finished), "recording the kernel's end");
    check(cudaEventSynchronize(finished), "waiting for the kernel");
    float milliseconds = 0;
    check(cudaEventElapsedTime(&milliseconds, started, finished), "timing the kernel");
    cudaEventDestroy(started);
    cudaEventDestroy(finished);
    return milliseconds / 1e3;
}

template <typename Kernel>
static KernelResources describe_kernel(Kernel kernel, Launch launch, int max_threads_per_sm) {
    cudaFuncAttributes attributes;
    check(cudaFuncGetAttributes(&attributes, kernel), "reading the kernel's attributes");
    KernelResources resources;
    resources.registers_per_thread = attributes.numRegs;
    resources.local_bytes_per_thread = attributes.localSizeBytes;
    resources.constant_bytes = attributes.constSizeBytes;
    resources.threads_per_block = launch.threads_per_block;
    resources.blocks_per_unit = launch.blocks_per_sm;
    resources.blocks = launch.blocks;
    resources.occupancy = (double) launch.blocks_per_sm * launch.threads_per_block / max_threads_per_sm;
    return resources;
}

#endif

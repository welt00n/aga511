#ifndef GPU_DEVICE_CUH
#define GPU_DEVICE_CUH

#include <cuda_runtime.h>

#include "gpu/gpu_check.cuh"
#include "run/run.cuh"

cudaDeviceProp gpu_properties(void);
int gpu_attribute(cudaDeviceAttr attribute);
void describe_gpu(ProcessorInfo *info);

#endif

#ifndef GPU_CHECK_CUH
#define GPU_CHECK_CUH

#include <stdio.h>
#include <stdlib.h>
#include <cuda_runtime.h>

static inline void check(cudaError_t error, const char *what) {
    if (error != cudaSuccess) {
        fprintf(stderr, "CUDA error while %s: %s\n", what, cudaGetErrorString(error));
        exit(1);
    }
}

#endif

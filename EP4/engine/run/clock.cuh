#ifndef CLOCK_CUH
#define CLOCK_CUH

#include <time.h>

static inline double now_in_seconds(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec + t.tv_nsec / 1e9;
}

#endif

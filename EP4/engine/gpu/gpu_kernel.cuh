#ifndef GPU_KERNEL_CUH
#define GPU_KERNEL_CUH

#include "physics/photon.cuh"
#include "gpu/gpu_image.cuh"
#include "random/gpu_rng.cuh"
#include "gpu/gpu_sms.cuh"
#include "gpu/gpu_sections.cuh"
#include "run/run.cuh"

typedef struct {
    unsigned long long seed;
    long long photons;
    long long chunk_size;
    long long first_chunk;
    long long last_chunk;
} PhotonWork;

typedef struct {
    unsigned long long next_chunk;
    unsigned long long simulated;
    unsigned long long blocked_by_spots;
    unsigned long long missed_observers;
    unsigned long long recorded;
} GpuCounters;

typedef struct {
    PhotonCounts tallies;
    unsigned long long chunks;
    KernelLaps laps;
} ThreadWork;

#ifdef STAR_SCENE_IN_GLOBAL
__device__ Scene gpu_scene;
static const char *SCENE_MEMORY = "global";
#else
__constant__ Scene gpu_scene;
static const char *SCENE_MEMORY = "constant";
#endif

__device__ long long smaller(long long a, long long b) {
    return a < b ? a : b;
}

__device__ long long take_next_chunk(const PhotonWork work, GpuCounters *counters) {
    return work.first_chunk + (long long) atomicAdd(&counters->next_chunk, 1ULL);
}

__device__ void tally_photon(long long pixel, PixelCount *image, PhotonCounts *tallies) {
    if (pixel == PHOTON_BLOCKED_BY_SPOT) {
        tallies->blocked_by_spots++;
    } else if (pixel == PHOTON_MISSES_OBSERVERS) {
        tallies->missed_observers++;
    } else {
        tallies->recorded++;
        if (image != NULL) {
            count_photon_atomic(image, (unsigned long long) pixel);
        }
    }
}

__device__ void trace_chunk(long long chunk, const PhotonWork work, PixelCount *image, ThreadWork *done) {
    GpuRng rng;
    curand_init(work.seed, (unsigned long long) chunk, 0, &rng);
    done->laps.lap(SECTION_CHUNK);
    long long first_photon = chunk * work.chunk_size;
    long long end_photon = smaller(first_photon + work.chunk_size, work.photons);
    for (long long photon = first_photon; photon < end_photon; photon++) {
        long long pixel = trace_photon(&gpu_scene, &rng, &done->laps);
        tally_photon(pixel, image, &done->tallies);
        done->laps.lap(SECTION_RECORD);
    }
    done->tallies.simulated += end_photon - first_photon;
}

__device__ ThreadWork take_chunks_until_none_left(const PhotonWork work, PixelCount *image, GpuCounters *counters) {
    ThreadWork done = {};
    done.laps.start();
    long long chunk = take_next_chunk(work, counters);
    while (chunk < work.last_chunk) {
        trace_chunk(chunk, work, image, &done);
        done.chunks++;
        chunk = take_next_chunk(work, counters);
    }
    return done;
}

__device__ void add_tallies(GpuCounters *counters, PhotonCounts tallies) {
    atomicAdd(&counters->simulated, (unsigned long long) tallies.simulated);
    atomicAdd(&counters->blocked_by_spots, (unsigned long long) tallies.blocked_by_spots);
    atomicAdd(&counters->missed_observers, (unsigned long long) tallies.missed_observers);
    atomicAdd(&counters->recorded, (unsigned long long) tallies.recorded);
}

__global__ void trace_photons(const PhotonWork work, PixelCount *image, GpuCounters *counters, SmWork *sm_work,
                              unsigned long long *section_cycles) {
    long long started_at = clock64();
    unsigned int sm = sm_id();
    if (!is_allowed(sm, sm_work)) {
        return;
    }
    ThreadWork done = take_chunks_until_none_left(work, image, counters);
    add_tallies(counters, done.tallies);
    add_sm_work(sm_work, sm, done.chunks, (unsigned long long) done.tallies.simulated,
                (unsigned long long) done.tallies.recorded, (unsigned long long) (clock64() - started_at));
    done.laps.add_to(section_cycles);
}

#endif

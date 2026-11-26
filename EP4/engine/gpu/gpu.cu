#include <stdio.h>
#include <stdlib.h>

#include "processor.cuh"
#include "gpu/gpu_kernel.cuh"
#include "gpu/gpu_launch.cuh"

struct Processor {
    const Options *options;
    bool record;
    GpuImage image;
    PixelCount *host_counts;
    GpuCounters *counters;
    SmWork *sm_work;
    unsigned long long *section_cycles;
    Launch launch;
};

static PhotonWork photon_work(const Options *options) {
    PhotonWork work = {options->star.seed, options->star.photons, options->chunk_size,
                       options->first_chunk, options->last_chunk};
    return work;
}

static PhotonCounts read_counters(const GpuCounters *gpu_counters) {
    GpuCounters counters;
    check(cudaMemcpy(&counters, gpu_counters, sizeof(counters), cudaMemcpyDeviceToHost), "reading the counters");
    PhotonCounts counts = {(long long) counters.simulated, (long long) counters.blocked_by_spots,
                           (long long) counters.missed_observers, (long long) counters.recorded};
    return counts;
}

void describe_processor(const Options *options, ProcessorInfo *info) {
    describe_gpu(info);
    info->compute_units = resolve_sm_count(options->sms);
    info->kernel = describe_kernel(trace_photons, choose_launch(trace_photons), info->hardware.max_threads_per_unit);
}

Processor *open_processor(const Options *options) {
    Processor *processor = (Processor *) calloc(1, sizeof(Processor));
    processor->options = options;
    processor->record = options->record;
    if (processor->record) {
        size_t pixels = pixels_per_observer(&options->star);
        allocate_gpu_image(&processor->image, pixels, options->observers_per_pass);
        zero_gpu_image(&processor->image, options->observers_per_pass);
        check(cudaMallocHost(&processor->host_counts, pixels * sizeof(PixelCount)), "allocating the host buffer");
    }
    check(cudaMalloc(&processor->counters, sizeof(GpuCounters)), "allocating the counters");
    processor->launch = choose_launch(trace_photons);
    processor->sm_work = create_sm_work(resolve_sm_count(options->sms), processor->launch.blocks,
                                        processor->launch.threads_per_block);
    if (SECTION_TIMERS) {
        check(cudaMalloc(&processor->section_cycles, SECTIONS * sizeof(unsigned long long)), "allocating the timers");
    }
    return processor;
}

void load_pass(Processor *processor, const Scene *scene) {
    check(cudaMemcpyToSymbol(gpu_scene, scene, sizeof(Scene)), "copying the scene to the GPU");
}

void zero_pass_image(Processor *processor, unsigned int observers) {
    if (processor->record) {
        zero_gpu_image(&processor->image, observers);
    }
}

PhotonCounts trace_pass(Processor *processor, const Run *run, Progress *progress) {
    PhotonWork work = photon_work(run->options);
    PixelCount *image = processor->record ? processor->image.counts : NULL;
    void *arguments[] = {&work, &image, &processor->counters, &processor->sm_work, &processor->section_cycles};
    check(cudaMemset(processor->counters, 0, sizeof(GpuCounters)), "resetting the counters");
    reset_sm_work(processor->sm_work);
    if (SECTION_TIMERS) {
        check(cudaMemset(processor->section_cycles, 0, SECTIONS * sizeof(unsigned long long)), "resetting the timers");
    }
    double kernel_time = run_kernel((const void *) trace_photons, processor->launch, arguments);
    printf("KERNEL PASS=%u KERNEL_TIME=%.6f SCENE_MEMORY=%s SECTION_TIMERS=%d\n", progress->pass, kernel_time,
           SCENE_MEMORY, SECTION_TIMERS ? 1 : 0);
    print_sm_work(processor->sm_work, progress->pass);
    if (SECTION_TIMERS) {
        print_sections(processor->section_cycles, progress->pass);
    }
    return read_counters(processor->counters);
}

const PixelCount *observer_on_host(Processor *processor, unsigned int slot) {
    copy_observer_to_host(&processor->image, slot, processor->host_counts);
    return processor->host_counts;
}

size_t processor_image_bytes(const Processor *processor) {
    return processor->record ? gpu_image_bytes(&processor->image) : 0;
}

void close_processor(Processor *processor) {
    if (processor->record) {
        free_gpu_image(&processor->image);
        cudaFreeHost(processor->host_counts);
    }
    cudaFree(processor->counters);
    cudaFree(processor->section_cycles);
    free_sm_work(processor->sm_work);
    free(processor);
}

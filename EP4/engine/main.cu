#include <stdio.h>
#include <errno.h>
#include <sys/stat.h>

#include "physics/scene.cuh"
#include "physics/observers.cuh"
#include "processor.cuh"
#include "random/rng_test.cuh"
#include "run/clock.cuh"
#include "run/options.cuh"
#include "run/pass.cuh"
#include "run/report.cuh"
#include "run/run.cuh"
#include "run/work.cuh"

static Scene scene;
static ObserverList observers;
static ProcessorInfo processor_info;

static int prepare_output_dir(const char *folder) {
    if (mkdir(folder, 0755) != 0 && errno != EEXIST) {
        perror("Could not create the output folder");
        return -1;
    }
    return 0;
}

static void add_pass(PhotonCounts *counts, RunTimes *times, const PassResult *pass) {
    counts->simulated = pass->counts.simulated;
    counts->blocked_by_spots = pass->counts.blocked_by_spots;
    counts->recorded += pass->counts.recorded;
    counts->missed_observers = counts->simulated - counts->blocked_by_spots - counts->recorded;
    times->zero += pass->times.zero;
    times->photons += pass->times.photons;
    times->copy += pass->times.copy;
    times->save += pass->times.save;
}

int main(int argc, char *argv[]) {
    setvbuf(stdout, NULL, _IOLBF, 0);
    double started_at = now_in_seconds();
    Options options = load_options(argc, argv);
    if (options.test_rng) {
        return test_rng();
    }
    if (build_scene(&options.star, &scene) != 0 || locate_observers(&options.star, &observers) != 0) {
        return 1;
    }
    describe_processor(&options, &processor_info);
    fit_observers_per_pass(&options, processor_info.hardware.memory_for_image);
    Run run = {&options, &observers, pass_count(&options), started_at, &processor_info, ""};
    read_host_name(run.host);
    if (options.describe) {
        print_config(&run);
        return 0;
    }

    if (options.record && prepare_output_dir(options.output_dir) != 0) {
        return 1;
    }
    Processor *processor = open_processor(&options);
    if (processor == NULL) {
        return 1;
    }
    RunTimes times = {now_in_seconds() - started_at, 0, 0, 0, 0, 0};

    PhotonCounts counts = {0, 0, 0, 0};
    for (unsigned int index = 0; index < run.passes; index++) {
        Pass pass = make_pass(index, options.observers_per_pass, observers.count);
        PassResult result;
        if (run_pass(&run, &pass, processor, &scene, &result) != 0) {
            return 1;
        }
        add_pass(&counts, &times, &result);
    }

    size_t allocated_bytes = processor_image_bytes(processor);
    close_processor(processor);
    times.total = now_in_seconds() - started_at;
    print_summary(&run, &counts, &times, allocated_bytes);
    return 0;
}

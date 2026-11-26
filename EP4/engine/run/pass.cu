#include "run/pass.cuh"
#include "run/clock.cuh"
#include "run/observer_files.cuh"
#include "run/report.cuh"

static int save_pass_observers(const Run *run, const Pass *pass, Processor *processor, PassResult *result) {
    for (unsigned int slot = 0; slot < pass->observer_count; slot++) {
        const Observer *observer = &run->observers->observers[pass->first_observer + slot];
        double started_at = now_in_seconds();
        const PixelCount *counts = observer_on_host(processor, slot);
        ObserverResult saved = {0, 0, now_in_seconds() - started_at, 0};
        result->times.copy += saved.copy_time;
        if (save_observer_files(run, pass, observer, counts, result, &saved) != 0) {
            return -1;
        }
    }
    return 0;
}

int run_pass(const Run *run, const Pass *pass, Processor *processor, Scene *scene, PassResult *result) {
    assign_pass_observers(scene, run->observers, pass);
    load_pass(processor, scene);

    double phase_started_at = now_in_seconds();
    zero_pass_image(processor, pass->observer_count);
    result->times.zero = now_in_seconds() - phase_started_at;

    phase_started_at = now_in_seconds();
    Progress progress = {pass->number, 0, phase_started_at, phase_started_at};
    result->counts = trace_pass(processor, run, &progress);
    result->times.photons = now_in_seconds() - phase_started_at;

    result->times.copy = 0;
    phase_started_at = now_in_seconds();
    if (run->options->record && save_pass_observers(run, pass, processor, result) != 0) {
        return -1;
    }
    result->times.save = now_in_seconds() - phase_started_at - result->times.copy;
    print_pass(run, pass, result);
    return 0;
}

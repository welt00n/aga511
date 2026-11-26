#include <stdio.h>
#include <stdlib.h>
#include <math.h>

#include "run/work.cuh"
#include "run/image.cuh"

static unsigned int observers_within_budget(const Options *options) {
    double footprint = (double) pixels_per_observer(&options->star) * sizeof(PixelCount);
    unsigned int fitting = (unsigned int) fmin(options->star.observer_count, floor(options->memory_budget / footprint));
    if (fitting == 0) {
        fprintf(stderr, "One observer needs %.3g GB, more than the memory budget of %.3g GB.\n",
                footprint / 1e9, options->memory_budget / 1e9);
        exit(1);
    }
    return fitting;
}

static unsigned int balanced(unsigned int observers_per_pass, unsigned int observers) {
    unsigned int passes = (observers + observers_per_pass - 1) / observers_per_pass;
    return (observers + passes - 1) / passes;
}

static unsigned int largest_observers_per_pass(const Options *options) {
    unsigned int all = options->star.observer_count;
    if (!options->record) {
        return all;
    }
    if (options->memory_budget != NO_BUDGET) {
        return observers_within_budget(options);
    }
    if (options->observers_per_pass == ALL_OBSERVERS || options->observers_per_pass > all) {
        return all;
    }
    return options->observers_per_pass;
}

long long chunk_count(const Options *options) {
    return (options->star.photons + options->chunk_size - 1) / options->chunk_size;
}

unsigned int choose_observers_per_pass(const Options *options) {
    return balanced(largest_observers_per_pass(options), options->star.observer_count);
}

void fit_observers_per_pass(Options *options, size_t available_bytes) {
    if (!options->record || options->passes_chosen || available_bytes == 0) {
        return;
    }
    options->memory_budget = (double) available_bytes;
    options->observers_per_pass = balanced(observers_within_budget(options), options->star.observer_count);
}

unsigned int pass_count(const Options *options) {
    return (options->star.observer_count + options->observers_per_pass - 1) / options->observers_per_pass;
}

Pass make_pass(unsigned int index, unsigned int observers_per_pass, unsigned int observer_count) {
    Pass pass;
    pass.number = index + 1;
    pass.first_observer = index * observers_per_pass;
    unsigned int remaining = observer_count - pass.first_observer;
    pass.observer_count = remaining < observers_per_pass ? remaining : observers_per_pass;
    return pass;
}

void assign_pass_observers(Scene *scene, const ObserverList *list, const Pass *pass) {
    clear_observer_slots(scene);
    for (unsigned int slot = 0; slot < pass->observer_count; slot++) {
        const Observer *observer = &list->observers[pass->first_observer + slot];
        scene->slot_of_imu[observer->mu_bin] = (int) slot;
    }
}

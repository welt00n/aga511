#ifndef WORK_CUH
#define WORK_CUH

#include <stddef.h>

#include "run/options.cuh"
#include "physics/observers.cuh"

typedef struct {
    unsigned int number;
    unsigned int first_observer;
    unsigned int observer_count;
} Pass;

long long chunk_count(const Options *options);
unsigned int choose_observers_per_pass(const Options *options);
void fit_observers_per_pass(Options *options, size_t available_bytes);
unsigned int pass_count(const Options *options);
Pass make_pass(unsigned int index, unsigned int observers_per_pass, unsigned int observer_count);
void assign_pass_observers(Scene *scene, const ObserverList *list, const Pass *pass);

#endif

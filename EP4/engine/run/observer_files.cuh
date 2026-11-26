#ifndef OBSERVER_FILES_CUH
#define OBSERVER_FILES_CUH

#include "run/run.cuh"
#include "run/work.cuh"
#include "run/image.cuh"

int save_observer_files(const Run *run, const Pass *pass, const Observer *observer, const PixelCount *counts,
                        const PassResult *pass_result, ObserverResult *saved);

#endif

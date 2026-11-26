#ifndef PASS_CUH
#define PASS_CUH

#include "processor.cuh"
#include "run/run.cuh"
#include "run/work.cuh"

int run_pass(const Run *run, const Pass *pass, Processor *processor, Scene *scene, PassResult *result);

#endif

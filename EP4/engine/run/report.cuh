#ifndef REPORT_CUH
#define REPORT_CUH

#include <stdio.h>

#include "run/run.cuh"
#include "run/work.cuh"

void report_progress_if_due(const Run *run, Progress *progress);
void print_config(const Run *run);
void print_pass(const Run *run, const Pass *pass, const PassResult *result);
void print_summary(const Run *run, const PhotonCounts *counts, const RunTimes *times, size_t image_bytes);
void write_processor(FILE *file, const ProcessorInfo *processor, const char *separator);

#endif

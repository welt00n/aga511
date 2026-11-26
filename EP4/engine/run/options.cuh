#ifndef OPTIONS_CUH
#define OPTIONS_CUH

#include <stddef.h>

#include "physics/scene.cuh"

#define ALL_SMS 0
#define ALL_OBSERVERS 0
#define NO_BUDGET 0

typedef struct {
    StarConfig star;
    long long chunk_size;
    long long first_chunk;
    long long last_chunk;
    unsigned int observers_per_pass;
    double memory_budget;
    bool passes_chosen;
    unsigned int sms;
    bool record;
    const char *output_dir;
    const char *fingerprint;
    const char *code_hash;
    bool describe;
    bool test_rng;
} Options;

Options load_options(int argc, char *argv[]);

#endif

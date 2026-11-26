#include <stdio.h>
#include <time.h>

#include "run/observer_files.cuh"
#include "run/clock.cuh"
#include "run/files.cuh"
#include "run/report.cuh"
#include "physics/real.cuh"

#define TIMESTAMP_LENGTH 32

static int save_counts(const PixelCount *counts, size_t pixels, const char *path) {
    char partial_path[PARTIAL_PATH_LENGTH];
    partial_path_of(path, partial_path);
    FILE *file = fopen(partial_path, "wb");
    if (file == NULL) {
        perror("Could not open the image file");
        return -1;
    }
    size_t written = fwrite(counts, sizeof(PixelCount), pixels, file);
    int closed = close_on_disk(file);
    if (written != pixels || closed != 0) {
        fprintf(stderr, "Could not write the whole image to %s.\n", partial_path);
        return -1;
    }
    return move_into_place(partial_path, path);
}

static void format_utc_now(char *text) {
    time_t now = time(NULL);
    struct tm utc;
    gmtime_r(&now, &utc);
    strftime(text, TIMESTAMP_LENGTH, "%Y-%m-%dT%H:%M:%SZ", &utc);
}

static void write_record_lines(FILE *file, const Run *run, const Pass *pass, const Observer *observer,
                               const PassResult *pass_result, const ObserverResult *result) {
    const Options *options = run->options;
    const StarConfig *star = &options->star;
    char finished[TIMESTAMP_LENGTH];
    format_utc_now(finished);
    fprintf(file, "FINGERPRINT=%s\nCODE_HASH=%s\n", options->fingerprint, options->code_hash);
    fprintf(file, "IMAGE=%s.bin\nOBSERVER=%u\nMU_BIN=%u\nINCLINATION_REQUESTED=%.10g\nINCLINATION_BIN_CENTER=%.10g\n",
            observer->file_stem, observer->index, observer->mu_bin,
            observer->requested_inclination, observer->bin_center_inclination);
    write_processor(file, run->processor, "\n");
    fprintf(file, "HOST=%s\nPRECISION=%d\n", run->host, PRECISION_BITS);
    fprintf(file, "N=%lld\nSEED=%llu\nA=%g\nSPOTS=%u\nUMBRA_RADIUS=%g\nPENUMBRA_RADIUS=%g\n",
            star->photons, star->seed, star->limb_darkening, star->spots, star->umbra_radius, star->penumbra_radius);
    fprintf(file, "SIZE=%u\nFRAMES=%u\nNMU=%u\n", star->size, star->nphi, star->nmu);
    fprintf(file, "CHUNK_SIZE=%lld\nFIRST_CHUNK=%lld\nLAST_CHUNK=%lld\n",
            options->chunk_size, options->first_chunk, options->last_chunk);
    fprintf(file, "PASS=%u\nPASSES=%u\nPASS_OBSERVERS=%u\n", pass->number, run->passes, pass->observer_count);
    fprintf(file, "PHOTONS=%lld\nBLOCKED=%lld\nRECORDED=%llu\nIMAGE_BYTES=%zu\n",
            pass_result->counts.simulated, pass_result->counts.blocked_by_spots, result->recorded, result->bytes);
    fprintf(file, "PHOTONS_TIME=%.6f\nCOPY_TIME=%.6f\nSAVE_TIME=%.6f\nFINISHED=%s\n",
            pass_result->times.photons, result->copy_time, result->save_time, finished);
}

static int write_observer_record(const Run *run, const Pass *pass, const Observer *observer,
                                 const PassResult *pass_result, const ObserverResult *result) {
    char path[PATH_LENGTH], partial_path[PARTIAL_PATH_LENGTH];
    observer_path(run->options->output_dir, observer, ".record", path);
    partial_path_of(path, partial_path);
    FILE *file = fopen(partial_path, "w");
    if (file == NULL) {
        perror("Could not open the record file");
        return -1;
    }
    write_record_lines(file, run, pass, observer, pass_result, result);
    if (close_on_disk(file) != 0) {
        fprintf(stderr, "Could not write the record %s.\n", partial_path);
        return -1;
    }
    return move_into_place(partial_path, path);
}

int save_observer_files(const Run *run, const Pass *pass, const Observer *observer, const PixelCount *counts,
                        const PassResult *pass_result, ObserverResult *saved) {
    size_t pixels = pixels_per_observer(&run->options->star);
    char path[PATH_LENGTH];
    observer_path(run->options->output_dir, observer, ".bin", path);
    double started_at = now_in_seconds();
    if (save_counts(counts, pixels, path) != 0) {
        return -1;
    }
    saved->recorded = photons_in(counts, pixels);
    saved->bytes = pixels * sizeof(PixelCount);
    saved->save_time = now_in_seconds() - started_at;
    return write_observer_record(run, pass, observer, pass_result, saved);
}

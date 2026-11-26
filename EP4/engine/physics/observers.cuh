#ifndef OBSERVERS_CUH
#define OBSERVERS_CUH

#include "physics/scene.cuh"

#define FILE_STEM_LENGTH 64

typedef struct {
    unsigned int index;
    double requested_inclination;
    double bin_center_inclination;
    unsigned int mu_bin;
    char file_stem[FILE_STEM_LENGTH];
} Observer;

typedef struct {
    unsigned int count;
    Observer observers[MAX_OBSERVERS];
} ObserverList;

int locate_observers(const StarConfig *config, ObserverList *list);
void observer_path(const char *folder, const Observer *observer, const char *extension, char *path);

#endif

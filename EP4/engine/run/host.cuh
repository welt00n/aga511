#ifndef HOST_CUH
#define HOST_CUH

#include <stdio.h>
#include <unistd.h>

#define HOST_NAME_LENGTH 256

static inline void replace_spaces_with_underscores(char *text) {
    for (char *c = text; *c; c++) {
        if (*c == ' ') {
            *c = '_';
        }
    }
}

static inline void read_host_name(char *host) {
    if (gethostname(host, HOST_NAME_LENGTH) != 0) {
        snprintf(host, HOST_NAME_LENGTH, "unknown");
    }
    host[HOST_NAME_LENGTH - 1] = '\0';
}

#endif

#include <stdio.h>
#include <string.h>
#include <unistd.h>

#include "cpu/cpu_device.cuh"

#define CPU_INFO_LINE_LENGTH 512

static void read_cpu_name(char *name) {
    snprintf(name, PROCESSOR_NAME_LENGTH, "unknown");
    FILE *file = fopen("/proc/cpuinfo", "r");
    if (file == NULL) {
        return;
    }
    char line[CPU_INFO_LINE_LENGTH];
    while (fgets(line, sizeof(line), file) != NULL) {
        char *colon = strchr(line, ':');
        if (strncmp(line, "model name", 10) == 0 && colon != NULL) {
            snprintf(name, PROCESSOR_NAME_LENGTH, "%s", colon + 2);
            name[strcspn(name, "\n")] = '\0';
            break;
        }
    }
    fclose(file);
    replace_spaces_with_underscores(name);
}

static ProcessorHardware describe_cpu_hardware(void) {
    ProcessorHardware hardware;
    memset(&hardware, 0, sizeof(hardware));
    size_t page = (size_t) sysconf(_SC_PAGESIZE);
    hardware.memory_total = (size_t) sysconf(_SC_PHYS_PAGES) * page;
    hardware.memory_free = (size_t) sysconf(_SC_AVPHYS_PAGES) * page;
    hardware.max_threads_per_unit = 1;
    return hardware;
}

void describe_cpu(ProcessorInfo *info) {
    memset(info, 0, sizeof(*info));
    info->kind = "CPU";
    read_cpu_name(info->name);
    snprintf(info->compute_capability, COMPUTE_CAPABILITY_LENGTH, "none");
    info->compute_units = 1;
    info->compute_units_total = (unsigned int) sysconf(_SC_NPROCESSORS_ONLN);
    info->unit = "core";
    info->hardware = describe_cpu_hardware();
}

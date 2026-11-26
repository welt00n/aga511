from lab import (analysis_costs, analysis_kernel, analysis_occupancy, analysis_scaling, analysis_speed,
                 analysis_validation)


PARTS = ("validation", "speed", "kernel", "occupancy", "scaling", "costs")
ANALYSE = {"costs": analysis_costs.analyse_costs, "validation": analysis_validation.analyse_validation,
           "kernel": analysis_kernel.analyse_kernel, "occupancy": analysis_occupancy.analyse_occupancy,
           "speed": analysis_speed.analyse_speed, "scaling": analysis_scaling.analyse_scaling}

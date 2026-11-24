# Measure: pituna-all

2026-11-23T16:18:11 · NVIDIA A30 (cc 8.0, 56 SMs) · code `72b86b63cbf7` · passed

**GPU 4.8e+09/s FP64 (48.7× one SM), 8.6e+09/s FP32 (54.9× one SM); strong FP64 48.7× on 56 SMs; FP64 fastest at 72 registers (occupancy 0.44); validation passed**

`python main.py measure --repeats 3 --yes`

## What was asked

| option | value |
|---|---|
| parts | ['validation', 'speed', 'kernel', 'occupancy', 'scaling', 'costs'] |
| seconds | 5.0 |
| repeats | 3 |
| targets | ['80'] |
| allow_invalid | False |
| photons | {'gpu64': 3000000000, 'gpu32': 50000000000} |
| star | {'size': 1024, 'frames': 300} |

## Results

**The report:** [report.pdf](report.pdf) and [report.ipynb](report.ipynb) (the same, with the code that reads the data).

- `validation`: [`parts/validation.json`](parts/validation.json)
- `speed`: [`parts/speed.json`](parts/speed.json)
- `kernel`: [`parts/kernel.json`](parts/kernel.json)
- `occupancy`: [`parts/occupancy.json`](parts/occupancy.json)
- `scaling`: [`parts/scaling.json`](parts/scaling.json)
- `costs`: [`parts/costs.json`](parts/costs.json)

## Figures

![amdahl_ceiling_fp32.png](figures/amdahl_ceiling_fp32.png)
![amdahl_ceiling_fp64.png](figures/amdahl_ceiling_fp64.png)
![costs_compute.png](figures/costs_compute.png)
![costs_large_n.png](figures/costs_large_n.png)
![costs_memory.png](figures/costs_memory.png)
![phases_fp32.png](figures/phases_fp32.png)
![phases_fp64.png](figures/phases_fp64.png)
![problem_size.png](figures/problem_size.png)
![registers_and_occupancy.png](figures/registers_and_occupancy.png)
![speed.png](figures/speed.png)
![strong_fp32.png](figures/strong_fp32.png)
![strong_fp64.png](figures/strong_fp64.png)
![strong_vs_weak_fp32.png](figures/strong_vs_weak_fp32.png)
![strong_vs_weak_fp64.png](figures/strong_vs_weak_fp64.png)
![weak_fp32.png](figures/weak_fp32.png)
![weak_fp64.png](figures/weak_fp64.png)

## Files

- [`figures/`](figures/)
- [`machine.json`](machine.json)
- [`parts/`](parts/)
- [`plan.json`](plan.json)
- [`points/`](points/)
- [`progress.log`](progress.log)
- [`report.ipynb`](report.ipynb)
- [`report.pdf`](report.pdf)
- [`run.json`](run.json)
- [`validation/`](validation/)

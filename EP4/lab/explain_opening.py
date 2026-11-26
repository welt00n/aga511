from lab.report import code, markdown

from lab import explain_basics, minimum_n


def opening(record, machine, valid):
    gpu = machine["gpu"] or {}
    banner = "" if valid else ("\n\n> **NOT A VALID MEASUREMENT.** Some runs were below the minimum N (see *What makes "
                               "a valid run*). The tables are kept for testing the report, not for conclusions.")
    minimum_rows = "\n".join(
        f"| {value['binary']} | {value['sms']} | {value['minimum']:.2e} | {value['by_time']:.2e} | "
        f"{value['by_work']:.2e} | {value['resident_threads']} | {record['asked']['photons'][value['binary']]:.2e} |"
        for value in machine["minimums"])
    return [markdown(f"""
# EP4 measurement: {gpu.get('NAME', record['host'])}

{record['started'].replace('T', ' ')} · host `{record['host']}` · engine code `{record['code_hash']}` ·
`{' '.join(record['command'])}`{banner}

**What this is.** The raw results of one `measure` run: every engine run it made is a file in `points/`, every
analysis a file in `parts/`, every figure in `figures/`. The tables below are read from those files when the notebook
runs, so re-running it rebuilds them; the sentences that interpret them were written from the same numbers.

**The star measured:** {explain_basics.measured_star(record)}. Every run in this report traces it, records it and saves it: the
serial part of each run (zeroing, copying back and saving the image) is that of a real high-resolution picture.
"""), markdown(f"""
## The machine

| | |
|---|---|
| GPU | {gpu.get('NAME', '—')}, compute capability {explain_basics.capability(gpu.get('COMPUTE_CAPABILITY', '—'))}, {gpu.get('SMS', '—')} SMs |
| per SM | {gpu.get('REGISTERS_PER_SM', '—')} registers, {gpu.get('MAX_THREADS_PER_SM', '—')} threads, {gpu.get('MAX_BLOCKS_PER_SM', '—')} blocks |
| CPU (correctness only) | {machine.get('cpu', '—')}: the sequential engine the GPU's images are checked against; its speed is not compared |
| software | {machine.get('nvcc', '—')}; driver {machine.get('driver', '—')} |
"""), markdown(f"""
## What makes a valid run

{minimum_n.MINIMUM_RULE}

| binary | SMs | minimum N | by time (1 s) | by work (32 chunks per thread) | resident threads | N used here |
|---|---|---|---|---|---|---|
{minimum_rows}

On one SM the work rule asks for far less (one SM's threads), and the same N simply runs longer. **Every timed run is
above the minimum**: `measure` refuses to run otherwise. The only runs at a smaller N are the validation checks
against the sequential CPU (N = 10⁸): they compare images, not times, and the CPU side alone would need about an hour at 10¹⁰.
""")]

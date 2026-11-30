# Apêndices {-}

## A. Os comandos {-}

O laboratório (`EP4/main.py`) tem seis comandos. Todos conferem o ambiente e preveem o tempo, a memória e o disco antes de rodar, e perguntam antes de começar (`--yes` não pergunta; `--plan` só prevê).

| comando | o que faz |
|---|---------|
| `test` | compila os quatro binários e roda as conferências: o gerador, a divisão, a GPU = a CPU (cerca de um minuto) |
| `make` | imagens e vídeos da estrela; $N$ pela SNR desejada na borda (`--snr`, padrão 10) ou dado (`-n`) |
| `measure` | as seis partes de uma medição (`--parts`), com o relatório em caderno e PDF |
| `compare` | duas ou mais medições lado a lado |
| `runs` | todas as execuções, da mais nova para a mais velha |
| `build` | compila os binários (`--arch 80` para a A30) |

As opções da estrela, em `make`: `--size` (pixels por lado, até 2048), `--frames` (quadros da rotação, padrão 300), `--observers` (as inclinações, em radianos), `--processor` (`gpu` ou `cpu`), `--precision` (32 ou 64), `--ladder` (a escada de $N$, por exemplo `1e9:1e13`) e, avançadas, `--seed`, `--limb`, `--spots`, `--chunk-size`, `--nmu`, `--sms` e `--observers-per-pass`. As de `measure`: `--parts`, `--seconds` (os segundos de fótons por execução, que dão o $N$), `--repeats`, `--size` e `--frames`.

O motor também roda sozinho: `engine/build/star_gpu32 --help` lista as suas opções, entre elas `--first-chunk` e `--last-chunk` (um intervalo de pedaços), `--memory-budget` (o limite de memória que decide os passes), `--describe` (a configuração derivada, sem rodar) e `--test-rng` (as conferências do gerador).

## B. O mapa do código {-}

O motor tem 44 arquivos, cada um com uma tarefa. A explicação de cada um, e de cada módulo do laboratório, está em `docs/code_guide.md`.

| arquivo | a tarefa |
|-------|--------|
| `main.cu` | uma execução: as opções, a estrela, os observadores, o processador, os passes, o resumo |
| `processor.cuh` | a interface que a CPU e a GPU implementam |
| `physics/real.cuh` | o tipo `real` (FP64 ou FP32), as funções matemáticas, $\sqrt{(1-z)(1+z)}$ |
| `physics/geometry.cuh` | vetores e distâncias |
| `physics/scene.cu(h)` | a estrela: as manchas, o peso do limbo, as cordas, a tabela das latitudes |
| `physics/photon.cuh` | o fóton: a superfície, o limbo, a direção, as manchas, a caixa, o pixel, `trace_photon` |
| `physics/observers.cu(h)` | as inclinações pedidas, as suas caixas e os nomes dos arquivos |
| `random/rng.cuh` | o Philox-4×32-10 na CPU |
| `random/gpu_rng.cuh` | o Philox da cuRAND na GPU |
| `random/rng_test.cu(h)`, `gpu_rng_test.cu` | as respostas do Random123; a cuRAND contra a CPU |
| `run/options.cu(h)` | a linha de comando |
| `run/work.cu(h)` | os pedaços e os passes |
| `run/pass.cu(h)` | um passe, com as suas quatro fases cronometradas |
| `run/image.cu(h)` | a imagem na memória principal |
| `run/observer_files.cu(h)` | os arquivos `.bin` e `.record` |
| `run/files.cuh` | escrever um arquivo inteiro ou nenhum |
| `run/report.cu(h)` | a saída de texto do motor |
| `run/run.cuh`, `clock.cuh`, `host.cuh` | os tipos de uma execução, o relógio, o nome da máquina |
| `cpu/cpu.cu`, `cpu_device.cu(h)` | o processador sequencial; a descrição da CPU |
| `gpu/gpu.cu` | o processador da GPU |
| `gpu/gpu_kernel.cuh` | o kernel: a fila, o pedaço, os atômicos; a estrela na memória constante |
| `gpu/gpu_launch.cuh` | a escolha do bloco pela API de ocupação; o lançamento cronometrado |
| `gpu/gpu_image.cu(h)` | a imagem na GPU; o atômico por fóton; a cópia de volta |
| `gpu/gpu_sms.cu(h)` | a máscara de SMs e o trabalho por SM |
| `gpu/gpu_device.cu(h)` | a descrição da GPU e a memória livre |
| `gpu/gpu_sections.cuh`, `gpu_check.cuh` | os cronômetros por etapa; a conferência de erros da CUDA |

O laboratório tem 67 módulos em `EP4/lab/`, um por tarefa: construir o motor (`build`, `engine`), planejar e prever (`plan`, `minimum_n`, `prediction`, `part_plans`), conferir (`checks`, `check_images`, `independent_images`), analisar cada parte (`analysis_validation`, `analysis_speed`, `analysis_kernel`, `analysis_occupancy`, `analysis_scaling`, `analysis_costs`), a escala (`scaling`, `scaling_laws`, `scaling_figures`), o dispositivo e o kernel compilado (`device`, `occupancy`, `compiled_kernel`, `instruction_mix`), os relatórios (`report`, os `explain_*`), as comparações (`comparison`, `comparison_data`, `comparison_figures`), as imagens e os vídeos (`frames`, `mp4`, `videos`, `video_around`), a SNR e os custos (`snr`, `blur`, `budget`), e os comandos (`testing`, `make`, `ladder`, `measurement`, `menu`).

## C. Os scripts de pesquisa {-}

Cada investigação que não é um produto do laboratório virou um script em `EP4/research/`, que imprime o que mediu e grava a saída em `research/results/`. O registro completo, com a pergunta, o método, o resultado e o significado de cada um, está em `docs/research.md`.

| script | a pergunta |
|--------|--------|
| `chunk_streams.py` | os fluxos dos pedaços se sobrepõem ou dependem uns dos outros? (seção 3.5) |
| `philox_streams.py` | os pedaços são independentes a qualquer distância, e os números, aleatórios na ordem de um warp? (seção 3.5) |
| `sm_mask_same_image.py` | todo número de SMs dá a mesma imagem? (seção 3.8) |
| `spot_fractions.py` | as manchas bloqueiam exatamente a sua área? (seção 1.5) |
| `cpu_baseline.py` | quanto varia a velocidade de um núcleo da CPU, e por quê? (seção 2.7) |
| `nop_runs.py` | o que são os `NOP`s do kernel em FP64? (seção 4.4) |
| `register_sweep.py` | registradores, ocupação e velocidade, com limites de registradores (seção 4.6) |
| `register_cap_instructions.py` | por que limitar os registradores deixa o kernel mais lento: o código que sai |
| `a30_registers.py`, `front_end_registers.py`, `register_liveness.py` | quantos registradores o kernel usa na A30, por quê, e onde no código |
| `a30_prediction.py` | quão rápida a A30 deveria ser, antes de medi-la |
| `a30_save_noise.py` | por que a execução inteira na A30 escalou só 2,9 vezes (seção 4.9) |
| `clock_reasons.py` | por que o clock da GPU cai |
| `pass_order.py` | o segundo passe é mais lento? |
| `fp64_in_fp32_kernel.py` | por que o kernel em FP32 tem instruções de FP64? |
| `sm_limits.py` | o que um SM comporta: registradores, warps, blocos |
| `binning_costs.py` | quanto as caixas borram a imagem, e quanto custa a nitidez |
| `bit_for_bit_reference.py`, `refactor_*` | ferramentas: conferir que uma reorganização do código não mudou nenhum resultado |

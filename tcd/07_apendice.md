# Apêndices {-}

## A. Os comandos {-}

O laboratório (`EP4/main.py`) tem seis comandos (tabela 7). Todos verificam o ambiente e preveem o tempo, a memória e o disco antes de rodar, e perguntam antes de começar (`--yes` não pergunta; `--plan` só prevê).

| comando | o que faz |
|---|---------|
| `test` | compila os quatro binários e roda as verificações: o gerador, a divisão, a GPU = a CPU (cerca de um minuto) |
| `make` | imagens e vídeos da estrela; $N$ pela SNR desejada na borda (`--snr`, padrão 10) ou dado (`-n`) |
| `measure` | as seis partes de uma medição (`--parts`), com o relatório em caderno Jupyter e em PDF |
| `compare` | duas ou mais medições lado a lado |
| `runs` | todas as execuções, da mais nova para a mais velha |
| `build` | compila os binários (`--arch 80` para a A30) |

: Os comandos do laboratório.

As opções da estrela, em `make`: `--size` (pixels por lado, até 2048), `--frames` (quadros da rotação, padrão 300), `--observers` (as inclinações, em radianos), `--processor` (`gpu` ou `cpu`), `--precision` (32 ou 64), `--ladder` (a escada de $N$, por exemplo `1e9:1e13`) e, avançadas, `--seed`, `--limb`, `--spots`, `--chunk-size`, `--nmu`, `--sms` e `--observers-per-pass`. As de `measure`: `--parts`, `--seconds` (a duração da fase dos fótons em cada execução, que determina o $N$), `--repeats`, `--size` e `--frames`.

O motor também roda sozinho: `engine/build/star_gpu32 --help` lista as suas opções, entre elas `--first-chunk` e `--last-chunk` (um intervalo de pedaços), `--memory-budget` (o limite de memória que decide os passes), `--describe` (a configuração derivada, sem rodar) e `--test-rng` (as verificações do gerador).

## B. O mapa do código {-}

O motor tem 44 arquivos, cada um com uma tarefa (tabela 8). A explicação de cada um, e de cada módulo do laboratório, está em `docs/code_guide.md`.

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
| `gpu/gpu_sections.cuh`, `gpu_check.cuh` | os cronômetros por etapa; a verificação de erros da CUDA |

: Os arquivos do motor e as suas tarefas.

O laboratório tem 67 módulos em `EP4/lab/`, um por tarefa: construir o motor (`build`, `engine`), planejar e prever (`plan`, `minimum_n`, `prediction`, `part_plans`), verificar (`checks`, `check_images`, `independent_images`), analisar cada parte (`analysis_validation`, `analysis_speed`, `analysis_kernel`, `analysis_occupancy`, `analysis_scaling`, `analysis_costs`), a escala (`scaling`, `scaling_laws`, `scaling_figures`), o dispositivo e o kernel compilado (`device`, `occupancy`, `compiled_kernel`, `instruction_mix`), os relatórios (`report`, os `explain_*`), as comparações (`comparison`, `comparison_data`, `comparison_figures`), as imagens e os vídeos (`frames`, `mp4`, `videos`, `video_around`), a SNR e os custos (`snr`, `blur`, `budget`), e os comandos (`testing`, `make`, `ladder`, `measurement`, `menu`).

## C. Os scripts de pesquisa {-}

Cada investigação que não faz parte dos produtos do laboratório se tornou um script em `EP4/research/` (tabela 9), que imprime o que mediu e grava a saída em `research/results/`. O registro completo, com a pergunta, o método, o resultado e o significado de cada um, está em `docs/research.md`.

| script | a pergunta |
|--------|--------|
| `chunk_streams.py` | os fluxos dos pedaços se sobrepõem ou dependem uns dos outros? (seção 3.5) |
| `philox_streams.py` | os pedaços são independentes a qualquer distância, e os números, aleatórios na ordem de um warp? (seção 3.5) |
| `sm_mask_same_image.py` | todo número de SMs dá a mesma imagem? (seção 3.8) |
| `spot_fractions.py` | as manchas bloqueiam exatamente a fração prevista pela sua área? (seção 1.5) |
| `exposure_scale.py` | as imagens devem ter o branco no percentil de cada uma ou na exposição $N$? (seção 1.9) |
| `shrink_order.py` | para mostrar uma imagem menor, reduzir as contagens e depois colorir, ou o contrário? (seção 1.9) |
| `old_white_2048.py` | onde fica o branco nas imagens da figura 1, feitas antes da escala pela exposição? |
| `cpu_baseline.py` | quanto varia a velocidade de um núcleo da CPU, e por quê? (seção 2.7) |
| `nop_runs.py` | o que são os `NOP`s do kernel em FP64? (seção 4.4) |
| `register_sweep.py` | como a velocidade muda quando se limitam os registradores? (seção 4.6) |
| `register_cap_instructions.py` | por que limitar os registradores deixa o kernel mais lento? (o código que o compilador gera) |
| `a30_registers.py`, `front_end_registers.py`, `register_liveness.py` | quantos registradores o kernel usa na A30, por quê, e onde no código? |
| `a30_prediction.py` | quão rápida a A30 deveria ser, antes de medi-la? |
| `a30_save_noise.py` | por que a execução inteira na A30 escalou só 2,9 vezes? (seção 4.9) |
| `clock_reasons.py` | por que o clock da GPU cai? (seções 4.7 e 4.10) |
| `strong_large_n.py` | como é a escala forte em FP32 com $N = 10^{11}$, e o que faz o clock nos 36 SMs? (seção 4.10) |
| `pass_order.py` | o segundo passe é mais lento? |
| `fp64_in_fp32_kernel.py` | por que o kernel em FP32 tem instruções de FP64? |
| `sm_limits.py` | quantos registradores, warps e blocos um SM comporta? |
| `binning_costs.py` | quanto as caixas borram a imagem, e quanto custa a nitidez? |
| `bit_for_bit_reference.py`, `refactor_*` | ferramentas: verificar que uma reorganização do código não mudou nenhum resultado |

: Os scripts de pesquisa e as perguntas que respondem.

## D. O EP4 contra o EP2 {-}

O EP4 foi escrito do zero, então a primeira pergunta é se ele reproduz a física do EP2. Os dois programas usam geradores diferentes (o EP2, `rand()`; o EP4, o Philox), então os fótons são outros, e as imagens só podem concordar estatisticamente.

**O método.** Os dois simulam a mesma estrela sem manchas, porque cada programa sortearia as manchas com os seus próprios números e as estrelas seriam outras. Os observadores são os mesmos, as caixas da grade do EP2. Sem manchas, todos os quadros mostram a mesma estrela, então eles são somados para ter mais fótons por pixel. Para duas contagens de Poisson independentes $a$ e $b$ com a mesma média, $(a - b)^2/(a + b)$ vale em média 1. A soma sobre os pixels, nos pixels com $a + b \ge 20$, onde a aproximação vale, dá o $\chi^2$, e $\chi^2$ por grau de liberdade perto de 1 significa a mesma física.

**O resultado.** $\chi^2/\text{gl} = 1{,}0033$ em 10 350 pixels, a +0,24$\sigma$ de 1, com $10^7$ fótons, imagens de 200², 150 quadros e 4 observadores, o EP4 sequencial em FP64 (`EP4/research/ep2_comparison.py`). O EP4 reproduz o EP2 na superfície, no limbo, na direção, nos observadores e no pixel (figura 18). As manchas, que ficaram de fora desse teste, são verificadas pela fração de fótons bloqueados (seção 1.5).

![A comparação com o EP2. Da esquerda para a direita: as imagens do EP4 e do EP2 de um observador, somados os quadros; o resíduo $(a - b)/\sqrt{a + b}$ de cada pixel, em unidades de $\sigma$, sem estrutura no disco; e o histograma dos resíduos, sobre a normal padrão. Os picos do histograma vêm de as contagens serem inteiras e pequenas.](figures/ep2_comparison.png){width=100%}

## E. A escala fraca {-}

A lei de Amdahl fixa o problema e aumenta os SMs. A pergunta de Gustafson é a outra: se o problema cresce com os SMs, o tempo fica constante? A escala fraca (`parts/scaling.json`, as partes `weak-fp64` e `weak-fp32`) cresce $N$ com os SMs: $1{,}1 \times 10^8$ fótons por SM em FP64 no laptop. O tempo da fase dos fótons fica constante, de 5,94 s em 1 SM a 5,98 s em 36, eficiência 0,993. Em 36 SMs, a fase dos fótons faz 35,8 vezes o trabalho de 1 SM no mesmo tempo, a aceleração escalada de Gustafson (1988); a execução inteira, 19,0 vezes, porque salvar a imagem leva quase metade do tempo em todos os pontos. Em FP32, a eficiência da fase dos fótons é 0,939, e quase toda a perda está entre 24 e 36 SMs (de 4,29 para 4,50 s), onde a escala forte mostra o clock caindo no limite de potência (seção 4.7). Na A30, em FP64, a eficiência da fase dos fótons fica entre 0,99 e 1,06 de 1 a 56 SMs.

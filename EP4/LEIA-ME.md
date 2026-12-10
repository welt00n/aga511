# EP4: a estrela com manchas na GPU

O EP4 refaz a estrela do EP2 (a imagem, pelo método de Monte Carlo, de uma estrela com escurecimento de limbo e manchas, vista por observadores ao longo de uma rotação) com CUDA: o mesmo motor na CPU e na GPU, conferidos um contra o outro bit a bit, e medido nos SMs da GPU (as leis de Amdahl e de Gustafson).

**A explicação completa, em português, é o TCD** ([`../tcd/tcd.pdf`](../tcd/tcd.pdf)): o modelo físico, a implementação sequencial, a implementação em CUDA e todas as análises, cada número com o comando que o produz. O código, os comentários e a documentação técnica (`README.md`, `../docs/`) estão em inglês.

**Para rodar sem instalar nada:** o caderno [`colab.ipynb`](colab.ipynb) roda o EP4 numa GPU do Google Colab ([abrir no Colab](https://colab.research.google.com/github/welt00n/aga511/blob/main/EP4/colab.ipynb)): baixa o código, compila o motor, roda os testes de verificação (`main.py test`) e faz as imagens e os vídeos de uma estrela de 512², em poucos minutos.

## Para ler o código

O método está em seis arquivos do motor, cerca de 700 linhas, lidos nesta ordem:

| arquivo | linhas | o que faz | seções do TCD |
|---|--:|---|---|
| [`engine/physics/scene.cu`](engine/physics/scene.cu) | 91 | a estrela: o que se calcula uma única vez a partir dos parâmetros do enunciado (a mistura do escurecimento de limbo, as cordas das manchas, a probabilidade de escapar da penumbra) e as manchas, sorteadas sem se sobrepor | 1.3, 1.5 |
| [`engine/physics/photon.cuh`](engine/physics/photon.cuh) | 148 | um fóton, do início ao fim: o ponto na superfície, a direção de emissão, as manchas, o observador e o pixel; a mesma função roda na CPU e na GPU | 1.2 a 1.7, 2.2 |
| [`engine/random/rng.cuh`](engine/random/rng.cuh) | 136 | o gerador Philox na CPU, uma cópia do Philox do cuRAND, que a GPU usa: por isso a CPU sorteia exatamente os mesmos números que a GPU | 2.3, 2.4, 3.4 |
| [`engine/cpu/cpu.cu`](engine/cpu/cpu.cu) | 104 | a referência sequencial: os pedaços de fótons, um depois do outro, cada um com o seu fluxo de números | 2.1, 2.4 |
| [`engine/gpu/gpu_kernel.cuh`](engine/gpu/gpu_kernel.cuh) | 109 | o kernel: cada thread tira pedaços de uma fila (um `atomicAdd` num contador), traça os fótons de cada um e soma as suas contagens uma única vez, no fim | 3.2, 3.3 |
| [`engine/gpu/gpu.cu`](engine/gpu/gpu.cu) | 106 | o lado da CPU na versão GPU: a estrela na memória constante, a imagem na memória da GPU, o lançamento do kernel e a cópia de cada observador de volta | 3.6, 3.7 |

`cpu.cu` e `gpu.cu` implementam as mesmas funções (a interface [`engine/processor.cuh`](engine/processor.cuh)): lidos lado a lado, mostram o que muda da CPU para a GPU. [`engine/main.cu`](engine/main.cu) (82 linhas) junta as peças: lê as opções, monta a estrela e os observadores, roda os passes e imprime o resumo. O restante do motor sustenta esses seis arquivos (as opções, os passes, os arquivos de saída, os relógios, a máscara de SMs, os testes do gerador); o mapa completo, arquivo por arquivo, é o apêndice B do TCD.

O código tem poucos comentários: cada função leva o nome do passo que executa, e o TCD deduz as fórmulas e mostra os mesmos trechos de código (capítulos 1 a 3). Um guia do código em inglês, arquivo por arquivo, está em [`../docs/code_guide.md`](../docs/code_guide.md).

`main.py`, `lab/` (o laboratório em Python, que compila o motor, roda os experimentos, verifica e analisa) e `research/` (um script por investigação) produzem os números do TCD; não são necessários para entender o método. Cada número do TCD diz de qual comando ele sai (seção [Refazer um resultado do TCD](#refazer-um-resultado-do-tcd)).

## O que é preciso

- o CUDA Toolkit (`nvcc`) e uma GPU NVIDIA (sem GPU, `test` roda só a metade da CPU);
- o ambiente conda `aga511`, do arquivo [`environment.yml`](environment.yml) (só conda-forge): numpy, matplotlib, pillow, pandas, os pacotes de notebook, tectonic e pandoc para os relatórios em PDF, ffmpeg para os vídeos:
  ```
  conda env create -f environment.yml
  conda activate aga511
  ```

## Como rodar: uma entrada, quatro produtos

Na pasta `EP4/`:

```
python main.py                     um menu: pergunta, e mostra o comando equivalente
python main.py test                funciona aqui? (~1 min)
python main.py make --snr 10       as imagens e os vídeos da estrela (1024², 300 quadros), N escolhido pela SNR na borda
python main.py measure             todas as medições nesta máquina, com o relatório (~1,5 h no laptop)
python main.py compare A B         duas medições lado a lado (por exemplo, o laptop e a A30)
python main.py runs                todas as execuções, da mais nova para a mais velha
```

Cada produto confere o ambiente e prevê o tempo, a memória, os passes e o disco antes de rodar, e pergunta antes de começar (`--plan` só prevê; `--yes` não pergunta). Cada execução fica numa pasta em `runs/<produto>/<data>-<rótulo>/`, com o que foi pedido, a máquina, o compilador e o hash do código do motor (`run.json`), e a sua página (`summary.md`).

| produto | a pergunta | o que deixa na pasta |
|---|---|---|
| `test` | o motor funciona aqui? o gerador, a divisão do trabalho, os passes, a GPU = a CPU bit a bit, e fótons independentes (χ²) | `summary.md`: cada teste, o que ele prova, e se passou |
| `make` | as imagens (por padrão, 7 observadores do polo norte ao polo sul) | um vídeo e um quadro por observador, todos lado a lado, e em volta da estrela; a SNR da contagem medida e a prevista |
| `measure` | quão rápido, como escala, e por quê, com N válido | `report.pdf`, `parts/*.json`, `figures/` |
| `compare` | como duas máquinas diferem | `report.pdf` e os dados da comparação |

## Onde está cada coisa

| pasta | o que tem |
|---|---|
| `engine/` | o motor, em C++ e CUDA: a física (`physics/`), o gerador Philox (`random/`), a execução (`run/`), a CPU (`cpu/`) e a GPU (`gpu/`); o apêndice B do TCD tem o mapa, arquivo por arquivo |
| `lab/` | o laboratório, em Python: compila o motor, roda os experimentos, confere e analisa |
| `research/` | um script por investigação (por exemplo, `philox_streams.py`, `ep2_comparison.py`), cada um com o seu resultado em `research/results/`; o registro em [`../docs/research.md`](../docs/research.md) |
| `runs/` | cada execução: os testes, as imagens, as medições e as comparações citados no TCD |

## Refazer um resultado do TCD

Cada número do TCD diz de qual comando ou pasta ele sai. Por exemplo:

```
python main.py test                              # os seis níveis da validação (TCD 3.10), em ~1 min
python main.py make --size 2048 --snr 10 --observers 1.5708,1.0472,0.5236,0    # a imagem de 2048² (TCD 1.9, 4.11)
python main.py measure                           # a velocidade, a ocupação, a escala e os custos (TCD capítulo 4)
python research/ep2_comparison.py                # o EP4 contra o EP2 (TCD, apêndice D)
python research/philox_streams.py                # os fluxos do Philox (TCD 3.5)
```

As medições do TCD foram feitas no laptop (NVIDIA GeForce RTX 5070 Laptop, 36 SMs) e na A30 do IAG (56 SMs); as pastas estão em `runs/measure/`. Na A30, `setup_pituna.sh` prepara o ambiente numa máquina sem conda.

# EP4: a estrela com manchas na GPU

O EP4 refaz a estrela do EP2 (a imagem, pelo método de Monte Carlo, de uma estrela com escurecimento de limbo e manchas, vista por observadores ao longo de uma rotação) com CUDA: o mesmo motor na CPU e na GPU, conferidos um contra o outro bit a bit, e medido nos SMs da GPU (as leis de Amdahl e de Gustafson).

**A explicação completa, em português, é o TCD** ([`../tcd/tcd.pdf`](../tcd/tcd.pdf)): o modelo físico, a implementação sequencial, a implementação em CUDA e todas as análises, cada número com o comando que o produz. O código, os comentários e a documentação técnica (`README.md`, `../docs/`) estão em inglês.

**Para rodar sem instalar nada:** o caderno [`colab.ipynb`](colab.ipynb) roda o EP4 numa GPU do Google Colab ([abrir no Colab](https://colab.research.google.com/github/welt00n/aga511/blob/main/EP4/colab.ipynb)): baixa o código, compila o motor, roda as conferências (`main.py test`) e faz as imagens e os vídeos de uma estrela de 512², em poucos minutos.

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
| `make` | as imagens (por padrão, 7 observadores do polo norte ao polo sul) | um vídeo e um quadro por observador, todos lado a lado, e em volta da estrela; a SNR medida e a prevista |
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

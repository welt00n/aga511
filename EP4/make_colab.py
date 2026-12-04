"""Writes colab.ipynb: EP4 on Google Colab's GPU (clone, test, make, show). Text in Portuguese, code in English.
Run: python make_colab.py (it needs nbformat, in the aga511 environment). Tested by running the notebook on a fresh
copy of EP4's committed code: jupyter nbconvert --to notebook --execute colab.ipynb (with aga511/ beside it, so the
clone is skipped)."""
import os

import nbformat
from nbformat.v4 import new_code_cell, new_markdown_cell, new_notebook

md, code = new_markdown_cell, new_code_cell
cells = [
    md("# EP4: a estrela com manchas na GPU, no Google Colab\n\n"
       "Este caderno roda o EP4 numa GPU do Colab: baixa o código do GitHub, compila o motor (C++ e CUDA), "
       "confere que ele funciona e faz as imagens e os vídeos de uma estrela menor que a do TCD, em poucos minutos.\n\n"
       "**Antes de rodar:** *Ambiente de execução → Alterar o tipo de ambiente de execução → GPU* (por exemplo, a T4). "
       "Depois, *Ambiente de execução → Executar tudo*.\n\n"
       "A explicação completa, em português, é o TCD (`tcd/tcd.pdf` no repositório); a entrada do código é "
       "`EP4/LEIA-ME.md`."),
    md("## 1. A GPU e o compilador\n\nO motor precisa de uma GPU NVIDIA e do `nvcc`, que o Colab já tem."),
    code("!nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv\n!nvcc --version | tail -2"),
    md("## 2. O código\n\nSó a pasta `EP4/` do repositório, sem o histórico (cerca de um minuto)."),
    code("import os\n"
         "\n"
         "if not os.path.exists(\"aga511\"):\n"
         "    !git clone --quiet --depth 1 --filter=blob:none --sparse https://github.com/welt00n/aga511.git\n"
         "    !git -C aga511 sparse-checkout set EP4/engine EP4/lab EP4/research\n"
         "%cd aga511/EP4\n"
         "!ls"),
    md("## 3. Funciona aqui?\n\n"
       "`main.py test` compila os quatro binários (CPU e GPU, FP64 e FP32) e roda as conferências do TCD (seção 3.10): "
       "o gerador Philox contra as respostas publicadas, a GPU igual à CPU bit a bit, a divisão do trabalho, os passes e "
       "fótons independentes. Cada teste diz o que prova e se passou. Leva alguns minutos no Colab, quase todos de "
       "compilação."),
    code("!python main.py test --yes"),
    code("import glob\n"
         "from IPython.display import Image, Markdown, Video, display\n"
         "\n"
         "test_run = sorted(glob.glob(\"runs/test/*\"))[-1]\n"
         "display(Markdown(open(f\"{test_run}/summary.md\").read()))"),
    md("## 4. A estrela\n\n"
       "`main.py make` escolhe o número de fótons $N$ pela relação sinal-ruído pedida na borda da estrela (TCD, seção "
       "1.9), prevê o tempo e a memória, e faz um vídeo por observador. Aqui, uma estrela menor que a do TCD: 512², 150 "
       "quadros, SNR 5, três observadores (pedidos no equador e a 60° e a 30° do polo; o motor usa o centro da caixa de latitude mais próxima, TCD seção 1.6: com 150 quadros, 59° e 32°), em FP32, e os vídeos com uma rotação só (`--loops 1`)."),
    code("!python main.py make --size 512 --frames 150 --snr 5 --observers 1.5708,1.0472,0.5236 --precision 32 --loops 1 --yes"),
    code("make_run = sorted(glob.glob(\"runs/make/*\"))[-1]\n"
         "display(Markdown(open(f\"{make_run}/summary.md\").read()))\n"
         "display(Image(f\"{make_run}/observers_grid_frame_0.png\", width=900))"),
    md("Os três observadores em volta da estrela, ao longo de uma rotação (o vídeo vai dentro do caderno, cerca de 8 MB; os outros estão na pasta da execução):"),
    code("display(Video(f\"{make_run}/observers_around.mp4\", embed=True, width=900))"),
    md("## 5. Ir além\n\n"
       "Os mesmos comandos do TCD rodam aqui (a GPU do Colab é outra, então os tempos mudam, e as imagens em FP64 "
       "continuam iguais às da CPU, bit a bit):\n\n"
       "```\n"
       "python main.py make --snr 10                       # a estrela do TCD: 1024², 300 quadros, 7 observadores\n"
       "python main.py measure --plan                      # o que a medição completa faria aqui, e quanto levaria\n"
       "python research/philox_streams.py                  # os fluxos do Philox (TCD 3.5)\n"
       "```\n\n"
       "Cada execução fica numa pasta em `runs/`, com as opções, a máquina, o compilador e o código do motor."),
    code("!python main.py measure --plan"),
]
for number, cell in enumerate(cells):
    cell.id = f"cell-{number:02d}"  # fixed ids (nbformat picks random ones), so the same source writes the same file
notebook = new_notebook(cells=cells, metadata={
    "accelerator": "GPU",
    "colab": {"provenance": [], "gpuType": "T4"},
    "kernelspec": {"name": "python3", "display_name": "Python 3"},
    "language_info": {"name": "python"},
})
nbformat.write(notebook, os.path.join(os.path.dirname(os.path.abspath(__file__)), "colab.ipynb"))
print("colab.ipynb:", len(cells), "cells")

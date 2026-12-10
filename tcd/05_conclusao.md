# Conclusão

## O que funcionou

As quatro perguntas da introdução têm resposta medida.

1. **A GPU dá a resposta certa.** Em FP64, a imagem da GPU é idêntica à da CPU, bit a bit, e a do laptop é idêntica à da A30, em duas arquiteturas e com dois compiladores. Com fótons independentes, as duas concordam estatisticamente ($\chi^2/\text{gl} = 0{,}990$). A física reproduz a do EP2 (apêndice D), as manchas bloqueiam exatamente a fração prevista pela sua área (0,412228% contra 0,412227%), e a contagem por pixel é a prevista, e com ela a relação sinal-ruído (14,0 e 11,7 contra 14,1 e 11,7 na imagem de 2048²).
2. **Quão rápido.** Em FP32, $1{,}1 \times 10^{10}$ fótons por segundo no laptop e $8{,}6 \times 10^9$ na A30; em FP64, $6{,}7 \times 10^8$ e $4{,}8 \times 10^9$. A imagem de 2048² levou 1 h 43 min na GPU do laptop; numa thread da CPU, levaria uns 21 dias (previsto).
3. **Como escala.** A fase dos fótons escala quase perfeitamente: 36,3 vezes em 36 SMs (FP64, laptop) e 55,7 vezes em ciclos em 56 SMs (A30). A execução inteira escala menos, 19,3 vezes no laptop, porque salvar a imagem não fica mais rápido com mais SMs; e a fração paralela cresce com $N$, porque a parte serial é fixa.
4. **Quanto custa.** Em fótons, $N \propto \text{SNR}^2\,N_\mu N_\phi\,\text{tamanho}^2$; em memória, $\text{tamanho}^2 \times \text{quadros} \times \text{observadores} \times 4$ bytes, e quando a imagem não cabe na placa, cada passe traça todos os fótons de novo.

Três decisões de projeto tornaram isso possível, e são o que fica deste trabalho:

- **o fóton como uma função pura** (seção 2.2): a mesma física, compilada para a CPU e para a GPU, que não escreve nada e pode rodar em qualquer ordem;
- **um fluxo de números por pedaço** (seções 2.4 e 3.5): o contador do Philox dá a cada pedaço a sua subsequência, e então qualquer divisão do trabalho dá a mesma imagem. É isso que permite verificar a GPU bit a bit, e medir a escala sem medir um erro;
- **contagens inteiras** (seção 3.6): somas que não dependem da ordem, com milhares de threads somando ao mesmo tempo.

E três lições, que valem para além da estrela. A GPU vence quando o trabalho se divide em muitos pedaços independentes. Primeiro a correção, depois a velocidade: os mesmos bits na CPU e na GPU, antes de qualquer cronômetro. E a lei de Amdahl decide: é preciso achar a parte serial, que aqui é salvar a imagem, medir a execução inteira e dizer sempre em relação a quê cada aceleração foi medida.

## Os limites

- **A resolução é a das caixas, não a dos pixels.** O borrão das caixas de observador, uns 11 pixels no equador e 105 na caixa do polo a 1024² (seção 1.6), limita a nitidez mais do que o número de pixels. Mais quadros diminuem o borrão, ao custo de mais fótons. Imagens nítidas ao nível do pixel pediriam outro algoritmo, em que cada fóton contribui com um peso para todos os observadores de uma vez, e não só para a caixa onde cai; isso ficou de fora deste trabalho.
- **A parte serial é salvar a imagem.** Salvar 5 GB leva de 4 a 5 s no laptop e de 6 a 35 s no disco compartilhado da A30. Esse custo é fixo, e um $N$ maior o dilui: numa imagem de verdade, ele é 1,5% (1024²) ou 0,35% (2048²) da execução.
- **As medidas da A30 têm duas ressalvas.** O $N$ das medições foi escolhido para o laptop, e na A30 a fase dos fótons acaba em menos de um segundo; e o tempo da execução inteira lá mede o disco tanto quanto a GPU. A imagem de 2048² não terminou na A30, e o seu tempo é uma previsão. Medir essa imagem na A30, e repetir lá a escala, fica como trabalho futuro.
- **Em FP32, as imagens não são idênticas entre máquinas**, só estatisticamente iguais: o último bit das contas muda, e alguns fótons mudam de pixel.
- **O que não foi testado.** Uma bateria externa de testes estatísticos (o TestU01, de L'Ecuyer e Simard, 2007, ou o PractRand) sobre os fluxos do próprio EP4 pediria baixar e compilar essas bibliotecas, e horas de execução.

## Como reproduzir cada número

Todo número deste texto é a saída de um comando, e o texto diz qual. Na pasta `EP4/`, no ambiente `aga511`:

```bash
python main.py test        # o motor funciona aqui? as verificações da seção 3.10
python main.py make --size 2048 --snr 10 --observers 1.5708,1.0472,0.5236,0
                           # a imagem de 2048² e os seus vídeos
python main.py make --ladder 1e9:1e13 --size 1024
                           # a escada de SNR
python main.py measure     # as seis partes de uma medição, com o relatório (~1,5 h)
python main.py compare runs/measure/A runs/measure/B
                           # duas máquinas lado a lado
python research/<script>.py
                           # cada investigação, gravada em research/results/ (apêndice C)
```

Cada execução fica numa pasta de `EP4/runs/`, com as opções, a máquina, o compilador e o código do motor (um hash dos seus arquivos-fonte), e o índice delas está em `EP4/runs/index.md`. Este texto é gerado por `tcd/build_tcd.py`, a partir dos arquivos Markdown de `tcd/`; a apresentação, por `cuda_class/deck/build_deck.py`.

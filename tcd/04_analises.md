# As análises

Este capítulo reúne tudo o que foi medido, nas duas GPUs: a do laptop (NVIDIA GeForce RTX 5070 Laptop, 36 SMs, capacidade de computação 12.0, CUDA 13.3) e a A30 do IAG (56 SMs, capacidade de computação 8.0, CUDA 11.5). Cada análise vem com o método, o resultado e as ressalvas. Os números são das medições `runs/measure/2026-11-22_20-25-24-Welton-all` (laptop) e `runs/measure/2026-11-23_16-18-11-pituna-all` (A30), e da comparação entre as duas, `runs/compare/2026-11-23_21-25-43-Welton-vs-pituna`.

## O laboratório: como uma medida é feita

O laboratório tem quatro produtos. `main.py test` diz se o motor funciona aqui: compila os quatro binários e roda as verificações (seção 3.10), em cerca de um minuto, com $N$ pequeno. `main.py make` faz imagens e vídeos, com $N$ escolhido pela relação sinal-ruído (seção 1.9). `main.py measure` faz todas as medições numa máquina e escreve o relatório, um caderno Jupyter e um PDF. `main.py compare` põe duas medições lado a lado.

Uma medição tem seis partes, e cada uma responde a uma pergunta:

1. **a validação**: a GPU dá a imagem certa, com $N$ grande?
2. **a velocidade**: quantos fótons por segundo, em cada precisão, num SM e em todos?
3. **o kernel**: quanto tempo leva cada etapa de um fóton, e o que muda com as variantes de compilação?
4. **a ocupação**: limitar os registradores acelera?
5. **a escala**: como o tempo cai com os SMs (escala forte), como fica com o trabalho proporcional aos SMs (escala fraca, apêndice E), e como a fração paralela muda com $N$?
6. **os custos**: quantos fótons, quanta memória e quanto tempo custa cada imagem?

**O tamanho de uma medida.** Uma execução só mede a velocidade se a GPU ficar ocupada por tempo suficiente e por igual. Duas regras dão um $N$ mínimo, e vale o maior dos dois (`lab/minimum_n.py`): pelo menos 1 s na fase dos fótons, para que o lançamento e a subida do clock não dominem; e pelo menos 32 pedaços por thread residente, para que todo SM receba uma parte justa e o mais lento não decida o tempo. Cada ponto é repetido três vezes, e usa-se a mediana.

**Segundos e ciclos.** O clock de uma GPU, a frequência dos seus SMs, muda com a temperatura e a potência, e muda com o número de SMs em uso. Por isso o motor mede também os ciclos do kernel (`clock64`; vale a maior contagem entre os SMs), que não dependem da frequência. Uma aceleração medida em ciclos é a do trabalho; medida em segundos, inclui também o efeito do clock. As duas são dadas.

## A correção

Os seis níveis da seção 3.10, com $N$ grande, dão:

- a GPU contra a CPU, em FP64, com $10^8$ fótons: a mesma imagem, bit a bit;
- a GPU contra a CPU, em FP32: $2{,}98 \times 10^{-4}$ dos fótons mudam de pixel;
- fótons independentes, na CPU e na GPU: $\chi^2/\text{gl} = 0{,}990$ em 51 899 graus de liberdade;
- FP32 contra FP64, com os mesmos fótons: $7{,}2 \times 10^{-4}$ dos fótons mudam de pixel, contra um ruído relativo de 0,14 por pixel;
- o laptop contra a A30, em FP64, com $2 \times 10^{10}$ fótons: a mesma imagem, em duas arquiteturas e com dois compiladores.

A física foi verificada contra o EP2 (apêndice D), e as manchas, pela fração de fótons bloqueados (seção 1.5).

## Os fluxos do Philox

As medidas da seção 3.5 respondem a uma pergunta central deste trabalho: os fluxos dos pedaços nunca se encontram (por construção, e medido no contador do próprio motor), não se correlacionam a nenhuma distância testada, de 1 a 4096 pedaços e a $2^{32}$, e os números, na ordem em que um warp os consome, passam numa bateria de testes clássicos. Os fótons por pedaço seguem a binomial de fótons independentes. É essa independência que garante que a imagem não depende de quem traça cada pedaço, e que sustenta todas as medições de escala a seguir.

## A velocidade

A tabela 4 mostra a velocidade, em fótons por segundo, num SM e em todos os SMs de cada GPU (`parts/speed.json`).

| GPU | precisão | um SM | todos os SMs | todos / um |
|---|---|---|---|---|
| laptop (36 SMs) | FP32 | $3{,}15 \times 10^8$ | $1{,}11 \times 10^{10}$ | 35,3 |
| laptop | FP64 | $1{,}84 \times 10^7$ | $6{,}69 \times 10^8$ | 36,3 |
| A30 (56 SMs) | FP32 | $1{,}57 \times 10^8$ | $8{,}59 \times 10^9$ | 54,9 |
| A30 | FP64 | $9{,}88 \times 10^7$ | $4{,}81 \times 10^9$ | 48,7 |

: A velocidade, em fótons por segundo, num SM e em todos.

Na GPU do laptop, FP32 é 16,6 vezes mais rápido que FP64; na A30, só 1,8 vez.

**Por que 16,6 e não 64.** Um SM do laptop tem duas unidades de FP64 contra 128 faixas de FP32: a razão de pico é 1:64. O kernel não é só aritmética de ponto flutuante: o Philox, os índices, as caixas e os pixels são contas inteiras, e senos e cossenos usam outra unidade. O código FP64 compilado mostra onde está o custo: 1 063 das suas 2 744 instruções são `NOP`s, instruções que não fazem nada, e 592 delas ficam entre duas instruções FP64 (`research/nop_runs.py`, que lê o código de máquina). Elas fazem o warp esperar o resultado das poucas unidades de FP64. O código FP32 tem 87 `NOP`s em 1 520 instruções. A contagem é estática, feita no código, e não no que de fato executa; a interpretação dos `NOP`s como esperas vem de uma investigação, não de uma medida do laboratório.

**Por SM e por GHz,** as duas GPUs fazem o mesmo em FP32: $1{,}13 \times 10^8$ fótons por SM por GHz no laptop, $1{,}08 \times 10^8$ na A30. O laptop é mais rápido em FP32 só pelo clock: tem menos SMs (36 contra 56), mas cada um roda a 2,7 GHz, contra 1,4 GHz na A30. Em FP64, a A30 faz 10,5 vezes mais por SM por ciclo, porque tem 32 unidades de FP64 por SM, e não 2.

## Dentro do kernel

**O tempo de cada etapa** (a variante `sections`, com cronômetros por etapa, FP64 no laptop): o ponto na superfície, 21%; a direção, 35%; as manchas, 9%; a caixa do observador, 22%; o pixel, 1%; registrar na imagem, 13%. A direção é a mais cara, com os senos e cossenos e a raiz; a caixa, com o arco-tangente. O pixel quase não custa. Os cronômetros mudam pouco o kernel em FP64 (0,991 vez os ciclos) e mais em FP32 (1,075).

**A memória da estrela:** constante ou global dá o mesmo no laptop (0,996 e 1,007 vez os ciclos); na A30, em FP64, a versão em global é 9% mais rápida, mas por usar seis registradores a menos, o que aumenta a ocupação (seção 3.6).

**A fusão de multiplicação e soma (FMA):** sem ela, o kernel fica 7,5% mais lento em FP64 no laptop e 2,6% na A30, e a imagem em FP64 não muda (seção 3.9).

## A ocupação

O guia de programação da CUDA (NVIDIA, 2026, seção 2.3.7) chama de boa prática a ocupação "tão alta quanto possível", e limitar os registradores com `-maxrregcount` aumenta a ocupação, ao custo de derramar (*spill*) para a memória local os valores que não cabem nos registradores. Medido, com a velocidade em ciclos para que o clock não atrapalhe (`parts/occupancy.json`; tabela 5 e figura 11):

| FP64 no laptop, registradores | 80 | 72 | 64 | 56 | 48 | 40 |
|---|---|---|---|---|---|---|
| ocupação | 0,50 | 0,58 | 0,67 | 0,75 | 0,83 | 1,00 |
| bytes derramados por thread | 0 | 0 | 24 | 84 | 164 | 344 |
| instruções | 1,000 | 1,015 | 1,035 | 1,070 | 1,090 | 1,131 |
| ciclos | 1,000 | 0,999 | 1,001 | 1,049 | 1,072 | 1,097 |

: A ocupação e o custo de limitar os registradores, em FP64 no laptop: as instruções e os ciclos são relativos aos do kernel sem limite.

No laptop, mais ocupação não acelera: até 0,67 os ciclos ficam iguais, e depois pioram até 10%. Tirar registradores do kernel custa instruções. Antes de derramar, o compilador recalcula valores em vez de guardá-los (em FP32, a 55 registradores, sem nenhum derramamento, são 4,7% mais instruções e 1,1% mais ciclos); depois, cada valor derramado se torna uma escrita e uma leitura na memória local, que fica na memória da placa, atrás da cache L1. Mais warps só compensariam se o SM ficasse parado à espera da memória, e aqui ele não fica: em FP64, a espera é na unidade de FP64 (seção 4.4), e mais warps não criam unidades.

**Na A30, o contrário.** Sem limite, o kernel em FP64 usa 102 registradores, ocupação 0,25. Limitado a 72, a ocupação vai a 0,44, com 48 bytes derramados e 6% mais instruções, e os ciclos caem 14% (a 64 registradores, o tempo cai 15%). Em FP32 o ganho é de 2%. A A30 tem 32 unidades de FP64 por SM: a fila nas unidades some, e o que limita volta a ser a latência, que mais warps escondem. O mesmo experimento, a resposta oposta: a recomendação do guia vale para a A30 e não para o laptop, porque o gargalo é outro. Em todos os limites, nas duas GPUs, a imagem é a mesma.

![Os ciclos do kernel, relativos aos do kernel sem limite de registradores, contra a ocupação que cada limite dá, em FP64 e em FP32. No laptop, à esquerda, a curva só sobe; na A30, em FP64, ela desce 14% antes de subir. Pontos com a mesma ocupação são limites diferentes que dão o mesmo número de warps por SM (seção 3.7).](figures/ocupacao.png){width=100%}

## A escala forte

A escala forte mantém $N$ e aumenta os SMs: $4 \times 10^9$ fótons em FP64, 1024², 300 quadros, 4 observadores, de 1 a 36 SMs no laptop (`parts/scaling.json`; tabela 6).

| FP64, $N = 4 \times 10^9$ | 1 SM | 36 SMs | aceleração |
|---|---|---|---|
| a fase dos fótons | 216,9 s | 5,98 s | 36,3× |
| em ciclos | | | 36,1× |
| a execução inteira | 223,5 s | 11,55 s | 19,3× |

: A escala forte no laptop, em FP64: os tempos em 1 e em 36 SMs e a aceleração.

A fase dos fótons escala quase perfeitamente (figura 12). A execução inteira, não: o resto do tempo (preparar, copiar de volta e, sobretudo, salvar os 5 GB da imagem, 4,3 a 4,9 s) não muda com os SMs. Em 1 SM, a fase dos fótons ocupa 97% do tempo; em 36, 52% (figura 13). Pela lei de Amdahl (1967), a aceleração com $n$ SMs é $S(n) = 1/(s + p/n)$, em que $p$ é a fração do tempo que se divide entre os SMs e $s = 1 - p$, a fração serial. O ajuste da execução inteira dá $p = 0{,}974$, e o teto, com infinitos SMs, seria $1/s \approx 38$. **A parte serial é salvar a imagem, e ela é fixa:** com este $N$, pequeno de propósito para que a execução em 1 SM termine em 4 minutos, ela pesa muito; numa imagem de verdade, quase nada (seção 4.10).

![A escala forte no laptop, em FP64, com $N = 4 \times 10^9$. À esquerda, a aceleração em relação a 1 SM da fase dos fótons, em ciclos e em segundos, e a da execução inteira, com a curva de Amdahl ajustada a ela; as duas curvas dos fótons quase coincidem com a ideal. À direita, o clock dos SMs durante os fótons, em FP64: a aceleração em segundos é a aceleração em ciclos multiplicada por $f(n)/f(1)$.](figures/amdahl_laptop.png){width=100%}

![Para onde vai o tempo da execução inteira em 1 SM e em 36 SMs (laptop, FP64, $N = 4 \times 10^9$). Salvar a imagem leva o mesmo tempo nos dois casos: em 1 SM é uma fatia fina, em 36 SMs é 37% do total.](figures/fases.png){width=90%}

**O clock** (figura 12, à direita). A aceleração em segundos é igual à aceleração em ciclos multiplicada pela razão entre os clocks durante a fase dos fótons, $f(n)/f(1)$. Em FP64, o clock fica perto de 2,88 GHz, e segundos e ciclos coincidem (36,3× e 36,1×; os dois passam de 36 por menos de 1%: 36,1 em ciclos é 36 dentro da precisão de três repetições, e 36,3 é 36,1 vezes a razão dos clocks, 2,878/2,867); as quedas de até 7% em 2 e 3 SMs foram medidas e não investigadas.

Em FP32, o clock de 1 SM, a referência, é 2,81 GHz; de 2 a 24 SMs fica entre 2,87 e 2,90, e com os 36 cai para 2,73, no limite de potência (`research/clock_reasons.py`). Por isso, em segundos, os pontos de 2 a 24 SMs passam um pouco do ideal, e o de 36 fica abaixo: 36,3× em ciclos, $36{,}3 \times 2{,}73/2{,}81 = 35{,}3$× em segundos. É também por isso que o ajuste de Amdahl da fase dos fótons em FP32, em segundos, dá $p$ um pouco acima de 1: não é física, é o clock.

## p(N): a fração paralela cresce com N

Para três valores de $N$, em FP32, cada $N$ foi medido em 1 e em 36 SMs, e $p$ vem da lei de Amdahl resolvida para $p$, com $n = 36$: $p = (1 - 1/S)/(1 - 1/36)$. Na fase dos fótons, $p$ fica entre 0,998 e 0,999; na execução inteira, sobe de 0,921 ($2 \times 10^{10}$ fótons) a 0,965 ($5 \times 10^{10}$) e 0,980 ($10^{11}$). A parte serial, salvar a imagem, é fixa; a paralela cresce com $N$. Na A30, 0,911, 0,946 e 0,986 (figura 14).

![A fração paralela $p$, calculada da aceleração de 1 SM para todos com o mesmo $N$, em FP32, nas duas GPUs. Na fase dos fótons, $p$ fica perto de 1. Na execução inteira, $p$ cresce com $N$, porque a parte serial, salvar a imagem, não cresce.](figures/p_de_n.png){width=82%}

## A A30

Em 56 SMs, em FP64, a fase dos fótons acelera 48,7 vezes em segundos ($p = 0{,}9969$) e 55,7 vezes em ciclos: o clock durante os fótons cai de 1,44 GHz num SM para 1,26 GHz com todos, e $55{,}7 \times 1{,}255/1{,}436 = 48{,}7$, o que explica toda a diferença (figura 15, à direita). A causa dessa queda na A30 não foi medida; no laptop, a do FP32 é o limite de potência. Mas a execução inteira acelera só 2,9 vezes ($p = 0{,}77$, teto $1/s \approx 4$; figura 15). Com $3 \times 10^9$ fótons, em 56 SMs a fase dos fótons leva 0,6 s, e salvar os 5 GB, 13 s.

![A escala forte na A30, em FP64, com $N = 3 \times 10^9$. À esquerda, a fase dos fótons escala até os 56 SMs, e a execução inteira para em 2,9 vezes, presa ao tempo de salvar a imagem no disco compartilhado. À direita, o clock durante os fótons: em FP64 ele cai 13% de 1 para 56 SMs, e é toda a diferença entre os 55,7× em ciclos e os 48,7× em segundos.](figures/amdahl_a30.png){width=100%}

**O disco.** Na A30, a imagem é salva num disco compartilhado do IAG (`/dados`), e o tempo de salvar variou com a hora, não com os SMs: de 6 a 35 s ao longo da medição, com mediana de 12,1 s numa meia hora em que outro usuário escrevia centenas de gigabytes, e de 7 a 8 s depois (`research/a30_save_noise.py`). No laptop, salvar leva de 4,3 a 4,9 s. A ressalva é dupla: o $N$ foi escolhido para o laptop, e na A30 ele é pequeno demais, porque a fase dos fótons acaba em menos de um segundo; e o tempo da execução inteira na A30 mede tanto o disco quanto a GPU. A escala fraca mostra o mesmo (apêndice E): a eficiência da fase dos fótons é 1,0, e o que sobra é o disco.

**O que não foi medido.** A imagem de 2048² também foi lançada na A30, mas a execução foi interrompida antes do fim (`run.json`, estado `interrupted`). O tempo dela na A30, cerca de 30 minutos com um passe, é uma previsão, feita com a velocidade medida.

## Os custos

O custo de uma imagem tem duas dimensões (`parts/costs.json`, `main.py measure`; figura 16):

- **a resolução** (os quadros e as caixas de latitude) custa fótons: para uma SNR fixa, $N \propto N_\mu N_\phi \cdot \text{tamanho}^2$ (seção 1.9), e $N_\mu$ cresce com os quadros. Mais quadros diminuem o borrão da caixa: a 1024², com 150 quadros, 21,8 px no equador; com 300, 10,8; com 600, 5,4;
- **o tamanho** (pixels × quadros × observadores × 4 bytes) custa memória: 5,03 GB a 1024², 300 quadros e 4 observadores; 20,1 GB a 2048². Quando a imagem não cabe na placa, ela é feita em passes, e cada passe traça todos os fótons de novo (seção 2.5). Os observadores não custam fótons, só memória.

![Os dois custos de uma imagem. À esquerda, a memória da imagem a 300 quadros, com 4 e com 7 observadores, e a memória livre de cada GPU: acima da linha, a imagem vai em passes. À direita, o borrão das caixas a 1024² contra os quadros por rotação, no equador e na caixa do polo, em escala logarítmica.](figures/custos.png){width=84%}

Pela tabela de custos da medição, com a velocidade medida em FP32 no laptop, a imagem de 2048² com 300 quadros e 4 observadores pede $1{,}56 \times 10^{13}$ fótons e 4 passes: a previsão era de 94 min, e a medida, 103 min, 93 deles na fase dos fótons. Com 7 observadores, seriam 7 passes.

**A execução inteira com $N$ grande.** Com a parte serial medida (5,5 s, salvar e preparar) e as velocidades de um SM e de todos, a aceleração da execução inteira prevista em FP64 é de 19,3 com $4 \times 10^9$ fótons (medido: 19,3), 35,0 com $10^{11}$ e 36,1 com $10^{12}$: a parte serial deixa de importar quando a fase dos fótons domina (uma previsão do modelo, a partir das medidas). Nas imagens de verdade, isso está medido: a 1024² com SNR 10 ($N = 3{,}9 \times 10^{12}$, FP32, 7 observadores, 2 passes), 770 s de fótons e 11 s do resto, 1,5% da execução; a 2048² ($N = 1{,}56 \times 10^{13}$, 4 passes), 5 586 s de fótons e 20 s do resto, 0,35% (`runs/make/2026-11-22_20-07-02-1024-f300-gpu32-snr10` e `runs/make/2026-11-23_02-19-28-2048-f300-gpu32-snr10`).

**Medido em FP32, com $N = 10^{11}$** (`research/strong_large_n.py`, 1º/12; figura 17). A previsão acima supõe o clock constante, como em FP64; em FP32, com todos os SMs, ele não fica constante. Por isso, a mesma estrela foi medida com $10^{11}$ fótons em FP32, de 1 a 36 SMs, com duas repetições e as medianas. Em ciclos, a fase dos fótons acelera 36,2 vezes em 36 SMs: o trabalho escala. De 6 a 36 SMs, o produto SMs × ciclos fica constante dentro de 0,2%; as execuções em 1 a 3 SMs, as mais longas, custam de 0,5% a 1,3% mais ciclos, e as suas duas repetições diferem de 1% a 2% (medido, não investigado). Por isso a aceleração é 36,2, e não 36: tomando 4 SMs como referência, de 4 para 36 SMs ela é de 9,0 vezes, o que equivale a 36,0 em relação a 1 SM.

Em segundos, a aceleração é de 28,8 vezes: o clock durante os fótons fica entre 2,77 e 2,81 GHz até 24 SMs e cai para 2,20 GHz com os 36, e $36{,}2 \times 2{,}20/2{,}77 = 28{,}8$. A execução inteira acelera 18,0 vezes (332,9 s em 1 SM, 18,5 s em 36), e o ajuste de Amdahl aos pontos dá $p = 0{,}981$, com o ponto de 36 SMs abaixo da curva, por causa do clock. Em 22/11, com o mesmo $N$ e só nas duas pontas (seção 4.8), a fase dos fótons levou 9,1 s em 36 SMs, e a execução inteira acelerou 21,4 vezes; nesta medida, com o clock mais baixo, 11,2 s e 18,0 vezes. A causa medida em 22/11 é o limite de potência do laptop, que varia de 85 a 115 W (`research/clock_reasons.py`); nesta medida, ela não foi registrada.

Em 36 SMs, os dois limites se somam: salvar a imagem e preparar levam 7,4 s, 40% da execução, e o clock mais baixo alonga a fase dos fótons de 8,9 s (o tempo que a aceleração em ciclos daria) para 11,2 s.

![A escala forte no laptop, em FP32, com $N = 10^{11}$. À esquerda, a aceleração da fase dos fótons fica na ideal até os 36 SMs em ciclos, e para em 28,8× em segundos; a execução inteira, 18,0×, com a curva de Amdahl ajustada a ela. À direita, o clock durante os fótons: constante até 24 SMs, 20% mais baixo com os 36.](figures/amdahl_n_grande.png){width=100%}

## Os resultados

**A imagem de 2048²** (figura 1). $N = 1{,}56 \times 10^{13}$ fótons, para SNR 10 na borda, em FP32, 300 quadros e 4 observadores: 1 h 43 min no laptop, em 4 passes, a $1{,}1 \times 10^{10}$ fótons por segundo. A SNR da contagem medida é 14,0 no centro e 11,7 perto da borda, contra 14,1 e 11,7 previstas (seção 1.9). As manchas bloquearam 0,412228% dos fótons, contra 0,412227% previstos (seção 1.5). O comando: `main.py make --size 2048 --snr 10 --observers 1.5708,1.0472,0.5236,0`.

**A escada de SNR** (figura 9). A 1024², de $10^9$ a $10^{13}$ fótons: cada degrau é o começo do seguinte (os mesmos pedaços), a SNR sobe com $\sqrt{N}$, e a da contagem medida concorda com a prevista em menos de 0,6% em todos os degraus (seção 1.9). As manchas se distinguem a partir de $10^{10}$ fótons; com $10^9$, só a de cima aparece, como uma falha entre os pontos. O último degrau levou 31 minutos no laptop.

## Uma comparação justa

A afirmação "a GPU é 100 vezes mais rápida que a CPU" costuma comparar uma GPU inteira com um único núcleo rodando um programa sequencial, e é um erro conhecido (Lee et al., 2010). Este trabalho mede a GPU contra ela mesma: um SM, e depois todos, com o mesmo código e o mesmo $N$. Isso dá um número defensável, 36,3 vezes em 36 SMs, em FP64, e uma unidade de comparação: o SM.

A CPU serve para outra coisa: verificar que a GPU dá a resposta certa. Mesmo assim, a comparação de unidade com unidade é instrutiva: em FP64, um SM do laptop traça $1{,}84 \times 10^7$ fótons por segundo, e um núcleo da CPU do mesmo laptop, de 7,6 a 9,4 milhões (seção 2.7): um SM vale uns dois núcleos. Toda aceleração deste texto diz em relação a quê foi medida: a fase dos fótons ou a execução inteira, em segundos ou em ciclos.

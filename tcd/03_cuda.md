# A implementação em CUDA

Este capítulo leva o laço do capítulo 2 para a GPU. A física não muda: é a mesma função `trace_photon`, compilada também para a GPU. Mudam a forma de distribuir os pedaços entre as threads, o lugar de cada dado na memória e o modo como a imagem recebe os fótons de milhares de threads ao mesmo tempo. Tudo está em `EP4/engine/gpu/`.

Primeiro, o vocabulário da CUDA usado neste capítulo. Uma GPU da NVIDIA é formada por multiprocessadores, os SMs (*streaming multiprocessors*): 36 na GPU do laptop e 56 na A30. Uma função lançada pela CPU para rodar na GPU é um **kernel**; ao lançá-lo, o programa cria milhares de **threads**, que executam o mesmo código sobre dados diferentes. As threads são agrupadas em **blocos**, e os blocos formam a **grade** do lançamento. Cada bloco vai inteiro para um SM e fica nele até terminar. Dentro do SM, as threads são executadas em grupos de 32, os **warps**: as 32 threads de um warp executam a mesma instrução ao mesmo tempo. Cada thread tem os seus **registradores**, a memória mais rápida; cada bloco tem a sua **memória compartilhada**; e todas as threads veem a **memória global**, que é a memória da placa, e a **memória constante**, só de leitura. Quando muitas threads escrevem no mesmo endereço, uma **operação atômica**, como o `atomicAdd`, lê o valor, soma e escreve o resultado sem que outra thread interfira no meio.

## O que roda em paralelo

Os fótons são independentes: cada um depende só dos seus números aleatórios (seção 2.4). O paralelismo, então, é o dos fótons. Só três coisas são compartilhadas, e cada uma tem a sua solução:

1. **a imagem**: cada fóton soma 1 a um pixel, com um `atomicAdd` na memória global;
2. **a fila de pedaços**: a escolha de quem traça o próximo pedaço, com um `atomicAdd` por pedaço;
3. **as contagens** (fótons traçados, bloqueados, registrados, perdidos): cada thread as acumula nos próprios registradores e as soma aos totais com quatro operações atômicas, uma única vez, no fim.

Nada mais é escrito por mais de uma thread. A estrela é só lida, e cada fóton vive nos registradores da sua thread.

## Threads persistentes e a fila de pedaços

Uma thread por fóton daria $10^{13}$ threads para a imagem de 2048². Em vez disso, o kernel é lançado uma vez, com threads em número suficiente para encher a GPU, e cada thread fica viva até o trabalho acabar: toma um pedaço, traça os seus 1024 fótons e toma o próximo. O "próximo" é um contador na memória global incrementado com `atomicAdd`. Cada chamada devolve um valor diferente, então cada pedaço é traçado exatamente uma vez.

```cpp
__device__ long long take_next_chunk(const PhotonWork work, GpuCounters *counters) {
    return work.first_chunk + (long long) atomicAdd(&counters->next_chunk, 1ULL);
}

__device__ ThreadWork take_chunks_until_none_left(const PhotonWork work, PixelCount *image, GpuCounters *counters) {
    ThreadWork done = {};
    done.laps.start();
    long long chunk = take_next_chunk(work, counters);
    while (chunk < work.last_chunk) {
        trace_chunk(chunk, work, image, &done);
        done.chunks++;
        chunk = take_next_chunk(work, counters);
    }
    return done;
}
```

As threads que terminam primeiro tomam mais pedaços, e o trabalho se equilibra sozinho entre os SMs. Com $10^8$ fótons, os pedaços traçados por SM ficaram a 0,12% uns dos outros em 2 SMs e a 3,6% em 36 SMs, onde cada thread traça só uns três ou quatro pedaços (`research/sm_mask_same_image.py`).

## O kernel

O kernel tem três camadas, na ordem em que uma thread as percorre. A externa, `trace_photons`, verifica se o SM da thread foi escolhido (seção 3.8), esvazia a fila e, no fim, soma as contagens da thread aos totais e registra quanto o seu SM trabalhou:

```cpp
__global__ void trace_photons(const PhotonWork work, PixelCount *image, GpuCounters *counters, SmWork *sm_work,
                              unsigned long long *section_cycles) {
    long long started_at = clock64();
    unsigned int sm = sm_id();
    if (!is_allowed(sm, sm_work)) {
        return;
    }
    ThreadWork done = take_chunks_until_none_left(work, image, counters);
    add_tallies(counters, done.tallies);
    add_sm_work(sm_work, sm, done.chunks, (unsigned long long) done.tallies.simulated,
                (unsigned long long) done.tallies.recorded, (unsigned long long) (clock64() - started_at));
    done.laps.add_to(section_cycles);
}
```

A intermediária é a fila, mostrada acima. A interna, `trace_chunk`, traça um pedaço com o mesmo laço da CPU (seção 2.4), com duas trocas: o gerador da cuRAND no lugar da cópia da CPU, e o registro do fóton com uma operação atômica.

```cpp
__device__ void trace_chunk(long long chunk, const PhotonWork work, PixelCount *image, ThreadWork *done) {
    GpuRng rng;
    curand_init(work.seed, (unsigned long long) chunk, 0, &rng);
    long long first_photon = chunk * work.chunk_size;
    long long end_photon = smaller(first_photon + work.chunk_size, work.photons);
    for (long long photon = first_photon; photon < end_photon; photon++) {
        long long pixel = trace_photon(&gpu_scene, &rng, &done->laps);
        tally_photon(pixel, image, &done->tallies);
    }
    done->tallies.simulated += end_photon - first_photon;
}
```

O trecho omite os cronômetros por etapa, que só existem na variante `sections`. `curand_init(semente, c, 0)` faz na GPU o que `philox_init(semente, c, 0)` faz na CPU: põe o pedaço $c$ nos 64 bits altos do contador.

## Os mesmos números aleatórios na CPU e na GPU

Na GPU, o gerador é o estado do Philox da cuRAND (`curandStatePhilox4_32_10_t`, em `random/gpu_rng.cuh`), e a uniforme vem de `curand_uniform_double`, ou de `curand_uniform` em FP32. Um teste confere diretamente que ele dá os mesmos números que a cópia da CPU (`random/gpu_rng_test.cu`): para os pedaços 0, 1, 1 000 003 e $2^{32} + 5$, os 16 primeiros números da cuRAND, sorteados num kernel, são comparados com os da CPU, primeiro como inteiros de 32 bits e depois como uniformes, com `memcmp`, isto é, bit a bit, e não "parecidos". O pedaço $2^{32} + 5$ testa o vai-um entre as palavras de 32 bits do contador. Antes disso, a cópia da CPU confere com as três respostas publicadas pelo Random123. Os dois testes rodam em `main.py test` (`rng cpu` e `rng gpu`) e passam.

## Os fluxos nunca se encontram

Com a chave fixa, o Philox é uma bijeção dos contadores de 128 bits: contadores diferentes dão blocos diferentes. O pedaço $c$ usa os contadores $(c, j)$, com $c$ nos 64 bits altos e o número do bloco $j$ nos 64 baixos. Dois pedaços só usariam o mesmo bloco se um deles chegasse a $j = 2^{64}$, isto é, se sorteasse $2^{66} \approx 7{,}4 \times 10^{19}$ números. Um pedaço sorteia no máximo 6 144. Por construção, então, os fluxos nunca se encontram.

Mas blocos diferentes não garantem números independentes, então isso também foi medido (`research/chunk_streams.py`, que reproduz o Philox em numpy, conferido antes com as três respostas do Random123 e com a saída do motor):

- **Cada pedaço fica na sua subsequência.** Nos primeiros 100 000 pedaços, em 1 000 pedaços em torno de $2^{32}$ (o vai-um) e nos 1 000 últimos pedaços da imagem de 2048², o contador continua na subsequência do pedaço depois dos seus 1024 fótons. O máximo sorteado por um pedaço foi 5 138 números. Em $1{,}04 \times 10^8$ fótons, 99,44% usaram 5 números e 0,56% usaram 6 (os da penumbra).
- **Os fótons por pedaço variam como fótons independentes.** Os registrados por pedaço têm média 42,73 e dispersão (variância sobre a média) $1{,}0039 \pm 0{,}0045$, onde fótons independentes dão 1; a correlação entre pedaços vizinhos é $-0{,}0008 \pm 0{,}0032$.
- **Pedaços vizinhos não se correlacionam.** Em 65 536 pedaços de 8 192 números ($5{,}4 \times 10^8$ números), a correlação entre o número $i$ do pedaço $c$ e o número $i$ do pedaço $c + d$, para $d$ = 1, 2, 16, 256 e 4096, fica entre $-5{,}4$ e $+4{,}7 \times 10^{-5}$, com incerteza de $4{,}3 \times 10^{-5}$. Os pares de vizinhos numa grade de 64 × 64 dão $\chi^2/\text{gl} = 0{,}9874 \pm 0{,}0221$ (o $\chi^2$ por grau de liberdade, que vale 1 em média quando os dados seguem a distribuição esperada), compatível com uma distribuição uniforme.
- **Nenhum bloco se repete.** Nos primeiros 8 192 pedaços, os 16 777 216 blocos de 128 bits são todos diferentes. Números de 32 bits se repetem: 521 517 repetições, quando uma fonte perfeita daria $521\,568 \pm 722$, porque só existem $2^{32}$ valores.
- **Fluxos distantes também não se correlacionam.** O pedaço $c$ contra o $c + 2^{32}$: correlação $(1{,}6 \pm 0{,}9) \times 10^{-4}$; o fluxo das manchas ($2^{64} - 1$) contra o pedaço 0: $0{,}004 \pm 0{,}011$.

**Uma análise feita para este trabalho** (`research/philox_streams.py`) completa essas medidas em dois pontos. O primeiro é a independência a qualquer distância (figura 10). À esquerda, a correlação entre o número $i$ do pedaço $c$ e o número $i$ do pedaço $c + d$, para 24 distâncias de 1 a 4096 pedaços, com 5 120 números por pedaço (os de 1024 fótons) em 65 536 pedaços: as 24 ficam dentro de $\pm 2\sigma$ do acaso, e $\sum z^2 / 24 = 0{,}79$, onde fluxos independentes dão $1 \pm 0{,}29$. À direita, os fótons registrados por pedaço, nos primeiros 100 000 pedaços traçados pelo próprio motor, contra a binomial de fótons independentes: $\chi^2/\text{gl} = 0{,}94 \pm 0{,}21$.

![A independência dos fluxos: a correlação entre pedaços a distâncias de 1 a 4096, com a faixa de $\pm 2\sigma$ do acaso, e os fótons registrados por pedaço contra a binomial de fótons independentes (`research/philox_streams.py`).](figures/philox_streams.png){width=100%}

O segundo ponto é a ordem em que a GPU usa os números. As 32 threads de um warp traçam 32 pedaços lado a lado, então a GPU consome o número 0 de 32 pedaços seguidos, depois o número 1 de cada um, e assim por diante. Nessa ordem, em $3{,}4 \times 10^8$ números, uma bateria de testes clássicos dá: a equidistribuição em 1024 células, $\chi^2/\text{gl} = 0{,}995$ ($p = 0{,}54$); os pares em 64 × 64 células, 0,996 ($p = 0{,}57$); as triplas em 16 × 16 × 16, 0,948; o máximo de oito números, 1,09 ($p = 0{,}25$); e as correlações com atraso de 1, 2, 31, 32, 33 e 1024 números, todas abaixo de $1{,}6\sigma$ (o atraso 32 é o número seguinte do mesmo pedaço; o 31 e o 33, o de pedaços vizinhos). O $\chi^2$ das triplas ficou um pouco baixo, $2{,}3\sigma$ abaixo de 1: em dez testes, um desvio desses aparece em cerca de uma bateria a cada cinco. Nenhum teste falha.

A qualidade do próprio Philox, número a número, é a que os seus autores mostram (Salmon et al., 2011): os geradores baseados em contador que eles propõem, o Philox entre eles, passam em testes estatísticos rigorosos, inclusive a BigCrush, a bateria mais exigente do TestU01 (L'Ecuyer e Simard, 2007).

## A memória

Cada dado fica na memória adequada ao seu uso:

- **o fóton**, nos registradores da thread: 80 registradores em FP64 e 67 em FP32, na GPU do laptop, sem nada derramado para a memória local (`parts/kernel.json`);
- **a estrela**, na memória constante (a variável `gpu_scene`, declarada `__constant__` em `gpu_kernel.cuh`), copiada no começo de cada passe com `cudaMemcpyToSymbol`, porque a tabela das latitudes guardadas muda de um passe para outro. Todas as threads leem os mesmos endereços, e a memória constante entrega uma leitura ao warp inteiro;
- **a imagem**, na memória global, com um `atomicAdd` por fóton (`gpu_image.cuh`). O guia de programação da CUDA (NVIDIA, 2026, seção 2.3.3.8) ensina, para histogramas, a contar numa cópia na memória compartilhada de cada bloco e somar no fim. Aqui isso não cabe, porque a imagem tem $1{,}26 \times 10^9$ contagens e a memória compartilhada de um SM, uns 100 KB; e nem é necessário, porque o truque serve para evitar a fila de threads no mesmo endereço, e com mais de um bilhão de pixels dois fótons quase nunca disputam o mesmo;
- **a fila e as contagens**, também na memória global, com uma operação atômica por pedaço e quatro por thread.

As contagens são inteiras, e somas de inteiros dão o mesmo resultado em qualquer ordem. Em ponto flutuante não seria assim: a soma não é associativa, $(a + b) + c$ pode diferir de $a + (b + c)$ no último bit, e o resultado dependeria da ordem em que as threads chegam. É isso que permite que a imagem da GPU, com milhares de threads somando ao mesmo tempo, seja idêntica à da CPU.

A imagem volta para a CPU um observador de cada vez, por um buffer de um observador na memória fixada (`cudaMallocHost`), e é salva dali. Os passes são decididos pela memória livre da placa, menos uma folga de 256 MB (`gpu_device.cu`).

**Constante ou global, medido.** A variante `scene_in_global` põe a estrela na memória global. A imagem é a mesma; o tempo está na tabela 2:

| GPU | precisão | registradores | ocupação | ciclos (global / constante) |
|---|---|---|---|---|
| laptop | FP64 | 80 → 88 | 0,50 → 0,42 | 0,996 |
| laptop | FP32 | 67 → 68 | 0,58 → 0,58 | 1,007 |
| A30 | FP64 | 102 → 96 | 0,25 → 0,31 | 0,913 |
| A30 | FP32 | 76 → 76 | 0,38 → 0,38 | 1,021 |

: A estrela na memória global ou na constante: os registradores, a ocupação e a razão entre os ciclos das duas versões, nas duas GPUs.

No laptop, a diferença é ruído, mesmo em FP64, em que os 88 registradores baixam a ocupação para 0,42: a estrela tem 18 KB e cabe nas caches, e a L1 também entrega o mesmo dado a todas as threads. Na A30, em FP64, a versão em global é 9% mais rápida, mas não por causa da memória: o compilador usou 96 registradores em vez de 102, o que deixa caber mais threads por SM, e na A30 mais ocupação torna o kernel mais rápido (seção 4.6). O EP4 manteve a estrela na memória constante.

## O lançamento e a ocupação

O tamanho do bloco é escolhido pela API de ocupação da CUDA (`choose_launch`, em `gpu_launch.cuh`): `cudaOccupancyMaxPotentialBlockSize` dá o maior bloco que o kernel permite, e `cudaOccupancyMaxActiveBlocksPerMultiprocessor`, quantos blocos cabem num SM. A grade tem esse número de blocos vezes o número de SMs, e é lançada como cooperativa quando a GPU permite, o que garante que todos os blocos estejam na GPU ao mesmo tempo.

O que limita a ocupação, aqui, é o número de registradores por thread. Um SM tem 65 536 registradores, divididos em quatro quartos de 16 384, um por agendador de warps; cada thread recebe os seus registradores arredondados para múltiplos de 8, e um warp tem 32 threads. Com 80 registradores, um warp usa $80 \times 32 = 2\,560$, cabem 6 warps por quarto, 24 por SM, e o bloco é de $24 \times 32 = 768$ threads. A tabela 3 resume as duas GPUs:

| GPU | precisão | registradores | warps por SM | threads por bloco | ocupação |
|---|---|---|---|---|---|
| laptop | FP64 | 80 | 24 | 768 | 0,50 |
| laptop | FP32 | 67 | 28 | 896 | 0,58 |
| A30 | FP64 | 102 | 16 | 512 | 0,25 |
| A30 | FP32 | 76 | 24 | 768 | 0,38 |

: Os registradores por thread, os warps por SM, o bloco e a ocupação, nas duas GPUs e nas duas precisões.

A ocupação é a razão entre os warps ativos num SM e o máximo que ele comporta: 48 warps na GPU do laptop, 64 na A30. Se mais ocupação deixa o kernel mais rápido é outra pergunta, medida no capítulo 4.

## A máscara de SMs

Para medir como o tempo escala com o número de SMs, o motor precisa rodar em 1, 2, … 36 SMs. A CUDA não oferece um modo de escolher em quais SMs um kernel roda. O EP4 contorna isso assim: cada bloco lê o número do seu SM no registrador especial `%smid` e, se esse SM não foi escolhido, termina na hora (`gpu_sms.cuh`).

```cpp
static inline __device__ unsigned int sm_id(void) {
    unsigned int id;
    asm volatile("mov.u32 %0, %%smid;" : "=r"(id));
    return id;
}

static inline __device__ bool is_allowed(unsigned int sm, const SmWork *sm_work) {
    return sm < MAX_SM_IDS && sm_work->allowed[sm];
}
```

Os SMs escolhidos são os primeiros que um kernel de sondagem encontra (`create_sm_work`, em `gpu_sms.cu`). O lançamento é sempre o mesmo, a grade cheia; só muda onde o trabalho é feito. E cada SM registra o que fez (pedaços, fótons, registrados, ciclos), com operações atômicas, e o motor imprime isso nas linhas `SM` da saída.

Como quem traça um pedaço nunca muda os seus fótons, todo número de SMs tem de dar a mesma imagem. Medido: com $10^8$ fótons, a imagem é a mesma, bit a bit, em 1, 2, 9 e 36 SMs, em FP64 e em FP32 (`research/sm_mask_same_image.py`).

## A precisão na GPU

Em FP64, a GPU e a CPU fazem contas que podem diferir no último bit: o compilador da GPU funde multiplicações e somas numa só operação (FMA), com um arredondamento em vez de dois, e as funções matemáticas (seno, cosseno, arco-tangente, raiz cúbica) vêm de outras bibliotecas. Um fóton só muda de pixel se cair a cerca de $10^{-16}$ de uma borda, e isso quase nunca acontece: com $10^8$ fótons em FP64, a imagem da GPU é idêntica à da CPU, bit a bit, sem nenhum pixel diferente (`parts/validation.json`). Em FP32, onde o arredondamento é de $10^{-7}$, 2 484 pixels diferem, e $2{,}98 \times 10^{-4}$ dos fótons mudam de pixel.

A variante `no_fma` desliga a fusão. Em FP64, com $4 \times 10^9$ fótons, a imagem não muda, e o kernel fica 7,5% mais lento no laptop; em FP32, a imagem muda. E entre as duas GPUs: com $2 \times 10^{10}$ fótons, as imagens em FP64 do laptop e da A30 são idênticas (o mesmo hash, `cdf9e954ff51acea`), e as em FP32, não (`main.py compare`).

## A validação em seis níveis

A correção do EP4 é verificada em seis níveis, cada um apoiado no de baixo:

1. **o algoritmo**: o Philox da CPU dá as três respostas publicadas pelo Random123;
2. **os bits**: a cuRAND na GPU dá os mesmos inteiros que o Philox da CPU, em quatro pedaços, até $2^{32} + 5$;
3. **as uniformes**: os mesmos bits em `double` e em `float`;
4. **a divisão não importa**: duas metades somadas dão a execução inteira, um passe dá o mesmo que quatro, e todo número de SMs dá a mesma imagem;
5. **a imagem**: GPU = CPU, bit a bit, em FP64;
6. **a estatística**: com fótons independentes (a mesma semente, pedaços diferentes: a CPU traça uma metade e a GPU a outra), as imagens concordam, com $\chi^2/\text{gl} = 0{,}990$ em 51 899 blocos de 8 × 8 pixels ($-1{,}6\sigma$; `parts/validation.json`).

A semente é a mesma no nível 6 porque ela também define as manchas: outra semente seria outra estrela. Os níveis 1 a 6 rodam em `main.py test`, em cerca de um minuto, e de novo, com $N$ grande, em `main.py measure`; a única exceção é a parte do nível 4 que muda o número de SMs, verificada à parte (`research/sm_mask_same_image.py`).

# A implementação sequencial

Este capítulo descreve o programa como ele roda numa única thread da CPU. É a versão de referência: a da GPU (capítulo 3) usa as mesmas funções da física e os mesmos números aleatórios, e tem de dar a mesma imagem.

## O programa: o motor e o laboratório

O EP4 tem duas partes. O **motor**, em C++ e CUDA (`EP4/engine`), simula os fótons e escreve as imagens. O **laboratório**, em Python (`EP4/main.py` e `EP4/lab`), compila o motor, roda os experimentos, confere os resultados e escreve os relatórios. O motor não sabe nada de experimentos, e o laboratório não sabe nada de física: os dois conversam pela linha de comando do motor e pelos arquivos que ele escreve.

O código segue uma regra: um arquivo, uma tarefa. O motor tem 44 arquivos, em `physics/` (a estrela e o fóton), `random/` (o gerador), `run/` (as opções, o trabalho, os passes, a imagem, os arquivos), `cpu/` e `gpu/` (os dois processadores); o laboratório, 67 módulos. O apêndice B traz o mapa.

Uma execução do motor (`main.cu`) tem seis etapas: ler as opções; preparar a estrela (`build_scene`, que sorteia as manchas e calcula as constantes das seções 1.3 e 1.5); localizar os observadores pedidos (`locate_observers`); abrir o processador; rodar os passes; e imprimir o resumo. O coração é o laço dos passes:

```cpp
Processor *processor = open_processor(&options);
for (unsigned int index = 0; index < run.passes; index++) {
    Pass pass = make_pass(index, options.observers_per_pass, observers.count);
    PassResult result;
    if (run_pass(&run, &pass, processor, &scene, &result) != 0) {
        return 1;
    }
    add_pass(&counts, &times, &result);
}
```

O processador é uma interface (`processor.cuh`) com sete operações: abrir, carregar a estrela, zerar a imagem, traçar os fótons de um passe, entregar a imagem de um observador, informar quanta memória usou e fechar. Há duas implementações, `cpu/cpu.cu` e `gpu/gpu.cu`, e cada binário é compilado com uma delas. O resto do programa não sabe com qual dos dois está rodando.

O laboratório oferece seis comandos: `test` (o motor funciona aqui? cerca de um minuto), `make` (imagens e vídeos, com $N$ escolhido pela relação sinal-ruído), `measure` (todas as medições numa máquina, com o relatório), `compare` (duas medições lado a lado), `runs` (o histórico) e `build` (compila os binários). Cada execução fica numa pasta em `EP4/runs/`, com o comando, as opções, a máquina e o código do motor, identificado por um hash de 12 caracteres de todos os seus arquivos-fonte (`lab/build.py`). Todo número deste texto aponta para uma dessas pastas.

## O fóton como uma função pura

A física inteira está numa função, `trace_photon` (seção 1.8). Ela recebe a estrela e o gerador, sorteia cinco ou seis números e devolve o índice de um pixel, ou um código negativo: o fóton foi bloqueado por uma mancha, ou escapou para uma latitude que não é guardada. Ela não escreve em lugar nenhum. Quem soma o fóton à imagem é quem a chama.

Essa separação é a decisão central do projeto do código. Uma função que só lê a estrela, e só muda o estado do próprio gerador, pode rodar em qualquer ordem, em qualquer processador, em milhares de threads ao mesmo tempo: o resultado de cada fóton depende só dos números que ele recebe. As funções da física são marcadas `HD` (`__host__ __device__`, em `real.cuh`), e o mesmo código-fonte é compilado para a CPU e para a GPU. Não há uma física da CPU e outra da GPU.

A estrela (`Scene`, em `scene.cu`) é preparada uma vez, antes dos fótons: os centros das manchas, os quadrados das cordas da umbra e da penumbra, o peso $w$ do limbo, o tamanho da imagem, $N_\mu$ e $N_\phi$, e a tabela `slot_of_imu`, que diz, para cada caixa de latitude, se ela é guardada neste passe e em que posição. Depois disso, ela só é lida.

Na GPU, a mesma função foi cronometrada por etapa (a variante `sections`, capítulo 4). Em precisão dupla (FP64, seção 2.6), sortear o ponto leva 21% do tempo de um fóton; a direção, 35%, a etapa mais cara, com os senos e cossenos; as manchas, 9%; a caixa do observador, 22%, com o arco-tangente; o pixel, 1%; e registrar o fóton na imagem, 13% (`parts/kernel.json` da medição do laptop).

## Por que o Philox

O EP2 usava o `rand()` da biblioteca C: um gerador com estado, em que cada número é calculado a partir do anterior. Ele serve para uma thread. Para muitas, há duas saídas ruins: um gerador compartilhado, que obriga as threads a esperar umas pelas outras e entrega os números numa ordem diferente a cada execução; ou um gerador por thread, com sementes diferentes, e então a imagem depende de quantas threads há e de que parte do trabalho coube a cada uma.

O EP4 usa um gerador **baseado em contador**, o Philox-4×32-10 (Salmon et al., 2011). Nele, um número não depende do anterior: é uma função de duas entradas, um contador de 128 bits e uma chave de 64 bits,
$$\text{bloco} = \text{Philox}(\text{contador}, \text{chave}),$$
e cada bloco tem quatro números de 32 bits. A chave é a semente. Para ter o número de uma posição qualquer, basta calcular o bloco daquela posição, sem gerar os anteriores. É isso que permite dividir os números entre threads sem que uma dependa da outra.

A função consiste em dez rodadas da mesma mistura. Cada rodada multiplica duas palavras do contador por constantes, separa as metades alta e baixa dos produtos de 64 bits e as combina, por ou-exclusivo, com as outras duas palavras e com a chave; entre uma rodada e a seguinte, a chave avança somando duas constantes de Weyl.

```cpp
static inline HD PhiloxCounter philox_round(PhiloxCounter counter, PhiloxKey key) {
    unsigned int high_0, high_1;
    unsigned int low_0 = multiply_high_low(PHILOX_ROUND_MULTIPLIER_0, counter.x, &high_0);
    unsigned int low_1 = multiply_high_low(PHILOX_ROUND_MULTIPLIER_1, counter.z, &high_1);
    PhiloxCounter mixed = {high_1 ^ counter.y ^ key.x, low_1, high_0 ^ counter.w ^ key.y, low_0};
    return mixed;
}
```

Na GPU, o EP4 usa o Philox da cuRAND, a biblioteca da NVIDIA. Na CPU não havia o mesmo gerador; por isso, ele foi escrito para este trabalho (`random/rng.cuh`), seguindo a cuRAND: o mesmo contador, a mesma chave, a mesma conversão para uniforme. Ele confere com as três respostas publicadas pelo Random123, a biblioteca de referência dos autores do Philox, e com a cuRAND, bit a bit (seção 3.4; `main.py test`, os testes `rng cpu` e `rng gpu`).

A conversão para uniforme também é a da cuRAND: o inteiro $u$ de 32 bits é convertido em $u \cdot 2^{-32} + 2^{-32}$ em FP64, e em $u \cdot 2^{-32} + 2^{-33}$ em FP32, um número em $(0, 1]$. O zero nunca é sorteado.

## O pedaço: um fluxo de números por pedaço

Os fótons são divididos em **pedaços** de 1024 (`DEFAULT_CHUNK_SIZE`, em `options.cu`). O pedaço $c$ tem os fótons de $1024\,c$ a $1024\,(c + 1) - 1$ e usa uma subsequência própria do Philox, a de número $c$:

```cpp
static void simulate_chunk(const Scene *scene, long long chunk, const Options *options,
                           Image *image, PhotonCounts *counts) {
    PhiloxState rng;
    philox_init(options->star.seed, (unsigned long long) chunk, 0, &rng);
    long long first_photon = chunk * options->chunk_size;
    long long end_photon = smaller(first_photon + options->chunk_size, options->star.photons);
    for (long long photon = first_photon; photon < end_photon; photon++) {
        long long pixel = trace_photon(scene, &rng);
        if (pixel == PHOTON_BLOCKED_BY_SPOT) {
            counts->blocked_by_spots++;
        } else if (pixel == PHOTON_MISSES_OBSERVERS) {
            counts->missed_observers++;
        } else {
            counts->recorded++;
            if (image != NULL) {
                count_photon(image, (unsigned long long) pixel);
            }
        }
    }
    counts->simulated += end_photon - first_photon;
}
```

`philox_init(semente, c, 0)` põe o número do pedaço nos 64 bits altos do contador e zera os 64 baixos; cada bloco de quatro números incrementa de um os bits baixos. Uma subsequência tem então $2^{64}$ blocos, ou $2^{66}$ números, e o fluxo de um pedaço começa a $2^{66}$ números do fluxo do vizinho. Um pedaço usa no máximo 6 144 deles (cinco por fóton, mais um por fóton nascido numa penumbra; o maior número medido foi 5 138): os fluxos de dois pedaços nunca se tocam. A seção 3.5 mostra por que isso basta, e o que foi medido.

Daí vem a propriedade em que o EP4 inteiro se apoia: **o fóton $k$ do pedaço $c$ usa sempre os mesmos números**, não importa quem o traça, nem quando, nem em que ordem. Então qualquer divisão dos pedaços dá a mesma imagem. O motor aceita um intervalo de pedaços (`--first-chunk`, `--last-chunk`), e o teste `split` roda as duas metades separadas e confere que a soma das duas imagens é igual, bit a bit, à da execução inteira, em FP64, na CPU e na GPU (`main.py test`). As manchas usam a última subsequência, $2^{64} - 1$, que nenhum pedaço alcança: por isso elas dependem só da semente.

Na CPU, o laço é simples: `trace_pass` percorre os pedaços em ordem e soma cada fóton à imagem. Na GPU, a mesma ideia se torna uma fila (seção 3.2).

## A imagem na memória, os passes e os arquivos

A imagem fica na memória principal, um inteiro de 32 bits por pixel, na ordem observador, quadro, linha $i_y$ e coluna $i_x$ (seção 1.8). Ao ser alocada, cada página dela é tocada uma vez (`touch_every_page`, em `image.cu`): o sistema operacional só entrega a memória física no primeiro acesso, e assim esse custo fica fora do tempo dos fótons.

Uma execução é feita em **passes**, e cada passe tem quatro fases cronometradas (`run_pass`, em `pass.cu`): zerar a imagem, traçar os fótons (a fase dos fótons), copiar cada observador (na CPU não há o que copiar; na GPU, da placa para a memória principal) e salvar os arquivos.

```cpp
int run_pass(const Run *run, const Pass *pass, Processor *processor, Scene *scene, PassResult *result) {
    assign_pass_observers(scene, run->observers, pass);
    load_pass(processor, scene);
    double phase_started_at = now_in_seconds();
    zero_pass_image(processor, pass->observer_count);
    result->times.zero = now_in_seconds() - phase_started_at;
    phase_started_at = now_in_seconds();
    Progress progress = {pass->number, 0, phase_started_at, phase_started_at};
    result->counts = trace_pass(processor, run, &progress);
    result->times.photons = now_in_seconds() - phase_started_at;
    result->times.copy = 0;
    phase_started_at = now_in_seconds();
    if (run->options->record && save_pass_observers(run, pass, processor, result) != 0) {
        return -1;
    }
    result->times.save = now_in_seconds() - phase_started_at - result->times.copy;
    print_pass(run, pass, result);
    return 0;
}
```

Os passes existem por causa da memória. A imagem de um observador a 1024², com 300 quadros, ocupa 1,26 GB; a 2048², 5,03 GB. Se os observadores pedidos não cabem juntos na memória, eles são divididos em passes, e cada passe traça **todos** os fótons de novo, guardando só os seus observadores: os fótons que escapam para as outras latitudes encontram `NOT_IN_PASS` na tabela `slot_of_imu` e não são registrados. A divisão é equilibrada (`balanced`, em `work.cu`): com quatro observadores e espaço para três, são dois passes de dois, e não um de três e um de um. Na CPU, todos os observadores vão num passe só, a menos que se peça um limite (`--observers-per-pass` ou `--memory-budget`); na GPU, o limite é a memória livre da placa (capítulo 3).

Como os fótons são os mesmos em todo passe, um passe e quatro passes dão a mesma imagem, bit a bit (o teste `passes`). O preço é o tempo: quatro passes traçam os fótons quatro vezes. Foi o caso da imagem de 2048² no laptop, cuja placa tem 8 GB (seção 4.10).

Os arquivos são dois por observador: o `.bin`, com as contagens cruas, e o `.record`, um texto com tudo o que é preciso para reproduzi-lo (a semente, $N$, as manchas, o tamanho, os pedaços, o passe, o código do motor, a máquina e os tempos). Cada um é escrito com outro nome, forçado ao disco (`fsync`) e só então renomeado para o nome final (`files.cuh`): um arquivo de imagem ou está inteiro, ou não existe.

## Duas precisões

Todo o motor é escrito com um tipo, `real`, que é `double` (precisão dupla, FP64) ou `float` (precisão simples, FP32), conforme uma opção de compilação (`real.cuh`):

```cpp
#ifdef STAR_FP32
typedef float real;
#else
typedef double real;
#endif
```

As funções matemáticas têm as duas versões com o mesmo nome (`real_sqrt`, `real_cos` e as outras), e o gerador entrega a uniforme no tipo certo. O laboratório compila o mesmo código-fonte quatro vezes, para a CPU e para a GPU, com `-DSTAR_FP32` ou sem (`lab/build.py`): `star_cpu64`, `star_cpu32`, `star_gpu64` e `star_gpu32`.

Em FP32, os números aleatórios são os mesmos inteiros; só a aritmética muda. Então os fótons são os mesmos, e a diferença entre as duas imagens mede apenas o arredondamento. Com $4 \times 10^9$ fótons na GPU, $7{,}17 \times 10^{-4}$ dos fótons caem noutro pixel em FP32 (`parts/validation.json`). Já o ruído relativo de Poisson de um pixel iluminado, com os quadros somados, é de 0,141 ($1/\sqrt{\bar n}$, em que $\bar n$ é a contagem média desses pixels): a precisão simples muda a imagem cerca de 200 vezes menos do que o próprio ruído. Por isso as imagens são feitas em FP32, 16,6 vezes mais rápido na GPU do laptop (seção 4.4), e as verificações bit a bit, em FP64.

## O tempo sequencial

Numa única thread da CPU do laptop (Intel Core Ultra 7 255HX), em FP64, o motor traça de 7,6 a 9,4 milhões de fótons por segundo, conforme o núcleo e o dia (`research/cpu_baseline.py`: uma execução fixada em cada um dos 20 núcleos lógicos, e oito execuções sem fixação). A variação não vem do núcleo, do tamanho da execução, do calor da GPU nem da monitoração; a causa ficou em aberto. Em média, um fóton custa cerca de 120 ns.

Numa execução pequena, com $10^7$ fótons, imagens de 200², 150 quadros e 4 observadores (a do EP4 contra o EP2, apêndice D), as fases foram: preparar, 0,043 s; zerar, 0,007 s; os fótons, 1,251 s; salvar, 0,138 s. Quase todo o tempo é o dos fótons, e ele cresce linearmente com $N$. Na mesma configuração, o programa do EP2 fez 5,43 milhões de fótons por segundo, com a preparação e o salvamento incluídos.

Nesse ritmo, a imagem de 2048², com $1{,}56 \times 10^{13}$ fótons, levaria cerca de $1{,}8 \times 10^{6}$ s numa thread em FP64: uns 21 dias (uma previsão, a partir da velocidade medida). Na GPU do laptop, em FP32, ela levou 1 h 43 min. O capítulo 3 explica como.

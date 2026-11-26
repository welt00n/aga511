## Host e device
• dois computadores, duas memórias
• cudaMalloc, cudaMemcpy (PCIe), lançamento volta na hora
• __global__, __device__, __host__ __device__
A primeira coisa que muda em relação ao C: são dois computadores, com duas memórias. O host é a CPU com a RAM; o device é a GPU com a memória dela. Um ponteiro da GPU não vale na CPU, e vice-versa: os dados viajam pelo barramento PCIe, de propósito.
Três chamadas fazem quase tudo: cudaMalloc reserva memória na GPU; cudaMemcpy copia; e o lançamento do kernel, com os três sinais de menor, volta na hora, e a CPU segue.
E três marcas nas funções: __global__ é o kernel, roda na GPU e é chamado pela CPU; __device__ só roda na GPU; e __host__ __device__ compila para os dois. É assim que a física do EP4 é uma função só, a mesma na CPU e na GPU.
▶ Clique: as três linhas da API.

## Um kernel mínimo
• soma de vetores: o exemplo do guia
• i = blockIdx.x · blockDim.x + threadIdx.x: "quem sou eu"
• if (i < n): threads além do fim não fazem nada
• desenho: bloco 2, thread 5 → i = 21
O primeiro exemplo de todo curso de CUDA, e do guia: somar dois vetores. Cada thread executa exatamente o mesmo código. A única coisa que muda é o índice.
Como um thread sabe quem é? O CUDA dá a cada thread três números prontos: blockIdx, o número do seu bloco; blockDim, quantos threads tem um bloco; e threadIdx, a sua posição dentro do bloco. O índice global é blockIdx vezes blockDim mais threadIdx. O guia chama essa conta de muito comum, e está em quase todo kernel.
No desenho, com blocos de 8 threads: o thread pintado é o 5 do bloco 2, então ele cuida do elemento 2 vezes 8 mais 5, o 21.
E o if: como os blocos têm tamanho fixo, quase sempre sobram threads depois do último elemento. Eles calculam um i maior que n e não fazem nada.
Embaixo, o lançamento: 256 threads por bloco, e o número de blocos arredondado para cima. Por que essa conta? Próximo slide.
▶ Clique: o índice. Clique: o if. Clique: o lançamento.

## Quantos blocos? Arredondar para cima
• n = 1000, blocos de 256
• 1000 / 256 = 3 (divisão inteira) → 768 threads: faltam 232
• (1000 + 255) / 256 = 4 → 1024: sobram 24, param no if
• pronto: cuda::ceil_div(n, threads)
Um exemplo: mil elementos, blocos de 256 threads. Quantos blocos?
Se eu fizer mil dividido por 256 em inteiros, dá 3: 3 blocos, 768 threads. Faltariam 232 elementos sem ninguém para calcular. Errado.
O que eu quero é arredondar para cima: 4 blocos, 1024 threads. A conta que faz isso com inteiros é somar 255 antes de dividir: 1255 dividido por 256 dá 4. Sobram 24 threads, do 1000 ao 1023, e é para eles que existe o if do kernel.
E não precisa lembrar o truque: a biblioteca do CUDA tem isso pronto, cuda::ceil_div, do cabeçalho cuda/cmath. O guia usa as duas formas.
▶ Apontar: a barra laranja (os 1000 elementos), os 4 blocos azuis, a sobra cinza depois da linha.
▶ Clique: cuda::ceil_div.

## O programa inteiro: o lado do host
• 5 passos: reservar, copiar, lançar, copiar de volta, liberar
• lançamento assíncrono; a cópia de volta espera
• EP4: o mesmo, com check(...) em tudo
Este é o lado do host, o programa inteiro: reservar, copiar para lá, lançar, copiar de volta, liberar. Cinco passos, sempre os mesmos.
Um detalhe que o guia faz questão de dizer: o lançamento é assíncrono, ele volta antes de o kernel terminar. Quem espera é a cópia de volta, que é síncrona.
O EP4 tem exatamente esse esqueleto, com uma verificação de erro em volta de cada chamada, o que o guia chama de boa prática.
▶ Cada clique destaca um passo.

## Thread, warp, bloco, grid, e os SMs
• thread → warp (32) → bloco (≤ 1024) → grid → SMs
• o EP4 em FP64, no laptop: blocos de 768 threads, 36 blocos, 1 por SM
• pergunta: 768 threads = quantos warps? (24)
A hierarquia, de baixo para cima. O thread executa o kernel uma vez. O warp são 32 threads que andam juntos, executando a mesma instrução. O bloco é um grupo de até 1024 threads que podem cooperar, e vai inteiro para um SM. E o grid são todos os blocos de um lançamento, que se distribuem pelos SMs.
O caso do EP4, em FP64, no laptop: blocos de 768 threads, 36 blocos, um em cada SM.
Pergunta: um bloco de 768 threads tem quantos warps?
▶ Um clique por nível: warp, bloco, grid, SMs.
▶ Clique: a pergunta. Resposta: 24.

## O fluxo de execução
• copiar → lançar → executar → copiar de volta
• antes: o contexto CUDA, ~0,15 s (EP3)
• pergunta: onde se esconde a parte serial?
O fluxo de um programa CUDA: copiar os dados para a GPU, lançar, os SMs trabalham, copiar de volta. E antes de tudo, criar o contexto CUDA: no EP3, medi com o Nsight Systems, uns 0,15 segundo.
Calcular é barato; mover dados não é. Guardem isso para quando chegarmos em Amdahl.
Pergunta: onde vocês esperariam que a parte serial de um programa de GPU se escondesse?
▶ Um clique por seta.
▶ Clique: a pergunta. Deixar responder. No EP3 é o contexto; no EP4 vai ser a imagem.

## SPMD
• Single Program, Multiple Data: um programa, escrito para UM thread
• lançado como 27 648 instâncias, cada uma com os seus dados
• o mesmo estilo do MPI: lá processos, aqui threads
• SPMD = como escrevemos
Antes de falar de como a GPU executa, quero separar duas ideias que costumam se misturar.
A primeira é SPMD: Single Program, Multiple Data, um programa, muitos dados. O nosso kernel, trace_photons, está escrito para um thread só: pega um pedaço da fila, traça os fótons dele, e no fim soma as suas contagens, as tallies: quantos fótons simulou, quantos caíram numa mancha, quantos não chegaram a nenhum observador, quantos viraram pixel. Uma vez só, com um atômico cada. E ele é lançado como 27 648 instâncias, cada uma com os seus pedaços e o seu caminho pelo código.
É o mesmo estilo de um programa MPI: lá, o mesmo programa roda em vários processos, cada um com o seu rank; aqui, em vários threads, cada um com o seu índice. O termo é dos anos 80, da IBM.
SPMD é o modelo de programação: diz como pensamos e escrevemos. Não diz nada sobre como o hardware executa.
▶ Clique: a conclusão. Dizer: e agora, como a GPU executa isso?

## SIMT: a GPU executa em warps
• SIMD (CPU): registrador de largura fixa; o programa vetoriza
• SIMT (GPU): o hardware agrupa 32 threads e emite uma instrução
• cada thread com os seus registradores e o seu caminho
• guia: SIMT não tem largura fixa como SIMD
A segunda ideia é SIMT, como a GPU executa. Para entender, comparem com o SIMD da CPU, à esquerda: uma instrução AVX soma quatro doubles de uma vez, num registrador de largura fixa. Quem vetoriza é o programador ou o compilador, e a largura faz parte do programa. Um if vira uma máscara explícita.
À direita, a GPU. O programa foi escrito para um thread, em SPMD. É o hardware que agrupa 32 threads num warp e emite uma instrução para os 32. Cada thread tem os seus próprios registradores e, desde 2017, o seu próprio contador de programa: pode seguir o seu caminho.
O guia diz assim: SIMT não tem uma largura de dados fixa como SIMD. Resumindo: SPMD é como escrevemos; SIMT é como a GPU executa. E quando os threads de um warp querem caminhos diferentes, aparece a divergência.
▶ Clique: a conclusão.

## A divergência
• if que divide o warp: um lado, depois o outro
• o warp paga a() + b()
• EP4: fóton bloqueado por mancha termina antes, e espera
O que acontece quando os 32 threads de um warp não concordam num if? A GPU executa um lado, com os threads do outro lado parados, e depois o outro lado. O warp gasta o tempo de a() mais o de b(). Isso é divergência.
No EP4 isso acontece de verdade: um fóton que bate numa mancha termina antes, e a faixa dele fica esperando o resto do warp.
▶ Cliques: a(), b(), depois do if. Clique: a frase.

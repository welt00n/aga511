## divisor
• Parte 4 de 6
Parte 4: o código em CUDA. O kernel, os fluxos do Philox medidos, o lançamento e a ocupação, e a validação.

## O que roda em paralelo
• cada fóton: só os seus números, a estrela só lida
• compartilhado: a imagem, a fila, as contagens
• threads persistentes: quem acaba primeiro pega mais
A pergunta de todo programa paralelo: o que é independente, e o que é compartilhado?
Cada fóton é independente: ele depende só dos seus números aleatórios, a estrela é só lida, e o fóton vive inteiro nos registradores da sua thread.
Compartilhadas são só três coisas. A imagem: cada fóton soma um no seu pixel, com um atomicAdd. A fila de pedaços: quem traça o próximo, com um atomicAdd por pedaço. E as contagens, de fótons bloqueados, registrados e perdidos: cada thread as soma em registrador e escreve com quatro atômicos, uma vez, no fim.
E o modelo de execução: threads persistentes. Uma thread por fóton seriam 10¹³ threads. Em vez disso, a grade enche a GPU uma vez, e cada thread pega pedaço atrás de pedaço até a fila acabar. Quem termina primeiro pega mais, e o trabalho se equilibra sozinho.
▶ Clique: o compartilhado. Clique: as threads persistentes.

## O kernel
• ① o kernel: a máscara, a fila, 4 atômicos no fim
• ② a fila: atomicAdd até acabar
• ③ um pedaço: o laço da CPU, com cuRAND e um atômico
O kernel, em três camadas, na ordem em que uma thread vive.
Um: o kernel. Confere se o SM da thread foi escolhido, que é a máscara de SMs; esvazia a fila; e no fim soma as contagens da thread aos totais, com quatro atômicos, e registra quanto o seu SM trabalhou.
Dois: a fila. Pega um pedaço com um atomicAdd, traça, pega o próximo, até acabar. Cada atomicAdd devolve um número diferente, então cada pedaço é traçado exatamente uma vez.
Três: um pedaço. É o mesmo laço da CPU, com duas trocas: o gerador da cuRAND, com a semente e o número do pedaço, no lugar do nosso; e o +1 no pixel com um atômico, porque milhares de threads somam na mesma imagem. A física, trace_photon, é a mesma função da CPU.
▶ Clique: ① o kernel. Clique: ② a fila. Clique: ③ um pedaço. Clique: a nota.

## Os pedaços nunca repetem números
• contador de 128 bits: pedaço em cima, sorteio embaixo
• chave fixa: contadores diferentes → saídas diferentes
• cada pedaço tem 2⁶⁶ números; usa no máximo 5 138
• medido: ninguém sai da sua subsequência; vizinhos sem correlação (< 5·10⁻⁵)
Uma pergunta que sempre aparece: dois pedaços podem acabar usando os mesmos números?
O Philox é uma função: recebe um contador de 128 bits e a chave, que é a semente. O curand_init põe o pedaço c nos 64 bits de cima do contador; os sorteios dentro do pedaço contam nos 64 de baixo. Com a chave fixa, contadores diferentes dão saídas diferentes. Para invadir o vizinho, um pedaço teria de sortear 2 elevado a 66 números; ele sorteia no máximo 5 138.
E medi: em 102 mil pedaços de fótons reais, no começo, perto de 2 elevado a 32 e no fim da imagem de 2048, nenhum saiu da sua subsequência, e nenhum bloco de 128 bits se repetiu.
▶ Clique: por construção. Clique: medido.
▶ Se perguntarem por números de 32 bits repetidos: repetem, como em qualquer fonte perfeita, porque só existem 2³² valores (o efeito do aniversário: 521 517 repetições, a fonte perfeita dá 521 568 ± 722). Os blocos e os fluxos nunca repetem.

## O Philox medido
• 24 distâncias de 1 a 4096: todas dentro de ±2σ
• fótons por pedaço: a binomial de fótons independentes
• na ordem de um warp: nenhum teste falha
Uma análise feita para este trabalho. À esquerda, a correlação entre o número i de um pedaço e o número i de outro pedaço a uma distância d, para 24 distâncias de 1 a 4096 pedaços, em 65 mil pedaços. A faixa cinza é o que o puro acaso dá, mais ou menos dois sigmas. Todos os 24 pontos estão dentro.
À direita, os fótons registrados em cada pedaço, nos 100 mil primeiros pedaços do motor, contra a distribuição binomial de fótons independentes. A curva passa em cima das barras.
E na ordem em que um warp consome os números, 32 pedaços lado a lado, 340 milhões de números passam numa bateria de testes clássicos. Nenhum falha.
E a qualidade do Philox em si, número a número, é a dos autores: ele passa na BigCrush, a bateria mais exigente do TestU01.
▶ Clique: a ordem da GPU.

## Constante ou global?
• constante: uma leitura serve o warp inteiro
• laptop: 0,996× e 1,007×, ruído
• A30, FP64: 0,913×, por 6 registradores a menos: é a ocupação
O guia sugere a memória constante quando todos os threads leem o mesmo endereço: uma leitura serve o warp inteiro. É exatamente o caso da estrela.
Mas eu testei, nas duas GPUs: compilei uma versão com a estrela na memória global. No laptop, 0,996 vezes os ciclos em FP64 e 1,007 em FP32: dentro do ruído. A estrela tem 18 KB, cabe nas caches, e a L1 também entrega o mesmo dado a todos.
Na A30, em FP64, a versão em global foi 9% mais rápida. Mas não por causa da memória: o compilador usou 96 registradores em vez de 102, e isso deixa caber mais warps em cada SM. A ocupação subiu de 0,25 para 0,31, e na A30 mais ocupação é mais rápido, como vamos ver nas análises.
Mantive a constante. A lição é a do projeto inteiro: predizer, e medir, nas duas máquinas.
▶ Clique: a conclusão.

## O lançamento e a ocupação
• a API de ocupação escolhe o bloco pelos registradores
• 80 registradores → 24 warps → 768 threads → 0,50 (laptop)
• 102 → 16 warps → 512 → 0,25 (A30)
Quantas threads cabem num SM? Quem decide são os registradores.
Um SM tem 65 536 registradores, divididos em quatro quartos, um por agendador de warps. Em FP64 no laptop, o kernel usa 80 registradores por thread; um warp de 32 threads usa 2 560; cabem 6 warps por quarto, 24 por SM. A API de ocupação da CUDA faz essa conta e escolhe um bloco de 768 threads, um por SM: metade dos 48 warps que o SM poderia manter, ocupação 0,50.
A grade é um bloco por SM, em todos os SMs, lançada como cooperativa: todos os blocos estão na GPU ao mesmo tempo.
E se mais ocupação deixa o kernel mais rápido, isso é outra pergunta, que as análises respondem: no laptop não, na A30 sim.
▶ Clique: a grade. Clique: a ponte para as análises.

## A máscara de SMs
• cada bloco lê %smid; fora da máscara, termina na hora
• o lançamento é o mesmo; só muda onde o trabalho é feito
• medido: a mesma imagem em 1, 2, 9 e 36 SMs, bit a bit
Para medir a escala, preciso rodar o mesmo kernel em 1, 2, até 36 SMs. A CUDA não deixa escolher os SMs. Então cada bloco lê o número do seu SM, num registrador especial, o %smid; se aquele SM não foi escolhido, o bloco termina na hora.
O lançamento é sempre o mesmo, a grade cheia. Só muda onde o trabalho é feito. E cada SM conta o que fez: pedaços, fótons e ciclos.
Como quem traça um pedaço nunca muda os seus fótons, todo número de SMs tem de dar a mesma imagem. Medi: com 100 milhões de fótons, a imagem é a mesma, bit a bit, em 1, 2, 9 e 36 SMs, nas duas precisões. E a fila equilibra os SMs: em 36 SMs, os pedaços de cada um diferem em menos de 4%.
É isso que deixa medir a escala nas análises: o trabalho muda de lugar, a imagem não.
▶ Clique: o medido. Clique: a conclusão.

## Como validamos
• 6 níveis, de baixo para cima
• 1–3: o gerador · 4: a divisão · 5: a física · 6: estatística
• tudo em main.py test (~1 min) e no measure
A validação, em seis níveis, de baixo para cima. Cada nível só faz sentido se o de baixo passou.
O 1, o 2 e o 3 testam o gerador: a nossa Philox contra as respostas publicadas; a cuRAND da GPU contra a nossa; e as uniformes, bit a bit. O 4 testa a ideia do fluxo por pedaço: qualquer divisão do trabalho, metades, passes ou número de SMs, dá a mesma imagem. O 5 testa a física inteira: a imagem da GPU igual à da CPU. E o 6 testa com fótons diferentes, como um experimento.
Tudo isso roda no main.py test, em cerca de um minuto, e de novo, com N grande, no measure.
▶ Um clique por nível.

## A validação da estrela
• FP64: GPU = CPU, bit a bit (10⁸ fótons); laptop = A30
• FP32: 3·10⁻⁴ dos fótons mudam de pixel
• pergunta: por que dois processadores dão os mesmos bits?
O resumo. Em FP64, a imagem da GPU é idêntica à da CPU, bit a bit, com 100 milhões de fótons; e a do laptop é idêntica à da A30, com 20 bilhões. Em FP32, 3 em cada 10 mil fótons mudam de pixel entre a GPU e a CPU.
Pergunta: por que dois processadores diferentes podem dar exatamente os mesmos bits?
▶ Clique: a pergunta. Esperar.
▶ Clique: a resposta. Os mesmos números aleatórios; contagens inteiras; e em FP64 as diferenças do último bit, da fusão de multiplicação e soma e da biblioteca matemática, quase nunca põem um fóton do outro lado da borda de um pixel: nenhum em 10⁸. Em FP32, alguns.

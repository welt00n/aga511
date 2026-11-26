## Esconder a espera trocando de warp
• 1 warp: a unidade parada 75% do tempo
• 4 warps: sempre alguém pronto
• trocar de warp custa zero
• só ajuda se a espera for latência
Um warp emite uma instrução e depois espera o resultado: da memória, ou de uma unidade lenta. Com um warp só, a unidade fica parada boa parte do tempo. Com quatro warps, enquanto um espera, outro está pronto, e a unidade fica sempre ocupada.
É assim que a GPU esconde latência, não com caches grandes como a CPU. E trocar de warp não custa nada, porque o estado de todos fica nos registradores.
Mas atenção: isso só ajuda se a espera for latência. Se a unidade já está cheia, mais warps só fazem fila.
▶ Clique: os 4 warps. Clique: a ressalva.

## Os registradores decidem quantos warps cabem
• 65 536 registradores = 4 quartos de 16 384, um por escalonador
• por warp: ⌈r/8⌉ · 8 · 32; um warp mora num quarto só
• laptop FP64: 80 → 6 por quarto → 24 → 0,50
• laptop FP32: 67 → 72 → 7 por quarto → 28 → 0,58
• A30 FP64: 102 → 104 → 4 por quarto → 16 de 64 → 0,25
Quantos warps cabem num SM? Quem decide são os registradores. O SM tem 65 536, mas não é um bolo só: são quatro quartos de 16 384, um para cada escalonador, e cada warp mora inteiro num quarto. Os registradores são dados por warp, em passos de 8 por thread.
No EP4 em FP64, no laptop, 80 registradores por thread: 2 560 por warp. Num quarto cabem 6, nos quatro, 24 warps. Ocupação: 24 de 48, 0,50.
Em FP32, 67 arredonda para 72: 7 por quarto, 28 warps, ocupação 0,58.
E na A30, o compilador de lá pede 102 registradores, que arredondam para 104: só 4 por quarto, 16 warps de 64. Ocupação 0,25.
Essa regra dos quatro quartos bate exatamente com o que a API de ocupação escolheu nos quatro casos, laptop e A30, FP64 e FP32. Eu descobri olhando o lançamento da A30, que não fechava com a conta de um bolo só.

## O nosso lançamento, como o orquestrador o imprime
• todo produto de GPU imprime esta linha
• o bloco vem da API de ocupação
• laptop: 768 threads, 24 warps, 0,50
• A30: 512 threads, 16 warps, 0,25
• nenhum if por GPU
Esta é a linha que o orquestrador imprime antes de qualquer execução na GPU: registradores, warps que cabem, threads por bloco, ocupação, total de threads.
O tamanho do bloco vem da API de ocupação do CUDA. No laptop ela escolheu blocos de 768 threads. Na A30, com 102 registradores, a mesma chamada escolheu 512: não tem nenhum if por GPU no código.

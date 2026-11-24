## divisor
• Parte 8, ~10 min
• quantos warps cabem; o guia recomenda; nós medimos, nas duas GPUs
Parte 8: o quarto capítulo do guia, a ocupação. Quantos warps cabem num SM, o que o guia recomenda, e o que medimos no laptop e na A30.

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
No nosso FP64, 80 registradores por thread: 2 560 por warp. Num quarto cabem 6, nos quatro, 24 warps. Ocupação: 24 de 48, 0,50.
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

## O guia diz, nós medimos
• guia 2.3.7: ocupação "tão alta quanto possível"
• teste: -maxrregcount 80 → 32; ocupação 0,50 → 1,00
• medir em ciclos
• pergunta: fica mais rápido?
O guia, na seção 2.3.7, diz: é uma boa prática ter a ocupação tão alta quanto possível, porque isso esconde a latência e aumenta o desempenho. E diz que limitar os registradores pode trazer um ganho líquido.
Então testamos. Compilei o kernel limitando os registradores, de 80 até 32. A ocupação sobe de 0,50 até 1,00. E medi a velocidade em ciclos, para o clock não atrapalhar.
Pergunta: fica mais rápido?
▶ Clique: a pergunta. Deixar a turma apostar; a maioria diz que sim.

## Mais ocupação não é mais rápido
• não
• FP64: igual até 0,67; depois até 10% mais lento
• FP32: o mais rápido é sem limite
No laptop, não. No gráfico de cima, a ocupação sobe exatamente como a conta dos quatro quartos manda. No de baixo, a velocidade em ciclos não melhora.
Em FP64 fica igual até ocupação 0,67, e depois piora, até 10% mais lento. Em FP32, o mais rápido é sem limite nenhum.

## Por quê
• antes de derramar: o compilador recalcula (FP32 a 55: +4,7% instruções, +1,1% ciclos)
• depois: cada derramamento = escrita + leitura na local
• o SM não estava esperando latência
• sem sincronização envolvida
Por quê? A ocupação em si não custa nada. O que custa é tirar registradores do compilador, em dois passos.
Primeiro, antes de derramar qualquer coisa, o compilador passa a recalcular valores em vez de guardá-los. Em FP32 com 55 registradores, sem derramar nada, o kernel já tem 4,7% mais instruções, e leva 1,1% mais ciclos.
Depois vêm os derramamentos: cada valor que não cabe vira uma escrita e uma leitura na memória local, que mora na memória do device.
E mais warps só pagariam se o SM estivesse parado esperando latência. Aqui não está. E não há sincronização envolvida: o kernel não tem __syncthreads.
▶ Um clique por item.

## FP64 é 16× mais lento
• pico 1 : 64; medido 16,2×
• o kernel também é inteiro (Philox, índices, bins)
• 1 063 NOPs em 2 744 instruções: espera pelas 2 unidades FP64
• a fila é na unidade, não na memória
• pergunta: e na A30?
O laptop tem 2 unidades FP64 contra 128 faixas FP32: a razão de pico é 1 para 64. Mas medimos só 16 vezes. Por quê? Porque o kernel não é só FP64: o Philox, os índices e os bins são contas de inteiros, que não mudam com a precisão.
E olhando o código de máquina em FP64: 1 063 instruções NOP em 2 744. São esperas: o compilador faz o warp esperar as duas unidades FP64 terminarem. Isso veio de uma investigação nossa, não do orquestrador.
Por isso a ocupação não ajuda em FP64: a fila é na unidade de cálculo, não na memória.
E na A30, com 32 unidades FP64 por SM?
▶ Clique: a pergunta. Resposta: 1,8 vez, medida (próximo slide e parte 9).

## Na A30, mais ocupação é mais rápido
• sem limite: 102 registradores, ocupação 0,25
• 72: ocupação 0,44, +6% instruções, 14% menos ciclos
• FP32: só 2%
• 32 FP64 por SM: o gargalo vira latência
• o mesmo experimento, a resposta oposta
Na A30, o mesmo experimento dá a resposta oposta. Sem limite, o FP64 pede 102 registradores: ocupação 0,25.
Limitando a 72, a ocupação sobe para 0,44. O kernel derrama um pouco e tem 6% mais instruções, e mesmo assim leva 14% menos ciclos. Com 64, 15% menos tempo. Em FP32, só 2%.
Por quê? A A30 tem 32 unidades FP64 por SM. A fila na unidade some, e o que segura o warp passa a ser esperar o resultado: latência. E latência é exatamente o que mais warps escondem.
Então o guia estava certo para a A30 e não para o laptop. Não existe ocupação certa: existe o gargalo de cada máquina, e a medida.
E a imagem continua idêntica em todos os limites.
▶ Um clique por item.

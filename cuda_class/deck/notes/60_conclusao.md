## divisor
• Parte 6 de 6
Parte 6: conclusão. As respostas às quatro perguntas, e o que fica deste trabalho.

## As quatro perguntas
• certo: bit a bit; a física do EP2; manchas e SNR previstas
• rápido: 1,1·10¹⁰ fótons/s; 2048² em 1 h 43 min
• escala: fótons 36×; a execução inteira, 19×: a imagem
• custo: SNR², caixas, pixels; a memória decide os passes
As quatro perguntas do começo, respondidas.
Está certo? Sim: em FP64, a GPU dá a imagem da CPU e o laptop dá a imagem da A30, bit a bit; a física é a do EP2; e as manchas e a relação sinal-ruído saem como previstas.
Quão rápido? Onze bilhões de fótons por segundo no laptop, em FP32. A imagem de 2048 levou uma hora e quarenta e três minutos; numa thread, levaria uns 21 dias.
Como escala? Os fótons escalam quase perfeito, 36 vezes em 36 SMs. A execução inteira, 19 vezes, porque a parte serial é salvar a imagem.
E quanto custa? Os fótons crescem com o quadrado da SNR, com as caixas e com os pixels; e a memória decide quantas vezes os fótons são traçados.
▶ Um clique por pergunta.

## Três decisões, três lições
• decisões: função pura · um fluxo por pedaço · contagens inteiras
• 1 muitos pedaços independentes
• 2 primeiro a correção: os mesmos bits
• 3 Amdahl decide: ache a parte serial, diga contra o quê
Três decisões tornaram isso possível: o fóton como uma função pura, a mesma na CPU e na GPU; um fluxo de números por pedaço, para que qualquer divisão dê a mesma imagem; e contagens inteiras, para que milhares de threads somem em qualquer ordem.
E se ficarem três coisas:
Um: a GPU vence quando o trabalho são muitos pedaços independentes.
Dois: primeiro a correção. Antes de medir velocidade, os mesmos bits na CPU e na GPU.
Três: Amdahl decide. Achem a parte serial, que aqui é a própria imagem, meçam a execução inteira, e digam sempre contra o quê cada aceleração foi medida.
▶ Um clique por lição, devagar.

## Os limites
• a resolução é a das caixas, não a dos pixels
• a parte serial é a imagem; o disco da A30
• A30: N do laptop; 2048² previsto
• FP32: estatisticamente igual, não idêntico
Os limites, honestamente. A resolução é a das caixas de observador, não a dos pixels: uns 11 pixels de borrão no equador. Uma imagem nítida ao nível do pixel pediria outro algoritmo.
A parte serial é a imagem: salvar 5 gigabytes leva uns 4 segundos no laptop, e de 6 a 35 no disco compartilhado do IAG.
As medidas da A30 usaram o N escolhido para o laptop, e a imagem de 2048 não terminou lá: o tempo dela é uma previsão.
Em FP32, as imagens de duas máquinas são estatisticamente iguais, não idênticas.
E não passei uma bateria externa de testes, como a TestU01, nos nossos fluxos: os autores do Philox fizeram isso com o gerador; eu medi os fluxos.
▶ Um clique por item.

## Cada número sai de um comando
• test · make · measure · compare · research
• cada execução guarda o código que a fez
• o TCD explica cada número
Cada número desta apresentação sai de um comando: test, make, measure e compare, e um script de pesquisa para cada investigação. Cada execução guarda as opções, a máquina e o hash do código que a fez.
E o TCD explica cada um desses números, e diz de qual comando ele sai.

## Obrigado
• perguntas
Obrigado. Perguntas?
▶ Ter à mão: a pirâmide da validação, os fluxos do Philox, o teto de Amdahl, o laptop e a A30.

## Extras
• só para as perguntas
Daqui em diante, só se alguém perguntar: a saída do teste do gerador, o histograma, onde mora cada coisa, o nível 6 da validação, por que tirar registradores custa, as fases da execução, e a comparação justa.

## A saída real
• não é afirmação: é a saída do programa
• 3 vetores de teste do Random123
• pedaço 0: mesmos 8 números na CPU e na GPU
• pedaço 2³² + 5: o vai-um
Os mesmos números aleatórios na CPU e na GPU: isto não é uma afirmação, é a saída do programa. As três primeiras linhas são os vetores de teste publicados do Random123: passam.
As duas do meio: os oito primeiros números do pedaço 0, na CPU e na GPU. Iguais. E para quatro pedaços, os 16 primeiros números da cuRAND na GPU são comparados com os da CPU, como inteiros e como uniformes, bit a bit.
O pedaço 4 294 967 301, que é 2 elevado a 32 mais 5, testa o vai-um entre as palavras do contador.

## A imagem é um histograma
• à esquerda, o truque do guia: NÃO usamos
• o guia: cópia por bloco na compartilhada, soma no fim
• nós: atomicAdd direto no pixel, na global
• não cabe (5 GB × 100 KB) e nem precisa (bilhões de pixels)
• inteiros: qualquer ordem, mesmo número → bit a bit
A imagem é um histograma: cada fóton soma 1 no seu pixel.
À esquerda, o jeito que o guia da CUDA ensina para histogramas pequenos, e que nós não usamos. Cada bloco faz uma cópia privada do histograma na memória compartilhada, conta lá dentro, que é rápido, e no fim soma a sua cópia no histograma global, com poucos atômicos. O objetivo é evitar fila: milhares de threads batendo nos mesmos poucos endereços da global.
À direita, o nosso: um atomicAdd direto no pixel, na memória global. Por que não o truque do guia? Primeiro, não cabe: a imagem tem 1,26 bilhão de contagens, 5 gigabytes, e a memória compartilhada tem uns 100 KB. Segundo, nem precisa: o truque resolve a fila no mesmo endereço, e com mais de um bilhão de pixels, dois fótons quase nunca caem no mesmo pixel ao mesmo tempo.
E as contagens são inteiras: somadas em qualquer ordem, dão o mesmo número. Atômicos em ponto flutuante dependem da ordem. É uma das razões de a imagem sair bit a bit.
▶ Apontar à esquerda: "o guia". À direita: "o nosso". Clique: os inteiros.

## Onde mora cada coisa
• estrela: constante · fóton: registradores
• imagem: global, 1 atômico por fóton
• fila: 1 atômico por pedaço
Onde mora cada dado. A estrela fica em memória constante, lida por todos, e é copiada no começo de cada passe, porque a tabela das latitudes guardadas muda. Cada fóton vive nos registradores da sua thread. A imagem fica na global, e cada fóton faz um atômico nela. E a fila de pedaços faz um atômico por pedaço.
No fim do passe, a imagem volta para a CPU um observador de cada vez, por um buffer na memória fixada, e é salva dali.

## O nível 6
• mesma semente, pedaços diferentes
• χ²/gl = 0,990 em 51 899 blocos (−1,6σ)
• sementes diferentes = estrelas diferentes (primeira versão falhou)
O nível 6: fótons diferentes, da mesma estrela. Mesma semente, pedaços diferentes: a CPU fica com uma metade, a GPU com a outra. Comparando as imagens em blocos de 8 por 8 pixels, o qui-quadrado por grau de liberdade é 0,990, com quase 52 mil graus de liberdade.
Por que a mesma semente? Porque a semente também posiciona as manchas. Na primeira versão usei sementes diferentes e o teste falhou: outra semente é outra estrela.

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

## As fases da execução
• 1 SM: fótons 97% · 36 SMs: fótons 52%
• salvar 5 GB: 4,3 a 4,9 s em qualquer caso
• a parte serial é a própria imagem
A mesma coisa, em figura. Num SM, os fótons são 97% do tempo. Em 36, só 52%. Salvar 5 GB leva de 4,3 a 4,9 segundos, com um SM ou com 36.
Calcular é barato; mover dados não é. Numa imagem de alta resolução, a parte serial é a própria imagem.

## Uma comparação justa
• "100× mais rápida que a CPU": GPU inteira × 1 núcleo
• erro clássico (Lee et al., ISCA 2010)
• aqui: 1 SM × todos, mesmo código, mesmo N
• sempre dizer contra o quê
Uma última coisa sobre medir. É comum ler "a GPU é cem vezes mais rápida que a CPU". Quase sempre isso compara uma GPU inteira com um núcleo de um código sequencial. É um erro clássico, descrito num artigo de 2010 chamado "desmistificando o mito dos 100×".
Aqui eu comparo a GPU com ela mesma: um SM contra todos, o mesmo código, o mesmo N. A CPU serve para outra coisa: conferir que a resposta está certa.
E sempre dizer contra o quê: fótons ou execução inteira, segundos ou ciclos.
▶ Um clique por item.


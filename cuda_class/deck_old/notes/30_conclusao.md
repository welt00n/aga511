## divisor
• Parte 4 de 4, ~5 min
Parte 4: a conclusão. Os dois projetos lado a lado, o fio de volta, três lições, e como reproduzir cada número.

## EP3 e EP4, lado a lado
• a mesma estrutura, decisões diferentes
• número × imagem → atômico por thread × por fóton
• números aleatórios: estatístico × bit a bit
• parte serial: o contexto × a imagem
Os dois projetos lado a lado. A estrutura é a mesma: threads persistentes e uma fila de pedaços. Mas cada problema pediu decisões diferentes.
O Buffon produz um número, então cada thread soma em registrador e faz um atômico só. A estrela produz uma imagem, então cada fóton faz um atômico inteiro no seu pixel.
Os números aleatórios: no Buffon, só a contagem importa, e a validação é estatística. Na estrela, a imagem tem de ser a mesma em qualquer divisão, então o pedaço é fixo e a validação é bit a bit.
E a parte serial, que limita a aceleração: no Buffon, criar o contexto CUDA; na estrela, salvar a imagem.
▶ Ler a tabela por linhas, não por colunas.

## O fio, de volta
• a tabela do começo, atravessada
• ler 2 ou 3 linhas
Lembram da tabela do começo? Agora cada linha foi atravessada. Os pixels independentes de 1999 viraram um fóton por iteração. O SM de 2006 virou a unidade de toda aceleração. O FP64 de 2008 virou 16 vezes mais lento aqui, e só 1,8 vez na A30. E os números aleatórios em paralelo viraram a mesma imagem na CPU e na GPU.
▶ Ler duas ou três linhas, não todas.

## Três lições
• 1 muitos pedaços independentes
• 2 primeiro a correção: os mesmos bits
• 3 Amdahl decide: ache a parte serial, diga contra o quê
Se ficarem três coisas desta aula:
Um: a GPU vence quando o trabalho são muitos pedaços independentes.
Dois: primeiro a correção. Antes de medir velocidade, os mesmos bits na CPU e na GPU.
Três: Amdahl decide. Achem a parte serial, seja o contexto ou a imagem, meçam a execução inteira, e digam sempre contra o quê cada aceleração foi medida.
▶ Um clique por lição, devagar.

## O que ficou de fora
• tensor cores: matrizes numa instrução, desde 2017
• bibliotecas: escrevemos à mão para medir
• tiles: Triton, cuTile
• o modelo de 2006 continua por baixo
O que esta aula não cobriu. Os tensor cores: desde Volta, em 2017, as GPUs da NVIDIA multiplicam matrizes pequenas numa instrução só. É de lá que vem o desempenho da inteligência artificial. O nosso Monte Carlo é escalar, um fóton por thread, e não usa.
As bibliotecas: CUB, Thrust, cuBLAS, cuFFT. Nós escrevemos à mão, porque o objetivo era entender e medir cada passo.
E uma tendência: programar por blocos de dados, os tiles. O programa diz o que fazer com cada bloco de dados, e o compilador decide os threads. O Triton, da OpenAI, que é o padrão do PyTorch, e o cuTile, da NVIDIA, que está chegando.
Mas por baixo de tudo isso continua o modelo de 2006: thread, warp, bloco, grid, SM. Que é o que vimos hoje.
▶ Um clique por item.

## Cada número desta aula sai de um comando
• engine (C++/CUDA) = o projeto
• orquestrador (Python) = como é apresentado e analisado
• test · make · measure · compare
O engine em C++ e CUDA é o projeto. O orquestrador em Python é como ele é apresentado e analisado. Todos os gráficos desta aula saíram destes quatro comandos, no laptop e na A30.
E antes de rodar, cada um confere o ambiente, prevê tempo, memória e disco, e só aceita um N válido.

## Para levar
• o guia, com o nosso código: 4 seções
• cada uma: seção do guia, código, número, comando
O material para levar: o guia, com o nosso código. As quatro partes do guia que usamos hoje, cada uma com a seção para citar, o nosso código, o nosso número medido, e o comando que o reproduz.
▶ Mostrar onde está: o repositório.

## Obrigado
• perguntas
Obrigado. Perguntas?
▶ Ter à mão: as duas GPUs (fundamentos), o teto de Amdahl, a pirâmide da validação, threads persistentes.

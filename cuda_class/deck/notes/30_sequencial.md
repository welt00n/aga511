## divisor
• Parte 3 de 6
Parte 3: o código sequencial. O fóton como uma função pura, o Philox, e um fluxo de números por pedaço.

## O programa
• o motor (C++ e CUDA) calcula; o laboratório (Python) roda e confere
• seis etapas; CPU ou GPU atrás da mesma interface
• um arquivo, uma tarefa; o hash do código em cada execução
O EP4 tem duas partes. O motor, em C++ e CUDA, simula os fótons e escreve as imagens. O laboratório, em Python, compila o motor, roda os experimentos, confere os resultados e escreve os relatórios. O motor não sabe nada de experimentos, e o laboratório não sabe nada de física.
Uma execução do motor tem seis etapas: lê as opções, prepara a estrela, localiza os observadores, abre o processador, roda os passes e imprime o resumo. O processador é uma interface: a CPU e a GPU implementam as mesmas funções, e o resto do programa não sabe em qual está.
O laboratório tem os comandos que vocês vão ver citados em cada slide: test, para saber se funciona aqui; make, para as imagens e os vídeos; measure, para todas as medições; e compare, para comparar duas máquinas.
E o código segue uma regra: um arquivo, uma tarefa. Cada execução guarda o hash do código que a fez, então todo número aponta para uma pasta e para uma versão do código.
▶ Clique: a regra.

## A vida de um fóton
• 1 superfície (21%) · 2 direção, limbo (35%) · 3 mancha (9%)
• 4 observador e quadro (22%) · 5 pixel (1%) · registrar (13%)
• trace_photon não escreve nada: a mesma na CPU e na GPU
A física inteira está numa função, trace_photon, com os cinco passos do capítulo anterior, e aqui com a parte do tempo de cada um, medida na GPU em FP64.
Um, o ponto na superfície, 21%. Dois, a direção, 35%: é o passo mais caro, com os senos e cossenos. Três, as manchas, 9%. Quatro, a caixa do observador e o quadro, 22%, com o arco-tangente. Cinco, o pixel, 1%. E registrar na imagem, 13%.
E a decisão central do desenho: essa função não escreve nada. Ela lê a estrela, usa os números do seu gerador e devolve um pixel. Quem soma o fóton à imagem é quem a chama. Uma função assim pode rodar em qualquer ordem e em milhares de threads, e o mesmo código-fonte é compilado para a CPU e para a GPU. Não há uma física da CPU e outra da GPU.
▶ Clique: a função pura.

## Por que o Philox
• rand(): cada número sai do anterior
• Philox: bloco = Philox(contador, chave)
• o nosso na CPU = Random123 = cuRAND, bit a bit
O EP2 usava o rand() da biblioteca C: um gerador com estado, em que cada número sai do anterior. Para uma thread, serve. Para milhares, há duas saídas ruins: ou as threads esperam umas pelas outras, ou cada uma tem a sua semente, e então a imagem depende de quantas threads há.
O Philox é diferente: ele é baseado em contador. O número não depende do anterior; é uma função de um contador de 128 bits e de uma chave, que é a semente. Dez rodadas de multiplicar e de ou-exclusivo, e saem quatro números de 32 bits. Para ter o número de qualquer posição, calculo aquela posição direto.
Na GPU é o Philox da cuRAND; na CPU eu o escrevi igual, e os dois conferem, bit a bit, com as respostas publicadas.
▶ Clique: o Philox. Clique: a conferência.

## O pedaço é o fluxo
• o pedaço c nos 64 bits altos do contador
• 1024 fótons; o fóton k do pedaço c usa sempre os mesmos números
• provas: metades, passes, GPU = CPU, laptop = A30
E a decisão mais importante do projeto. Os fótons são divididos em pedaços de 1024, e o pedaço c usa a subsequência c do Philox: o número do pedaço vai nos 64 bits altos do contador. Cada pedaço tem 2⁶⁶ números à disposição e usa no máximo uns cinco mil: os fluxos de dois pedaços nunca se tocam.
Então o fóton k do pedaço c usa sempre os mesmos números aleatórios, não importa qual thread, qual SM, qual passe ou qual GPU o traça. E qualquer divisão do trabalho dá a mesma imagem.
É isso que me deixa medir a escala com 1 a 36 SMs, no capítulo das análises: o trabalho muda de lugar, a imagem não muda. Se a imagem mudasse, eu não saberia se estava medindo velocidade ou um erro.
▶ Clique: qualquer divisão. Clique: as provas.

## A imagem na memória
• 1,26 GB por observador a 1024²; 5,03 GB a 2048²
• cada passe traça todos os fótons e guarda os seus observadores
• 1 passe = 4 passes, bit a bit; o preço é o tempo
A imagem fica na memória, um inteiro de 32 bits por pixel. Um observador a 1024², com 300 quadros, ocupa 1,26 gigabyte; a 2048², 5,03.
Quando os observadores não cabem juntos, a execução é feita em passes. Cada passe zera a imagem, traça todos os fótons, copia e salva. E guarda só os seus observadores: um fóton que escapa para uma latitude fora do passe não é registrado. A divisão é equilibrada: quatro observadores com espaço para três viram dois passes de dois.
Como os fótons são os mesmos em todo passe, um passe e quatro passes dão a mesma imagem, bit a bit. O preço é o tempo: a imagem de 2048² precisou de quatro passes no laptop, que tem 8 gigabytes na placa, e traçou os fótons quatro vezes.
E os arquivos são escritos com outro nome, forçados ao disco e só então renomeados: ou estão inteiros, ou não existem.
▶ Clique: o preço.

## Duas precisões
• real é double ou float: um código, quatro binários
• os mesmos fótons; 7,2·10⁻⁴ mudam de pixel, o ruído é 0,14
• as imagens em FP32, as conferências em FP64
Todo o motor é escrito com um tipo, real, que é double ou float conforme uma opção de compilação. O mesmo código-fonte vira quatro binários: CPU e GPU, em 64 e em 32 bits.
Em FP32 os números aleatórios são os mesmos inteiros; só a conta muda. Então os fótons são os mesmos, e a diferença entre as imagens mede só o arredondamento: 7,2 a cada dez mil fótons caem noutro pixel. O ruído de Poisson de um pixel é de 14%: a precisão simples mexe na imagem umas 200 vezes menos do que o próprio ruído.
E na GPU do laptop o FP32 é 16,6 vezes mais rápido. Por isso as imagens são feitas em FP32, e as conferências bit a bit, em FP64.
▶ Clique: os números. Clique: a conclusão.

## O tempo numa thread
• 7,6 a 9,4 milhões de fótons/s numa thread, FP64
• ~120 ns por fóton; 2048² levaria ~21 dias (previsto)
• na GPU do laptop, FP32: 1 h 43 min
Por último, o tempo de referência. Numa thread da CPU do laptop, em FP64, o motor traça de 7,6 a 9,4 milhões de fótons por segundo, conforme o núcleo e o dia: uns 120 nanossegundos por fóton. Numa execução pequena, quase todo o tempo é o dos fótons, e ele cresce linearmente com N. O EP2, na mesma estrela, fazia 5,4 milhões por segundo.
Nesse ritmo, a imagem de 2048², com 1,56 vezes 10¹³ fótons, levaria uns 21 dias numa thread. É uma previsão, a partir da velocidade medida.
Na GPU do laptop, em FP32, ela levou 1 hora e 43 minutos. A parte 4 é como: a mesma função, em milhares de threads.
▶ Clique: a GPU. Clique: a ponte.

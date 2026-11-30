## divisor
• Parte 1 de 6
Parte 1: Introdução. O pedido do professor, do EP2 ao EP4, e as perguntas deste trabalho.

## O projeto
• fótons da superfície aos observadores, por Monte Carlo
• limbo e manchas; várias inclinações; um vídeo
• ponto → direção → observador → repetir
O projeto do professor: calcular, pelo método de Monte Carlo, a imagem de uma estrela com manchas. Lançar fótons da superfície, registrá-los em observadores, e fazer um vídeo da estrela girando.
A estrela tem escurecimento de limbo, é mais escura na borda, e tem manchas. Os observadores estão em várias inclinações. Reparem: os observadores do sul não veem as manchas, porque as três estão no hemisfério norte.
O procedimento tem quatro passos: sortear um ponto na superfície, sortear a direção, registrar o fóton no observador, e repetir até que a imagem tenha uma relação sinal-ruído suficiente.
▶ Clique: o procedimento.

## Do EP2 ao EP4
• EP2: C sequencial, 100², ~10¹¹ fótons por dia
• EP4: C++ e CUDA, 1024² e 2048², 1,56·10¹³ fótons
• quatro perguntas: certo? rápido? escala? custo?
No EP2 eu fiz isso em C, sequencial: imagens de 100 por 100 pixels, uma grade de 50 por 50 observadores, uns 10¹¹ fótons em um dia de computador. E a conclusão do EP2 é a que motiva este trabalho: cada fóton é independente dos outros, então o problema é extremamente paralelizável.
O EP4 leva a mesma física para a GPU. É um motor em C++ e CUDA com duas versões do mesmo código: uma sequencial, que é a referência, e a da GPU. As imagens são de 1024², com 300 quadros, e a maior, de 2048², usou 1,56 vezes 10¹³ fótons em 1 hora e 43 minutos no meu laptop. Medi tudo em duas GPUs: a do laptop e a A30 do IAG.
E o trabalho responde a quatro perguntas: a GPU dá a resposta certa? Quão rápido? Como escala com o número de SMs? E quanto custa uma imagem? As análises, no fim, respondem as quatro.
▶ Clique: o EP4. Clique: as perguntas.

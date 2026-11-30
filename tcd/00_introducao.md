# Introdução {-}

## O projeto {-}

O projeto proposto na disciplina é calcular, pelo método de Monte Carlo, a imagem de uma estrela com manchas na superfície: simular o lançamento de fótons da superfície estelar e o registro desses fótons por observadores, e fazer um vídeo que mostre a estrela girando. Os elementos do problema são a estrela, os fótons e os observadores. Os processos físicos são a emissão dos fótons e o escurecimento de limbo. As configurações são o número de manchas, o seu tamanho e a sua intensidade, e as posições dos observadores.

O procedimento básico, como no enunciado, tem quatro passos:

1. sortear um ponto na superfície da estrela;
2. sortear a direção em que o fóton é emitido;
3. registrar o fóton como visto por um observador;
4. repetir até que a imagem tenha uma razão sinal-ruído suficiente.

## Do EP2 ao EP4 {-}

No EP2 este procedimento foi implementado de forma sequencial, em C, com um orquestrador em Python para rodar e analisar as simulações. Os valores práticos eram imagens de 100 × 100 pixels e uma grade de 50 × 50 observadores, com cerca de $10^{11}$ fótons em um dia de computador. O tempo crescia linearmente com o número de fótons, e a conclusão do EP2 foi a que motiva este trabalho: como cada fóton é independente dos outros, o problema é extremamente paralelizável.

O EP4 leva a mesma física à GPU, com CUDA. O programa foi reescrito como um motor em C++ e CUDA, com duas versões do mesmo código: uma sequencial, numa única thread da CPU, que é a referência, e uma em CUDA, para a GPU. O algoritmo é o do EP2, conferido contra ele (seção 1.10). Um laboratório em Python constrói o motor, roda os experimentos e analisa os resultados. Tudo foi medido em duas GPUs: a do meu laptop (NVIDIA RTX 5070 Laptop, 36 SMs) e a A30 do IAG (56 SMs).

A escala mudou. As imagens medidas têm 1024 × 1024 pixels e 300 quadros por rotação, e a maior imagem feita, de 2048 × 2048 pixels, usou $1{,}56 \times 10^{13}$ fótons em 1 h 43 min no laptop.

## As perguntas deste trabalho {-}

1. **A GPU dá a resposta certa?** A mesma imagem que a referência sequencial: bit a bit quando isso é possível, e estatisticamente quando não é.
2. **Quão rápido?** Fótons por segundo em cada precisão e em cada GPU, e por quê.
3. **Como o tempo escala com o número de SMs?** As leis de Amdahl e de Gustafson medidas, e onde está a parte serial.
4. **Quanto custa uma imagem?** Em fótons, que decidem o ruído e a resolução, e em memória, que decide quantas vezes os fótons são traçados.

## Como este texto está organizado {-}

O capítulo 1 apresenta o modelo físico e o método de Monte Carlo, equação por equação, cada uma com o trecho do código que a implementa e com o resultado que a confere. O capítulo 2 descreve a implementação sequencial, e o capítulo 3, a implementação em CUDA. O capítulo 4 reúne todas as análises: a correção, a velocidade, a ocupação, a escala e os custos. O capítulo 5 conclui.

Cada número deste texto é a saída de um comando do repositório, e o texto diz qual. Os apêndices listam os comandos, o mapa do código e os scripts de pesquisa.

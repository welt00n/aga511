## divisor
• Parte 2 de 6
Parte 2: a estrela. O modelo do enunciado pelo método de Monte Carlo, quantos fótons uma imagem precisa, e a física conferida.

## O princípio de Monte Carlo
• P(x) é uniforme em [0, 1]
• sorteio ξ, resolvo ξ = P(x)
• 5 números por fóton, 6 na penumbra
Tudo começa no princípio fundamental do método de Monte Carlo, que está nos slides do professor.
Se uma variável x tem densidade de probabilidade p(x), a função cumulativa P(x), a integral de p até x, tem uma propriedade especial: ela é uniforme entre zero e um. A probabilidade de P cair num intervalo dP é a mesma de x cair no dx correspondente, e como p é a derivada de P, a densidade de P vale um.
Então, para sortear x, sorteio um número ξ uniforme e resolvo ξ = P(x). No gráfico: valores de ξ igualmente espaçados no eixo vertical viram valores de x que se acumulam no meio, onde a densidade é maior.
A estrela inteira é sorteada assim. Cada fóton usa cinco números aleatórios, ou seis quando nasce numa penumbra, e vamos ver cada um deles.
▶ Clique: o sorteio. Clique: a conclusão.

## Um ponto na superfície
• z = 2ξ₁ − 1, φ = 2πξ₂
• Arquimedes: mesma altura, mesma área
• √((1 − z)(1 + z)): sem cancelamento em FP32
Primeiro passo: o ponto de onde o fóton sai. A estrela tem raio um. Dois números sorteiam o ponto: z = 2ξ₁ − 1, uniforme entre menos um e um, e o azimute φ = 2πξ₂.
Por que z uniforme dá pontos uniformes na esfera? Por um resultado de Arquimedes: a área da fatia da esfera entre z e z + dz é 2πR dz, não importa onde a fatia está. As duas faixas do desenho têm a mesma altura e, por isso, a mesma área: a de perto do polo é mais estreita, mas a superfície ali é mais inclinada.
Um detalhe do código: o raio do anel, a raiz de 1 − z², é calculado como a raiz de (1 − z)(1 + z). Na matemática é igual. Em precisão simples, perto dos polos, 1 − z² perde quase todos os algarismos por cancelamento; o produto não perde.
▶ Clique: o detalhe de precisão.

## O escurecimento de limbo
• I(μ)/I₀ = 1 + aμ; p(μ) ∝ μ I(μ)
• mistura: w·2μ + (1 − w)·3μ², w = 0,6
• √ξ ou ∛ξ: sempre dois números
A direção do fóton. A intensidade depende do ângulo com a normal, pela lei linear do enunciado: I sobre I₀ igual a 1 + aμ, com a = 1. É por isso que o disco é mais escuro na borda.
Quem olha de uma direção inclinada vê a área projetada, então a densidade de μ é proporcional a μ vezes I: μ + aμ².
Normalizada, ela é uma mistura de duas densidades simples, 2μ e 3μ², com pesos w e 1 − w; com a = 1, w = 0,6. Um número escolhe o ramo, outro inverte: μ é a raiz quadrada de ξ, ou a raiz cúbica.
A mistura é exata e usa sempre dois números, e isso vai importar.
▶ Clique: a mistura. Clique: o código. Clique: a conclusão.

## A direção de emissão
• φ′ = 2πξ em torno da normal
• base local: n̂, ê_θ (sul), ê_φ (leste)
• os cossenos diretores do enunciado; ŝ já unitário
Com μ′ sorteado, falta o ângulo em torno da normal: φ′ = 2πξ, uniforme. É o quinto número. Agora é preciso escrever essa direção no sistema da estrela.
No ponto P há uma base local: a normal n̂, a direção para o sul, ê_θ, e a direção para o leste, ê_φ, que no desenho sai do papel. A direção do fóton é μ′ vezes a normal, mais seno de θ′ vezes a combinação de sul e leste que φ′ escolhe. O cone tracejado são todas as direções com o mesmo θ′; φ′ escolhe uma delas.
Em componentes, isso dá exatamente os cossenos diretores u₀, v₀, w₀ do enunciado, termo a termo. No código, o parêntese comum das duas primeiras linhas é uma variável só, radial.
E como a base é ortonormal, o vetor já sai unitário: não preciso normalizar.
▶ Clique: os cossenos diretores. Clique: a nota.

## As manchas
• umbra: não sai · penumbra: sai com 0,6
• teste pela corda: |P − ĉ|² < 2(1 − cos α)
• previsto 0,412227% · medido 0,412228% (+0,80σ)
Terceiro passo: as manchas. Três manchas, postas pela semente, sem se sobrepor: a umbra, de 0,05 radiano, e a penumbra, de 0,10. Na umbra o fóton não sai; na penumbra, sai com probabilidade 0,6, o sexto número.
Para saber se o ponto está na mancha, não calculo ângulo: na esfera de raio um, o quadrado da corda até o centro é 2(1 − cos α), e comparo com esse limite, calculado uma vez.
Uma correção ao meu relatório do EP2: lá está escrito que 0,6 é a probabilidade de descartar. Os dois códigos fazem o contrário: a penumbra deixa passar 60%.
A conferência: a fração bloqueada tem de ser a área das umbras mais 40% das penumbras, 0,412227%. Na imagem de 2048², com 1,56 vezes 10¹³ fótons, foram 0,412228%: a 0,8 sigma.
▶ Clique: a conferência.

## Os observadores
• caixas de mesmo ângulo sólido: Ω = 4π/(N_μ N_φ)
• a estrela não gira: azimute = fase, caixa = quadro
• N_μ = 95 (ímpar ≈ 300/π); a caixa borra ~11 px
Quem vê o fóton. O enunciado divide uma esfera em torno da estrela em caixas de mesmo ângulo sólido: divisões iguais em μ e em φ.
E o truque mais bonito do problema: a estrela não gira no código. Os observadores de uma latitude, em azimutes diferentes, veem a estrela girada. Então as caixas de uma latitude são os quadros do vídeo, e o azimute de escape é a fase da rotação.
▶ Se perguntarem por que 95 caixas: N_μ é o ímpar mais perto de N_φ/π; caixas quadradas no equador, e o equador no centro de uma caixa.
E a caixa borra: a 1024², uns 11 pixels no equador e 105 no polo. É esse borrão que limita a resolução.
▶ Clique: o truque. Clique: N_μ. Clique: o borrão.

## O parâmetro de impacto
• duas rotações: em z por φ, em y′ por 90° − arccos w
• (y″, z″): o ponto no plano do céu
• o pixel: ⌊(y″ + 1)/2 · tamanho⌋
Quinto passo: onde, na imagem, o fóton aparece. O enunciado gira o sistema duas vezes: em torno de z pelo azimute φ, o que leva o observador para o plano x′z′; e em torno de y′ por 90° menos o arco-cosseno de w, o que alinha x″ com o observador. Então y″ e z″ são a posição do ponto de saída no plano do céu: o parâmetro de impacto.
As fórmulas são o código em Fortran do enunciado, linha por linha. No polo a conta dividiria por zero, e o código trata o caso à parte: z″ = −x, y″ = y.
O pixel ficou como exercício: o disco cabe no quadrado de menos um a um, e o pixel é a parte inteira de (y″ + 1)/2 vezes o tamanho, e o mesmo para z″. No desenho, o ponto cai no pixel (5, 6) de um quadro de 8 por 8.
▶ Clique: as fórmulas. Clique: o pixel. Clique: a nota.

## A imagem
• 5 números (6 na penumbra) → 1 pixel
• image[observador][quadro][iy][ix], inteiros de 32 bits
• 5,03 GB a 1024²; 20,1 GB a 2048²
Juntando tudo: um fóton são cinco passos, com cinco números aleatórios, ou seis na penumbra, e o resultado é um pixel de um quadro de um observador. Registrar é somar um a esse pixel, como no image do enunciado.
A imagem é uma pilha de quadros por observador: observador, quadro, linha, coluna. Cada pixel é um inteiro de 32 bits. Para a estrela medida, 1024 por 1024 pixels, 300 quadros e 4 observadores, são 5,03 gigabytes; a 2048², 20,1. Esse número vai voltar: a memória decide quantas vezes os fótons são traçados.
E as contagens são inteiras de propósito: uma soma de inteiros dá o mesmo resultado em qualquer ordem. É isso que vai permitir que a GPU, com milhares de threads somando ao mesmo tempo, dê a mesma imagem da CPU, bit a bit.
▶ Clique: a conclusão.

## Quantos fótons
• Poisson: SNR = √n
• n = N/(N_μ N_φ) · 4/tamanho² · (1 + aμ)/(π(1 + 2a/3))
• 2048²: 14,0 (14,1) no centro, 11,7 (11,7) na borda
Quantos fótons uma imagem precisa? A contagem de um pixel é uma variável de Poisson: se a média é n, o desvio é a raiz de n, e a relação sinal-ruído é a raiz de n.
E n se prevê em três passos: a fração dos fótons que cada caixa recebe, o brilho do disco, e a área de um pixel. Invertendo, sai o N para uma SNR desejada na borda.
É assim que o comando make escolhe N. Para a imagem de 2048² com SNR 10 na borda: 1,565 vezes 10¹³ fótons. No centro, prevista 14,1, medida 14,0. No anel perto da borda, prevista 11,7, medida 11,7.
E a escada de 10⁹ a 10¹³ fótons concorda com a previsão em menos de 0,6% em todos os degraus.
O custo do método fica claro: metade do ruído custa quatro vezes os fótons.
▶ Clique: a fórmula de N. Clique: os números. Clique: a escada. Clique: a conclusão.

## A física conferida
• EP4 × EP2: sem manchas, números independentes
• χ²/gl = 1,0033 em 10 350 pixels (+0,24σ)
• as manchas: pela fração bloqueada
Fechando o capítulo: o EP4 foi escrito do zero; ele reproduz a física do EP2?
Os dois programas usam geradores diferentes, o rand() no EP2 e o Philox no EP4, então os fótons são outros, e as imagens só podem concordar estatisticamente. Os dois simularam a mesma estrela sem manchas, porque cada um sortearia manchas em lugares diferentes. Sem manchas todos os quadros são iguais, então somei os quadros.
Para duas contagens de Poisson com a mesma média, (a − b)² sobre (a + b) vale um em média. Somando nos pixels, o qui-quadrado por grau de liberdade deu 1,0033, em 10 350 pixels: 0,24 sigma de um. Os resíduos, no terceiro painel, são ruído; o histograma é a normal.
Então o EP4 reproduz o EP2 na superfície, no limbo, na direção, nos observadores e no pixel. E as manchas, que ficaram de fora desse teste, bloqueiam exatamente a sua área: 0,412228% dos fótons, contra 0,412227% previstos.
▶ Se perguntarem se dá para repetir: a comparação saiu do código no mesmo dia; desde então a referência é o EP4 sequencial, e o número é o registro dessa última execução.
▶ Clique: a conclusão.

## divisor
• Parte 1 de 4, ~18 min (atrasado: GPUs antes, GRAPE e "por que venceu" numa frase cada)
• de onde vem a GPU; por que o CUDA venceu; onde a gente vai chegar
Parte 1: a introdução. De onde vem a GPU, como ela virou um instrumento científico, e por que o CUDA venceu a corrida dos últimos vinte anos.

## 1948: um dos primeiros programas modernos
• Ulam, 1946: paciência → "jogue e conte"
• nêutrons; o nome: o cassino do tio
• FERMIAC: o carrinho na mão dele (foto)
• ENIAC 12/04/1948: John e Klára
Quero começar não pelos jogos, mas pela ciência. Janeiro de 1946: o matemático Stanisław Ulam, de Los Alamos, quase morre de uma encefalite. Convalescendo, jogando paciência, ele se pergunta: qual a chance de ganhar? A conta exata era impossível. Então ele pensa: e se eu jogar muitas vezes e contar quantas vezes ganho?
Ele leva a ideia a von Neumann, e ela vira o cálculo de nêutrons atravessando a matéria, para as armas e os reatores. O nome, Monte Carlo, foi um código secreto sugerido pelo Metropolis: o tio de Ulam pegava dinheiro emprestado da família para jogar no cassino de Monte Carlo.
Em 1947, enquanto o ENIAC estava sendo mudado de lugar, Fermi usava o FERMIAC: um carrinho de latão que ele empurrava sobre a planta do reator, sorteando a direção e a distância de cada nêutron à mão. As mesmas duas coisas que o EP4 sorteia para cada fóton.
E em 12 de abril de 1948, o ENIAC começou a rodar Monte Carlo: umas 840 instruções, num programa desenhado por John e Klára von Neumann. Klára fez boa parte da programação. É um dos primeiros programas no estilo moderno da história.
Então: o EP3 e o EP4 são exatamente esse método. Sortear, simular, contar. Só que com trilhões de amostras.
▶ Começar pela foto: "este é o Ulam, e isso na mão dele é o FERMIAC".
▶ Clique: o ENIAC. Clique: a frase final.

## GPUs antes das GPUs
• ILLIAC IV: 1 instrução → 64 = o warp
• MPP (NASA): 1 processador por pixel
• CM: Feynman, "a ideia mais idiota"; 5 buffers
• faltava ficar barato
As ideias da GPU são muito mais velhas que a GPU. Nos anos 70, o ILLIAC IV: uma unidade de controle mandava a mesma instrução para 64 processadores ao mesmo tempo. É o que hoje chamamos de warp. Ele foi planejado com 256, construído com 64, e o orçamento foi de 8 para 31 milhões de dólares.
Em 1983, a NASA recebeu o Goodyear MPP: 16 384 processadores numa grade de 128 por 128, um por pixel, para processar imagens do satélite Landsat. Um processador por pixel: é o primeiro kernel que todo mundo escreve.
E em 1985 a Connection Machine: 65 536 processadores de um bit. Richard Feynman foi trabalhar lá. Quando ouviu o plano, disse que era a ideia mais idiota que já tinha ouvido. O primeiro trabalho que deram a ele foi comprar material de escritório. Depois ele calculou, com equações diferenciais, quantos buffers o roteador do chip precisava. Os engenheiros queriam sete; ele disse cinco; e ele estava certo.
Ou seja: tudo isso existia. Faltava ficar barato. E quem deixou barato foram os jogos.
▶ Uma foto aparece por clique: ILLIAC, MPP, Connection Machine. Clique: a frase.

## Astrônomos construíram o seu próprio acelerador
• GRAPE, Tóquio, 1989: só gravidade
• US$ 2 mi contra US$ 50 mi
• Gordon Bell 95 e 96
• o desenho: host + device
E os astrônomos não esperaram. Em 1989, na Universidade de Tóquio, o grupo do Daiichiro Sugimoto, e depois do Jun Makino, começou o GRAPE, de GRAvity PipE: um chip que faz uma coisa só, somar a força gravitacional entre pares de estrelas, para simulações de N corpos.
Em 1995, o GRAPE-4 chegou a um teraflop, por uns 2 milhões de dólares. O ASCI Red, o supercomputador americano de desempenho parecido, custou uns 50 milhões. O GRAPE ganhou o prêmio Gordon Bell em 1995 e em 1996.
E reparem no desenho: um computador comum faz o resto da física e manda as posições; o GRAPE calcula só as forças e devolve. É exatamente o par que vamos usar a aula toda: o host e o device.
▶ Mostrar o desenho primeiro: posições vão, forças voltam. Clique: os preços e os prêmios.

## Por que tudo virou paralelo
• Moore 1965: dobra a cada 2 anos
• Dennard 1974: menor sem esquentar
• log: comparar inclinações, não alturas
• ler de cima: transistores ↑, clock e potência param, núcleos ↑
• ~2005: 3,7 GHz, e ~4 GHz até hoje; núcleos sobem
• velocidade = trabalho ao mesmo tempo
Por que, de repente, todo mundo precisou de paralelismo? Em 1965, Gordon Moore olhou para cinco pontos num gráfico e previu que o número de transistores num chip dobraria a cada ano. Em 1975 ele corrigiu para cada dois anos. E acertou por cinquenta anos. O nome "lei de Moore", aliás, foi dado por outro, o Carver Mead.
Mas o que fazia os programas ficarem mais rápidos sozinhos era outra lei, a de Dennard, da IBM, de 1974: transistores menores gastam proporcionalmente menos energia. Dava para subir o clock sem o chip esquentar mais.
Por volta de 2005 isso acabou: a corrente de fuga não encolhe junto, e os chips ficaram quentes demais. A Intel cancelou um processador inteiro em 2004 por isso. O clock parou de subir: chegou a uns 3,7 GHz em 2005, e até hoje os processadores ficam perto de 4 GHz. O que cresceu foi o número de núcleos.
Cada série tem a sua unidade, entre colchetes, e o eixo é logarítmico: não comparem alturas, comparem inclinações. Uma linha reta subindo é crescimento exponencial; uma linha deitada é estagnação. Leiam o gráfico de cima para baixo. Os transistores, em azul-escuro, continuam subindo: isso é Moore. O clock, em preto, sobe até uns 3,7 GHz em 2005 e para. Por quê? A potência, em laranja, parou junto, perto de 100 watts: mais rápido, o chip esquenta mais do que dá para resfriar. Sem clock mais rápido, um núcleo, em verde, quase para de melhorar. Então, o que fazer com os transistores que continuam chegando? Mais núcleos, em azul-claro, que sobem depois de 2005. E a GPU é esse caminho levado ao extremo: milhares de núcleos simples.
Desde então, a única forma de ficar mais rápido é fazer mais trabalho ao mesmo tempo. E é aí que a GPU entra.
▶ No gráfico: azul-escuro (transistores) sobe sempre; preto (clock) e laranja (potência) param na faixa azul; azul-claro (núcleos) sobe. Apontar a linha de 2005.
▶ Um clique por item.

## Ciência e indústria, juntas
• ciência: Cray-1 (1976), Connection Machine (1985)
• indústria: placas de vídeo, anos 90
• juntas desde 2007
Juntando o que vimos num mapa. O paralelismo nasceu na ciência: o Cray-1, de 1976, fazia uma operação num vetor inteiro de uma vez; a Connection Machine, de 1985, tinha 65 536 processadores simples.
Depois a ideia foi para a indústria, nas placas de vídeo dos anos 90, para desenhar jogos. E a partir de 2007, com CUDA, ciência e indústria andam juntas: o mesmo chip serve a jogos, a inteligência artificial e a supercomputadores.
Então não é bem que "a ciência descobriu a GPU". É uma volta: a ideia saiu da ciência, ficou barata na indústria, e voltou.
▶ Clique: a faixa "juntas, desde 2007".
▶ Clique: CUDA, a plataforma dos últimos 20 anos.

## 1999: milhões de pixels por quadro
• NVIDIA: Denny's 1993; "30 dias de falir"
• "GPU" = marketing (1999)
• pergunta: o que isso pede do hardware?
• vazão, não latência
A NVIDIA foi fundada em 1993, numa mesa de uma lanchonete Denny's, na Califórnia. O primeiro chip apostou em superfícies curvas, e o mercado escolheu triângulos: a empresa quase quebrou. Um contrato com a Sega deu fôlego, e a placa seguinte foi lançada quando só havia dinheiro para mais um mês de salários. Por anos o lema interno foi "estamos a 30 dias de falir".
Em 1999, a GeForce 256. E a NVIDIA inventou não o chip, mas a palavra: definiu "GPU" de um jeito que só a placa dela cumpria. Marketing que deu certo. A própria Sony já chamava o chip do PlayStation de GPU em 1994. O trabalho dela era desenhar milhões de pixels por quadro, sessenta vezes por segundo. E cada pixel é calculado com a mesma conta, sem esperar pelos vizinhos.
Pergunto para vocês: o que esse problema pede do hardware?
Pede muitas unidades simples, em vez de poucas rápidas. O que importa é quantas contas por segundo saem no total, a vazão, e não quanto tempo leva cada uma, a latência.
▶ Perguntar antes de revelar. Esperar uma ou duas respostas.
▶ Clique: o conceito. Quadro: paralelismo de dados; vazão.

## 2001–2006
• shader = um programa por pixel = kernel
• o disfarce: as 4 caixas do desenho
• Ian Buck: Brook → NVIDIA → CUDA
Em 2001 a GeForce 3 trouxe os shaders programáveis: um pequeno programa que roda uma vez para cada pixel. Isso já é o que hoje chamamos de kernel: o mesmo programa, executado para cada elemento.
Os cientistas perceberam e começaram a pegar carona. Para somar dois vetores, você guardava os vetores como texturas, mandava a placa "desenhar" um retângulo do tamanho do resultado, o shader fazia a conta em cada pixel, e você lia os pixels de volta. Funcionava, mas era preciso fingir que tudo era gráfico.
Em 2004, em Stanford, o doutorando Ian Buck criou o BrookGPU, uma linguagem que escondia esse disfarce. A NVIDIA contratou o Ian Buck, juntou ele com o arquiteto John Nickolls, e dali saiu o CUDA.
▶ Percorrer as 4 caixas com o dedo. Clique: Ian Buck. Clique: o conceito.

## 2006–2007: CUDA
• G80 (foto): núcleos iguais em SMs
• CUDA: C, sem fingir gráfico
• a aposta: toda GeForce, +50% de custo
• guardem o SM
Em novembro de 2006 a NVIDIA lançou a G80, que trocou os estágios fixos do pipeline gráfico por núcleos iguais, agrupados em multiprocessadores: os SMs. E introduziu CUDA, que saiu em 2007: programar a GPU em C, sem fingir que é gráfico.
E a aposta: a NVIDIA colocou CUDA em toda GeForce, até na mais barata, mesmo sem nenhum jogo usar. Pelas contas do próprio Jensen Huang, isso aumentou o custo uns 50%, e numa época de crise a empresa chegou a valer uns 1,5 bilhão de dólares. A crise de 2008 também pesou, não foi só o CUDA. Mas o resultado foi que toda placa de jogo vendida virou uma máquina CUDA.
Guardem o SM: ele é a unidade desta aula inteira. Nos dois projetos, comparo um SM com todos.
▶ Clique: a aposta. Clique: o conceito.

## 2008–2010
• FP64 (2008), ECC e caches (Fermi, 2010)
• mantissa = os dígitos: FP32 ≈ 7, FP64 ≈ 16
• unidades FP64 separadas: 2 no laptop, 32 na A30
A ciência pediu duas coisas: precisão dupla, o FP64, que chegou em 2008, e memória confiável e com cache, que veio com a arquitetura Fermi, em 2010.
A mantissa são os dígitos significativos do número, como o 6,674 em 6,674 × 10⁻¹¹. FP32 tem 24 bits de mantissa, uns 7 dígitos decimais; FP64 tem 53, uns 16. É por isso que o Buffon em FP32 trava na sexta casa do π. E as unidades de FP64 são separadas das de FP32: quantas cada chip tem depende de para quem ele é vendido. O nosso laptop tem 2 por SM. A A30 do IAG tem 32. Isso vai voltar no fim, na comparação entre as duas.
▶ Clique: o conceito. Quadro: precisão; hierarquia de memória.

## 2012–2017
• AlexNet 2012: 2 GTX 580, no quarto
• 15,3% contra 26,2%
• tensor cores (2017)
Em 2012, a AlexNet, a rede neural que reabriu a área, foi treinada em duas placas de jogos, duas GTX 580, durante cinco a seis dias, no quarto do Alex Krizhevsky, na casa dos pais dele, com código CUDA escrito à mão. Ela errou 15,3% num concurso de reconhecimento de imagens; o segundo lugar errou 26,2%. A inteligência artificial moderna começou numa placa de jogo, num quarto.
Redes neurais são, no fundo, produtos de matrizes: vazão pura.
Em 2017 vieram os tensor cores, unidades especializadas em produtos de matrizes. A partir daí, o SM é um conjunto de unidades diferentes: FP32, inteiros, FP64 e tensor.
O nosso kernel usa sobretudo inteiros e FP32: o gerador aleatório, que vamos ver, é todo de inteiros.
▶ Clique: o conceito. Quadro: FP32, INT32, FP64, tensor.

## Hoje
• Frontier (foto): 1º exaflop, GPUs
• TOP500: metade com aceleradores
• Brasil: Santos Dumont, 14 PF
• CHIME (foto); Via Láctea; o EP4
Hoje, a Frontier, de 2022, o primeiro supercomputador a passar de um exaflop, é uma máquina de GPUs. Na lista dos 500 maiores do mundo, publicada semana passada, mais da metade usa aceleradores.
No Brasil, o Santos Dumont, do LNCC, em Petrópolis, foi a primeira máquina brasileira a passar de um petaflop, em 2015. Desde 2024 tem GPUs Grace Hopper da NVIDIA e faz 14 petaflops.
E o limite deixou de ser o número de transistores: é a energia por operação. Isso aparece até no nosso laptop. Quando eu uso todos os SMs em FP32, o driver baixa o clock para caber na potência. Medimos: cai de uns 2890 para 2730 MHz.
Na astronomia: o radiotelescópio CHIME, no Canadá, correlaciona 6,6 terabits por segundo em GPUs. Em 2014, a Via Láctea foi simulada com 242 bilhões de partículas em 18 600 GPUs. E transferência radiativa Monte Carlo em CUDA, que é exatamente o EP4.
▶ Clique: o CHIME. Clique: a energia (o clock do laptop).

## Por que o CUDA venceu
• 1 primeiro (OpenCL: 2008)
• 2 barato (placa de jogo)
• 3 a IA (AlexNet)
• 4 código; até a AMD usa "quase CUDA"
Por que o CUDA, e não outra coisa? Quatro razões.
Chegou primeiro: o OpenCL, o padrão aberto, proposto pela Apple e apoiado por todos, inclusive pela NVIDIA, só saiu em dezembro de 2008, quase dois anos depois.
Era barato: rodava em qualquer placa de jogo. Estudante e cientista já tinham uma em casa.
A inteligência artificial chegou, em 2012, quando só ele estava maduro.
E vinte anos de código: bibliotecas, ferramentas, gente treinada. Isso é o que segura uma plataforma. Tanto que a Frontier, que usa GPUs da AMD, é programada principalmente em HIP, que é quase CUDA com outro nome.
O CUDA fez 20 anos semana passada, na conferência de supercomputação. O modelo dele venceu até onde o hardware não é da NVIDIA.
▶ Um cartão por clique. Clique: a frase dos 20 anos.

## De extensão do C a ecossistema
• linguagens, bibliotecas, ferramentas, aplicações
• nós usamos: cuRAND, Nsight Systems
CUDA não é só uma extensão do C. É um ecossistema: linguagens, de C++ a Python; bibliotecas, como cuBLAS e cuFFT; ferramentas de perfil; e aplicações. É isso que faz uma plataforma durar vinte anos.
Em negrito está o que eu usei: o cuRAND, o gerador de números aleatórios dos dois EPs, e o Nsight Systems, com que medi o EP3.
▶ Clique: o conceito.

## A GPU mais nova tem nome de astrônoma
• foto: Vera Rubin no telescópio
• nomes de cientistas; A30 Ampère, laptop Blackwell
• Rubin + Vera: matéria escura
• 1 s de GPU = humanidade 2 h 46 min
Uma curiosidade para astrônomos. Desde 2006, toda arquitetura da NVIDIA tem nome de cientista: Tesla, Fermi, Kepler, Maxwell, e assim por diante.
E a mais nova, de 2026, se chama Rubin, e a CPU que vai junto se chama Vera. Essa da foto. Vera Rubin, a astrônoma que mediu as curvas de rotação das galáxias, a principal evidência da matéria escura. O observatório que leva o nome dela fica no Chile.
As nossas duas GPUs: a A30 do IAG é da arquitetura Ampère, o físico. O meu laptop é Blackwell, de David Blackwell, um estatístico.
E para ter uma ideia da escala: uma placa de jogo de 2022, a RTX 4090, faz uns 82 trilhões de contas por segundo, em precisão simples. Se a humanidade inteira, oito bilhões de pessoas, fizesse uma conta por segundo, levaria duas horas e quarenta e seis minutos para igualar um segundo dessa placa.
E hoje vocês vão ver como se programa uma dessas. Antes, vejam onde a gente vai chegar.
▶ Clique: Rubin. Clique: a escala. Depois, o vídeo da estrela.

## 3,9 trilhões de fótons em 6 minutos
• deixar o vídeo rodar (10 s)
• 3,9·10¹² fótons: quanto tempo?
• 1 SM 3,5 h → 36 SMs 6 min
• EP2 na CPU: 10¹⁰ fótons, 26 min; GPU: 2,2·10¹⁰ em 2,5 s
• 2048²: laptop 1 h 43 (4 passes); A30 1 passe
Antes de continuar, quero mostrar onde a gente vai chegar.
Isto é uma estrela com manchas, girando, vista por sete observadores, dos dois hemisférios. A imagem é 1024 por 1024, com 300 quadros por rotação, e uma relação sinal-ruído de 10.
São 3,9 trilhões de fótons. Quanto tempo isso leva? Num SM da GPU, três horas e meia. Nos 36 SMs do meu laptop, seis minutos.
Para comparar com o que vocês fizeram: no EP2, na CPU, uma imagem de 200 por 200 com dez bilhões de fótons levou 26 minutos. Na GPU, uma imagem de 256 por 256 com vinte e dois bilhões de fótons levou dois segundos e meio.
E a mesma estrela em 2048 por 2048, com quatro observadores: uma hora e quarenta e três minutos no laptop. As imagens somam uns 20 GB e a GPU tem 8, então o programa traça os fótons quatro vezes, guardando um observador por vez: são quatro passes. A A30, com 24 GB, faz um passe só. [A30: se a execução da noite terminou, dizer o tempo medido; se não, pular.]
▶ Deixar o vídeo rodar uma volta em silêncio antes de falar.
▶ Ler as duas caixas: horas, minutos.
▶ Fechar: "como isso é possível é o resto da aula; voltamos aqui no EP4."

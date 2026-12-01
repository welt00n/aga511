## divisor
• Parte 5 de 6
Parte 5: as análises. A ocupação, a escala nas duas GPUs, a imagem de 2048², e o laptop e a A30 lado a lado.

## Como uma medida é feita
• measure: seis perguntas, da validação aos custos
• ≥ 1 s de fótons e ≥ 32 pedaços por thread; 3 repetições
• segundos e ciclos; duas GPUs
Antes dos números, como eles foram feitos. O comando measure faz, numa máquina, seis experimentos: a validação com N grande; a velocidade, em um SM e em todos; o kernel, etapa por etapa e com as variantes de compilação; a ocupação; a escala, forte, fraca e com N; e os custos.
Uma execução só vale como medida se a GPU fica ocupada tempo suficiente e por igual: pelo menos um segundo de fótons, e pelo menos 32 pedaços por thread. Cada ponto é repetido três vezes, e uso a mediana.
E meço em segundos e em ciclos: o clock da GPU muda com o número de SMs em uso, e os ciclos tiram o clock da conta. Tudo nas duas GPUs: o laptop, com 36 SMs, e a A30 do IAG, com 56.
▶ Clique: as regras.

## O guia diz, nós medimos
• guia 2.3.7: ocupação "tão alta quanto possível"
• teste: -maxrregcount 80 → 32; ocupação 0,50 → 1,00
• medir em ciclos
O guia, na seção 2.3.7, diz: é uma boa prática ter a ocupação tão alta quanto possível, porque isso esconde a latência e aumenta o desempenho. E diz que limitar os registradores pode trazer um ganho líquido.
Então testamos. Compilei o kernel limitando os registradores, de 80 até 32. A ocupação sobe de 0,50 até 1,00. E medi a velocidade em ciclos, para o clock não atrapalhar.
Se o guia estiver certo, o kernel fica mais rápido.

## Mais ocupação não é mais rápido
• não
• FP64: igual até 0,67; depois até 10% mais lento
• FP32: o mais rápido é sem limite
No laptop, não. Cada ponto é um limite de registradores: na horizontal, a ocupação que ele dá; na vertical, os ciclos, relativos ao kernel sem limite. A curva só sobe.
Em FP64 fica igual até ocupação 0,67, e depois piora, até 10% mais lento. Em FP32, o mais rápido é sem limite nenhum.
Porque tirar registradores custa instruções: primeiro o compilador recalcula valores em vez de guardá-los, depois derrama para a memória local, que mora na memória da placa. E mais warps só ajudam se o SM fica parado esperando a memória: em FP64, a espera é nas duas unidades de FP64 do SM, e mais warps não criam unidades.
▶ Um clique por item.

## FP64 é 16,6× mais lento
• pico 1 : 64; medido 16,6×
• o kernel também é inteiro (Philox, índices, bins)
• 1 063 NOPs em 2 744 instruções: espera pelas 2 unidades FP64
• a fila é na unidade, não na memória
• pergunta: e na A30?
O laptop tem 2 unidades FP64 contra 128 faixas FP32: a razão de pico é 1 para 64. Mas medimos só 16,6 vezes. Por quê? Porque o kernel não é só FP64: o Philox, os índices e os bins são contas de inteiros, que não mudam com a precisão.
E olhando o código de máquina em FP64: 1 063 instruções NOP em 2 744. São esperas: o compilador faz o warp esperar as duas unidades FP64 terminarem. Isso veio de uma investigação nossa, não do orquestrador.
Por isso a ocupação não ajuda em FP64: a fila é na unidade de cálculo, não na memória.
E na A30, com 32 unidades FP64 por SM?
▶ Clique: a pergunta. Resposta: 1,8 vez, medida (próximo slide e, no fim, o laptop e a A30).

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

## Dois eixos de custo
• tamanho → memória, passes (cada passe traça tudo de novo)
• resolução (quadros, caixas) → fótons, borrão (~11 px; polo 105 px)
• nitidez de pixel: outro algoritmo (fora deste trabalho)
Dois eixos de custo, que é bom separar. À esquerda, o tamanho, pixels vezes quadros vezes observadores vezes 4 bytes, custa memória. As linhas são a memória livre de cada GPU: sete observadores a 1024 já passam da linha do laptop e pedem dois passes, e cada passe traça todos os fótons de novo.
À direita, a resolução, quantos quadros e quantas caixas de inclinação, custa fótons e decide o borrão: a 1024 com 300 quadros, uns 11 pixels de borrão no equador, 105 na caixa do polo. Mais quadros, menos borrão.
Imagens nítidas ao nível do pixel pediriam outro algoritmo. Isso ficou de fora deste trabalho.

## Para onde vai o tempo
• fótons: 216,9 s → 6,0 s (36,3×)
• o resto não encolhe (salvar 5 GB)
• 19,3×
• N = 4·10⁹: pequeno de propósito (1 SM: 4 min)
• imagem de verdade: 1024² → 1,5%; 2048² → 0,35%
Os resultados de Amdahl. Em FP64, com 4 bilhões de fótons e a imagem de 5 GB: os fótons levam 216,9 segundos num SM e 6,0 em 36. 36,3 vezes.
Mas preparar, copiar de volta e salvar 5 GB no disco não encolhem com os SMs.
Então a execução inteira acelera só 19,3 vezes. Mas atenção: 4 bilhões de fótons é pouco para a GPU, de propósito: num SM cada execução leva quatro minutos, e a medida repete cada ponto três vezes. Numa imagem de verdade, a 1024 com SNR 10, são 3,9 trilhões de fótons: 770 segundos de fótons e 11 do resto, 1,5%. A 2048, 0,35%.
A parte serial, salvar a imagem, é fixa: com N pequeno ela pesa; numa imagem de verdade, ela some.
▶ Clique: o resto. Clique: 19,3×. Clique: N pequeno de propósito. Clique: a frase.

## O teste de Amdahl
• azul: fótons, quase ideal · laranja: execução inteira → teto 38×
• verde: em ciclos, sem o clock
• pontilhado: Amdahl, p = 0,974
• à direita: o clock durante os fótons
• FP64 ~2,88 GHz: segundos = ciclos
Azul: os fótons, quase no ideal. Laranja: a execução inteira, curvando para um teto de 38 vezes, quantos SMs houver. O pontilhado é a lei de Amdahl ajustada, com p = 0,974: passa em cima dos pontos. Ninguém passa do teto com esta imagem.
Verde: os fótons medidos em ciclos, o que tira o clock da conta; quase em cima do azul.
À direita, a explicação: o clock durante os fótons. A aceleração em segundos é a em ciclos vezes a razão entre os clocks. Em FP64 o clock fica em uns 2,88 gigahertz, e segundos e ciclos coincidem.
▶ Se perguntarem como passa de 36: 36,1 em ciclos é 36 dentro de 0,3%, a precisão de três repetições, não é superlinear; 36,3 em segundos é 36,1 vezes a razão dos clocks, 2,878 sobre 2,867.
▶ Se perguntarem das quedas em 2 e 3 SMs, em FP64: até 7%, medidas e não investigadas.

## Amdahl em FP32
• FP32, N = 10¹¹ (medido nesta madrugada, 2 repetições)
• ciclos: 36,2× · segundos: 28,8×
• clock 2,77 → 2,20 GHz só com os 36 SMs
• 36,2 × 2,20/2,77 = 28,8: o limite de potência
• execução inteira 18,0×; Amdahl p = 0,981
O mesmo teste em FP32, com 10¹¹ fótons, 25 vezes o N do FP64: num SM, cinco minutos e meio por execução.
Verde, em ciclos: 36,2 vezes em 36 SMs, em cima do ideal. O trabalho escala.
Azul, em segundos: 28,8. À direita, o porquê: até 24 SMs o clock fica em 2,8 gigahertz; com os 36, cai para 2,2. E 36,2 vezes 2,20 sobre 2,77 dá os 28,8. A diferença é toda do clock: em FP32, com todos os SMs, o laptop bate no limite de potência.
A execução inteira, 18 vezes: Amdahl ajustado nos pontos dá p = 0,981, e o ponto de 36 SMs fica abaixo da curva, pelo mesmo clock.
▶ Um clique por item.
▶ Se perguntarem da causa: research/clock_reasons.py, em 22/11: FP32 em 36 SMs ativa o power cap, e o limite varia de 85 a 115 W (Dynamic Boost). Nesta medida a causa não foi registrada; o clock caiu mais que em 22/11 (2,73 GHz com N = 5·10¹⁰).
▶ Se perguntarem do p = 0,980 do próximo slide: o mesmo N, medido em 22/11 só nas duas pontas, com o clock mais alto em 36 SMs; o ajuste de hoje, com todos os pontos, dá 0,981.

## Quanto maior N
• cada ponto: 1 SM e todos, mesmo N → S → p
• p dos fótons: ~0,999, sempre
• p da execução inteira: 0,921 → 0,980 (2·10¹⁰ → 10¹¹); A30 0,911 → 0,986
• cheia: laptop · tracejada: A30
• serial fixa, paralela cresce com N
Quanto maior N, mais perto do ideal. Cada ponto são duas execuções com o mesmo N, uma em um SM e outra em todos; da razão entre os tempos sai o p de Amdahl.
Em azul, o p só do laço dos fótons: 0,999, em qualquer N. Em laranja, o da execução inteira, que inclui salvar a imagem: sobe de 0,921 para 0,980 no laptop, a linha cheia; na A30, a tracejada, de 0,911 para 0,986.
A parte serial, salvar a imagem, é sempre a mesma; a paralela cresce com N. Com mais trabalho por execução, a parte serial pesa menos.
▶ Apontar a linha azul, depois a laranja. Um clique por item.
▶ Se perguntarem por quê: T(1) = S + N/v₁, com S fixo; então p(N) = 1/(1 + S·v₁/N) → 1. Na estrela S ≈ 5,4 s (salvar a imagem), v₁ ≈ 3,1·10⁸/s: prevê 0,922 e 0,983; medido 0,921 e 0,980.

## A mesma estrela em 2048²
• laptop: 1 h 43 min, 4 passes (8 GB)
• A30: 1 passe (24 GB); previsto ~30 min
• em FP32, por fóton, o laptop ganha; a A30 traça uma vez só
• a memória decide quantas vezes traçamos
A mesma estrela em 2048 por 2048. 15,6 trilhões de fótons: 93 minutos de fótons, uma hora e quarenta e três no total, no laptop.
Foram 4 passes: 20 GB de imagem não cabem em 8, e cada passe traça os fótons de novo, guardando só alguns observadores.
A A30 tem 24 GB: um passe só. Esta imagem é em FP32, e em FP32, por fóton, ela é mais lenta que o meu laptop: 8,6 bilhões por segundo, contra 11. Mas faz um passe em vez de quatro. A memória decide quantas vezes temos de traçar os fótons.
Na A30, a previsão é de uns 30 minutos: a execução de lá foi interrompida antes do fim, então é uma previsão, feita com a velocidade medida.
▶ Se perguntarem "e em FP64?": a A30 ganharia duas vezes, 7,2× mais rápida por fóton (4,8·10⁹ contra 0,67·10⁹) e 1 passe em vez de 4.
▶ Clique: a conclusão.

## Mais fótons, imagem mais limpa
• SNR = √(fótons por pixel)
• 10⁹ → 10¹³: SNR na borda 0,19 → 18,7, todos a < 1% do previsto
• manchas a partir de 10¹⁰
• degraus = somas parciais (fluxo por pedaço)
O que os fótons compram. A relação sinal-ruído é a raiz do número de fótons por pixel. De um bilhão a dez trilhões de fótons, a SNR na borda vai de 0,19 a 18,7, cada degrau a menos de 1% do previsto. As manchas aparecem a partir de 10 a 10.
E cada degrau é exatamente o começo do seguinte: são somas parciais. Isso só é possível porque o fluxo aleatório é por pedaço.
▶ Deixar o vídeo rodar uma volta.

## A A30: Amdahl em 56 SMs
• fótons: 48,7× em 56 SMs; em ciclos 55,7×
• à direita: clock 1,44 → 1,26 GHz; 55,7 × 1,255/1,436 = 48,7
• execução inteira: 2,9×, teto ≈ 4
• 0,6 s de fótons contra 13 s de disco (compartilhado: 6 a 35 s)
• cura: N maior
Na A30, os fótons escalam muito bem: 48,7 vezes em 56 SMs, e 55,7 contando ciclos. À direita, a causa da diferença: o clock durante os fótons cai de 1,44 gigahertz num SM para 1,26 com todos. E 55,7 vezes a razão entre os clocks dá exatamente os 48,7: a diferença entre ciclos e segundos é toda do clock.
Mas a execução inteira só fica 2,9 vezes mais rápida. Em 56 SMs, os fótons levam 0,6 segundo, e salvar a imagem no disco do IAG, 13. Esse disco é compartilhado: salvar os mesmos 5 GB levou de 6 a 35 segundos, conforme o que os outros usuários faziam. É Amdahl ao vivo: a parte serial manda.
E a cura não é mais SMs, é mais fótons por execução: o N desta medida foi escolhido para o laptop.
▶ Um clique por item.
▶ Se perguntarem por que o clock cai na A30: lá a causa não foi medida; no laptop, a queda do FP32 é o limite de potência (research/clock_reasons.py).

## O laptop e a A30
• a resposta dos fundamentos: FP64? FP32?
• por SM por GHz: o que um SM faz por ciclo
• FP32: laptop 1,1·10¹⁰ × A30 8,6·10⁹ — o clock
• FP64: A30 4,8·10⁹, 7,2× o laptop
• por SM por GHz: FP32 igual; FP64 10,5×
• a previsão acertou
• FP64: a mesma imagem, bit a bit
Qual das duas ganha? Em FP32, o meu laptop: 11 bilhões de fótons por segundo contra 8,6. Mas por SM por GHz as duas fazem o mesmo: o laptop ganha só no clock, 2,7 GHz contra 1,4.
Em FP64, a A30 é 7,2 vezes mais rápida, e por SM por ciclo faz 10,5 vezes mais: 32 unidades FP64 por SM contra 2. Por isso a razão entre FP32 e FP64 cai de 16,6 para 1,8.
E a imagem em FP64 saiu idêntica, bit a bit, nas duas, com arquiteturas e compiladores diferentes. Em FP32, não.

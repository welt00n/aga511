# Perguntas prováveis, com respostas medidas (apresentação de 2026-12-01)

Cada resposta tem o número e de onde ele sai, e o slide (pelo título) ou a seção do TCD que o mostra. Na aula de 30 minutos, os slides que ficaram de fora estão depois dos extras, em "Fora dos 30 minutos" (Esc mostra todos). "Pesquisa" = um script de `EP4/research/`, com entrada em `docs/research.md`.

## A estrela

**Por que a estrela não gira no código?**
Os observadores de uma mesma latitude, em azimutes diferentes, veem a estrela girada. As N_φ caixas de uma latitude são os quadros do vídeo, e o azimute para onde o fóton escapa é a fase da rotação. *"Os observadores"; TCD 1.6.*

**Por que N_μ é ímpar, e por que 95?**
É o ímpar mais perto de N_φ/π: com Δμ = 2/N_μ igual a Δφ = 2π/N_φ, as caixas ficam quadradas no equador, e com N_μ ímpar o equador cai no centro de uma caixa. 300 quadros → 95. *`options.cu`: `nmu_from_frames`; TCD 1.6.*

**Por que as imagens parecem borradas?**
A caixa do observador tem tamanho: a 1024² e 300 quadros, ~10,7 px na rotação e 10,8 px em latitude no equador, 105 px na caixa do polo. É o borrão das caixas, e não o número de pixels, que limita a resolução. Mais quadros diminuem o borrão, ao custo de mais fótons. *`lab/blur.py`; "Dois eixos de custo"; TCD 1.6, 4.10.*

**A física é mesmo a do EP2?**
Sim: χ²/gl = 1,0033 em 10 350 pixels (+0,24σ), sem manchas, com números independentes (`rand()` no EP2, Philox no EP4). As manchas, que ficaram de fora, conferem pela fração bloqueada: 0,412228% contra 0,412227% previstos (+0,80σ). A comparação, feita pelo laboratório em 22/11, foi refeita em 30/11 com o código atual e deu o mesmo número. *"A física conferida", nos extras; TCD, apêndice D; pesquisa `ep2_comparison.py`; pesquisa `spot_fractions.py`.*

**O relatório do EP2 não dizia que a penumbra descarta com 0,6?**
Dizia, e estava errado: os dois códigos deixam passar 60% (o EP2 descarta quando ξ > 0,6, `EP2/engine/star.c`, linha 97). *"As manchas"; TCD 1.5.*

## Números aleatórios

**Por que Philox, e não o `rand()` do EP2?**
O `rand()` tem estado: cada número sai do anterior, e em milhares de threads ou elas esperam umas pelas outras, ou cada uma tem a sua semente e a imagem muda com o número de threads. O Philox é baseado em contador: o número é uma função do contador e da chave, e qualquer posição sai direto. *"Por que o Philox"; TCD 2.3.*

**Dois pedaços podem usar os mesmos números?**
Não, por construção, e medido. `curand_init(semente, c, 0)` põe o pedaço c nos 64 bits de cima do contador de 128 bits; os sorteios do pedaço contam nos 64 de baixo. Com a chave fixa, o Philox é uma bijeção. Para chegar no vizinho, um pedaço teria de sortear 2⁶⁶ ≈ 7·10¹⁹ números; sorteia no máximo 5 138. Medido em 10⁸ fótons, 102 000 pedaços, até o pedaço 1,5·10¹⁰: nenhum sai da sua subsequência. *"Os pedaços nunca repetem números"; pesquisa `chunk_streams.py`.*

**E são independentes, ou só diferentes?**
Independentes, dentro do ruído. A correlação entre o número i do pedaço c e o do pedaço c + d, para 24 distâncias de 1 a 4096: todas dentro de ±2σ (Σz²/24 = 0,79). Os fótons por pedaço seguem a binomial de fótons independentes (χ²/gl = 0,94; dispersão 1,004 ± 0,005). Na imagem: χ²/gl = 0,990 em 51 899 blocos (nível 6). *"O Philox medido", nos extras; pesquisa `philox_streams.py`.*

**E na ordem em que a GPU usa os números?**
As 32 threads de um warp traçam 32 pedaços lado a lado. Nessa ordem, em 3,4·10⁸ números: equidistribuição, pares, triplas, o máximo de 8 e correlações com atrasos de 1 a 1024. Nenhum teste falha; as triplas deram χ²/gl 2,3σ abaixo de 1, o que em onze testes aparece em uma bateria a cada cinco. *"O Philox medido", nos extras; TCD 3.5.*

**E a qualidade do Philox em si?**
É a dos autores: Salmon, Moraes, Dror e Shaw, *Parallel Random Numbers: As Easy as 1, 2, 3* (SC11, 2011); o resumo diz que os seus geradores baseados em contador passam na BigCrush do TestU01. Uma bateria externa sobre os nossos fluxos não foi feita: pediria baixar o TestU01 e horas de execução. *TCD 3.5, 5.2.*

**Números de 32 bits não se repetem?**
Sim, como em qualquer fonte perfeita: só existem 2³² valores (o efeito do aniversário). Em 6,7·10⁷ números, 521 517 repetições; uma fonte perfeita dá 521 568 ± 722. Blocos de 128 bits nunca se repetem. *Pesquisa `chunk_streams.py`.*

**A uniforme usa só 32 bits. Isso não limita o FP64?**
Não para a estrela: a uniforme é u·2⁻³² + 2⁻³², um degrau de 2,3·10⁻¹⁰ (4,7·10⁻¹⁰ numa coordenada como z = 2ξ − 1), e a menor escala da imagem é um pixel, 2/2048 ≈ 10⁻³ no quadrado [−1, 1]: uns 2·10⁶ degraus por pixel. (Uma conta, não uma medida.) *`random/rng.cuh`.*

## Precisão

**Por que FP64 é só 16,6× mais lento, se a razão de pico é 1:64?**
O kernel não é só FP64: o Philox, os índices e as caixas são inteiros; senos e cossenos usam outra unidade. No código FP64, 1 063 das 2 744 instruções são `NOP`s, 592 delas entre duas instruções FP64: esperas pelas 2 unidades FP64 do SM. A contagem é do código, não do que executa. *"FP64 é 16,6× mais lento que FP32 aqui"; pesquisa `nop_runs.py`.*

**FP32 dá a mesma imagem que a CPU?**
Não bit a bit: 2,98·10⁻⁴ dos fótons mudam de pixel. FP32 contra FP64, com os mesmos fótons: 7,2·10⁻⁴, contra um ruído de Poisson de 0,14 por pixel, 200× maior. Em FP64, GPU = CPU e laptop = A30, bit a bit. *"A validação da estrela"; `parts/validation.json`; `main.py compare`.*

**Por que dois processadores dão os mesmos bits em FP64?**
Os mesmos números aleatórios, contagens inteiras, e as diferenças do último bit (FMA, a biblioteca matemática) quase nunca põem um fóton do outro lado da borda de um pixel: nenhum em 10⁸. Sem FMA, a imagem em FP64 não muda; em FP32, muda. *TCD 3.9.*

## Desempenho

**Por que mais ocupação não é mais rápido no laptop?**
Tirar registradores custa instruções. 80 registradores dão ocupação 0,50; limitando a 40, ela sobe a 1,00, mas o kernel fica 9,7% mais lento, com 344 B derramados por thread. O FP64 está preso nas suas 2 unidades, não na latência. *"Mais ocupação não é mais rápido"; `parts/occupancy.json`.*

**E por que na A30 é?**
A A30 tem 32 unidades FP64 por SM: a fila nas unidades some, e o que limita é a latência, que mais warps escondem. Limitar o FP64 a 72 registradores (ocupação 0,25 → 0,44) dá 14% menos ciclos. *"Na A30, mais ocupação é mais rápido".*

**A estrela em memória constante ou global faz diferença?**
No laptop, não: 0,996× e 1,007× os ciclos. Na A30, em FP64, a global é 9% mais rápida, mas porque o compilador usa 96 registradores em vez de 102 e cabem mais warps (ocupação 0,25 → 0,31): é a ocupação, não a memória. *"Constante ou global?"; `parts/kernel.json`.*

**Qual a diferença entre faixas (lanes) e threads residentes?**
O SM do laptop tem 128 faixas FP32, mas guarda até 1 536 threads (48 warps). As faixas executam; os residentes esperam a vez. Com muitos warps residentes, quando um espera, outro executa. O kernel FP64 cabe com 24 warps por SM: os registradores limitam. *"O lançamento e a ocupação".*

**Como os fótons aceleram 36,3 vezes em 36 SMs, mais que o ideal?**
Não aceleram mais que o ideal. Em ciclos são 36,1 vezes, 36 dentro de 0,3%: cada ponto é a mediana de três repetições, e essa é a precisão delas; não é superlinear. Em segundos, 36,3: é 36,1 vezes a razão dos clocks durante os fótons, 2,878 GHz em 36 SMs contra 2,867 em 1. *"O teste de Amdahl"; `parts/scaling.json` (strong-fp64).*

**Por que o clock cai quando todos os SMs trabalham?**
Potência. Em FP32 com 36 SMs o driver segura o clock pelo limite de potência: de ~2,88 GHz para ~2,73 GHz durante os fótons. Em FP64 o clock fica em ~2,88 GHz. Por isso também medimos em ciclos: 35,3× em segundos, 36,3× em ciclos (FP32). A aceleração em segundos é a em ciclos vezes a razão dos clocks: 36,3 × 2,73/2,81 = 35,3. Na A30, em FP64, o clock cai de 1,44 para 1,26 GHz, e 55,7 × 1,255/1,436 = 48,7: toda a diferença entre ciclos e segundos; lá a causa não foi medida. Com N = 10¹¹ em FP32 (2026-12-01, `strong_large_n.py`), execuções de 11 s em 36 SMs, o clock caiu mais: de 2,77 para 2,20 GHz, e 36,2× em ciclos viraram 28,8× em segundos (36,2 × 2,20/2,77). O limite varia de 85 a 115 W (Dynamic Boost), por isso a queda muda de uma medida para outra. Os três gráficos de Amdahl mostram o clock à direita. *Pesquisa `clock_reasons.py`, `strong_large_n.py`; "O teste de Amdahl", "Amdahl em FP32".*

**Todo número de SMs dá mesmo a mesma imagem?**
Sim: com 10⁸ fótons, a mesma imagem, bit a bit, em 1, 2, 9 e 36 SMs, em FP64 e em FP32. É o que deixa medir a escala sem medir um erro. *"A máscara de SMs"; pesquisa `sm_mask_same_image.py`.*

**Por que o laptop ganha da A30 em FP32?**
Pelo clock: 1,1·10¹⁰ contra 8,6·10⁹ fótons/s, com 2,7 GHz contra 1,4 GHz. Por SM por GHz as duas fazem o mesmo. Em FP64 a A30 ganha 7,2× (4,8·10⁹ contra 0,67·10⁹). *"O laptop e a A30".*

**Por que a execução inteira na A30 só escala 2,9×?**
Por causa do disco. Os fótons escalam 48,7× em 56 SMs; salvar a imagem de 5 GB não escala. E o disco do IAG é compartilhado: salvar levou de 6 a 35 s conforme a hora, e as medidas de 1 e 56 SMs caíram na meia hora mais lenta. No laptop: 4,3 a 4,9 s. O N também foi escolhido para o laptop: na A30 os fótons acabam em menos de um segundo. *"A A30: Amdahl em 56 SMs"; pesquisa `a30_save_noise.py`.*

**E a imagem de 2048² na A30?**
Foi lançada, mas interrompida antes do fim. O tempo dela, ~30 min num passe, é uma previsão, feita com a velocidade medida. *"A mesma estrela em 2048²"; TCD 4.9.*

**Por que p cresce com N?**
A parte serial S é fixa (salvar a imagem, ~5,4 s) e a paralela cresce com N: p(N) = 1/(1 + S·v₁/N) → 1. Prevê 0,922 e 0,983; medido 0,921 e 0,980. *"Quanto maior N"; `parts/scaling.json`.*

**Por que não comparar com a CPU?**
"A GPU inteira contra um núcleo" é a comparação injusta clássica (Lee et al., ISCA 2010). A unidade aqui é o SM. Do mesmo jeito, em FP64, um SM contra um núcleo da CPU do laptop dá 2,0 a 2,4×. (Em FP32 a CPU não foi medida.) *"Uma comparação justa"; TCD 4.12.*

## Escolhas de implementação

**Por que não um histograma em memória compartilhada, como o guia sugere?**
Não cabe: 1024² × 300 quadros × 4 observadores = 1,26·10⁹ contagens (5 GB), e a compartilhada tem ~100 KB. Nem precisa: com 1,26 bilhão de pixels, dois fótons quase nunca disputam o mesmo endereço. E contagens inteiras somam igual em qualquer ordem. *"A imagem é um histograma de fótons".*

**Por que threads persistentes e uma fila de pedaços?**
Um bloco por SM, e cada thread pega um pedaço de 1024 fótons com `atomicAdd` num contador. Quem acaba primeiro pega mais. Isso deixa medir a escala de 1 a 36 SMs com o mesmo lançamento (os blocos fora da máscara leem `%smid` e saem). *"O que roda em paralelo"; "O kernel: três camadas".*

**Por que 4 passes na imagem 2048² do laptop?**
20 GB de imagem não cabem em 8 GB. Cada passe traça todos os fótons de novo e guarda só alguns observadores. Na A30 (24 GB) é um passe. *"A imagem na memória e os passes"; "A mesma estrela em 2048²".*

**Por que não usou o Nsight Compute?**
Ele precisa dos contadores de desempenho da GPU liberados no Windows, uma configuração do driver. Em vez dele: ciclos lidos por SM, o código de máquina (SASS) lido com `cuobjdump`, e variantes compiladas e medidas.

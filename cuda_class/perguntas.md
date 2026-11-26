# Perguntas prováveis, com respostas medidas (aula de 2026-12-01)

Cada resposta tem o número e de onde ele sai. "Pesquisa" = um script de `EP4/research/`, com entrada em `docs/research.md`. Os slides marcados com "extras" estão depois do "Obrigado".

## Números aleatórios

**Dois pedaços podem usar os mesmos números do Philox?**
Não, por construção, e medido. O contador do Philox tem 128 bits. `curand_init(semente, c, 0)` põe o pedaço c nos 64 bits de cima, e os sorteios do pedaço contam nos 64 de baixo. Com a chave (a semente) fixa, o Philox é uma bijeção: contadores diferentes dão saídas diferentes. Para chegar no vizinho, um pedaço teria de sortear 2⁶⁶ ≈ 7·10¹⁹ números. Um pedaço do EP4 sorteia no máximo 5 138; um do EP3, 8 192. Medido em 10⁸ fótons e 102 000 pedaços, até o pedaço 1,5·10¹⁰: nenhum sai da sua subsequência. *Slide 21; pesquisa `chunk_streams.py`.*

**E são independentes, ou só diferentes?**
Independentes, dentro do ruído. A correlação entre pedaços vizinhos (distâncias de 1 a 4096) fica abaixo de 5·10⁻⁵, em 5,4·10⁸ números. Os fótons registrados por pedaço variam como fótons independentes (dispersão 1,004 ± 0,005), e as agulhas que cruzam por pedaço do EP3 também (0,992 ± 0,006). Na imagem: χ²/gl = 0,990 em 51 899 blocos (nível 6). *Pesquisa `chunk_streams.py`; `main.py measure` → `parts/validation.json`.*

**Mas números de 32 bits se repetem?**
Sim, como em qualquer fonte perfeita: só existem 2³² valores (o efeito do aniversário). Em 6,7·10⁷ números: 521 517 repetições; uma fonte perfeita dá 521 568 ± 722. Blocos de 128 bits nunca se repetem. *Pesquisa `chunk_streams.py`.*

**O `curand_uniform_double` usa 32 bits. Isso não limita o FP64?**
Não. Ele usa um único sorteio de 32 bits (conferido no cabeçalho e na GPU), mas o meio passo de deslocamento faz dele uma regra do ponto médio. Contando todos os 2⁶⁴ pares de sorteios, o viés do EP3 em FP64 é +2,8·10⁻¹⁵: 14 casas possíveis. Eu tinha achado que limitava perto de 10⁻¹⁰, e estava errado. *Pesquisa `buffon_precision_floor.py`.*

## Precisão

**Quanto tempo para 7 casas em FP32?**
Nunca. O viés da comparação em FP32 é −1,98·10⁻⁷, calculado exatamente contando todos os 2⁶⁴ pares de sorteios. Ele aparece a 2σ depois de ~6·10¹⁴ agulhas (~90 min de FP32). Em FP64, 7 casas levariam ~24 h (previsão do modelo medido). *Slide 12; pesquisa `buffon_precision_floor.py`.*

**As 6 casas em 53 s / 13,8 min são medidas ou previstas?**
Medidas, em 2026-11-25, com o motor do EP3: FP32, 5,43·10¹² agulhas, 52,0 / 53,1 / 58,1 s; FP64, 5,66·10¹², 830 s. O modelo tinha previsto 50,7 s e 14,3 min. *Pesquisa `buffon_six_decimals.py`.*

**Por que FP64 é só 16,6× mais lento, se a razão de pico é 1:64?**
O kernel não é só FP64: o Philox, os índices e os bins são inteiros; senos e cossenos usam outra unidade. No código FP64, 1 063 das 2 744 instruções são `NOP`s: esperas pelas 2 unidades FP64 do SM. *Slide 31; `parts/speed.json`; pesquisa `nop_runs.py`.*

**FP32 dá a mesma imagem que a CPU?**
Não bit a bit: 2,98·10⁻⁴ dos fótons mudam de pixel, bem abaixo do ruído. Em FP64 a GPU dá a mesma imagem que a CPU, e o laptop a mesma que a A30, bit a bit. *Slides 25–27; `parts/validation.json`; `main.py compare`.*

## Desempenho

**Por que mais ocupação não é mais rápido no laptop?**
Tirar registradores custa instruções. 80 registradores dão ocupação 0,50; limitando a 40, ela sobe a 1,00, mas o kernel fica 9% mais lento, com 344 B por thread derramados para a memória local. FP64 está preso nas suas 2 unidades, não na latência. Na A30, limitar o FP64 a 72 registradores dá 14% menos ciclos. *Slides 28–32; pesquisa `register_sweep.py`, `register_cap_instructions.py`.*

**Qual a diferença entre faixas (lanes) e threads residentes?**
O SM do laptop tem 128 faixas FP32, mas guarda até 1 536 threads (48 warps). As faixas executam; os residentes esperam a vez. Com muitos warps residentes, quando um espera a memória, outro executa: é assim que a GPU esconde latência. O nosso kernel FP64 cabe com 24 warps por SM (os registradores limitam). *Slides de ocupação; `main.py` imprime o lançamento.*

**Por que o clock cai quando todos os SMs trabalham?**
Potência, não os derrames de registradores. Em FP32 com 36 SMs o driver segura o clock pelo limite de potência (`sw_power_cap`, 85–115 W): de ~2,88 GHz num SM para ~1,95–2,7 GHz. Em FP64 o clock fica em ~2,88 GHz, porque as poucas unidades FP64 gastam menos (~57 W). Por isso também medimos em ciclos. *Pesquisa `clock_reasons.py`.*

**Por que o laptop ganha da A30 em FP32?**
Pelo clock: 1,1·10¹⁰ contra 8,6·10⁹ fótons/s, com 2,7 GHz contra 1,4 GHz. Por SM por GHz as duas fazem o mesmo. Em FP64 a A30 ganha 7,2× (4,8·10⁹ contra 0,67·10⁹): tem 32 unidades FP64 por SM contra 2. *Slide 42; `main.py compare`.*

**Por que a execução inteira na A30 só escala 2,9×?**
Por causa do disco. Os fótons escalam 48,7× em 56 SMs; salvar a imagem de 5 GB não escala (1,0×). E o disco do IAG é compartilhado: ao longo da medição, salvar levou de 6 a 35 s conforme a hora, e as medidas de 1 e 56 SMs caíram na meia hora mais lenta (13 s). No laptop o disco é estável: 4,3 a 4,9 s. [sexta: atualizar com a medida em disco local.] *Slide 41; pesquisa `a30_save_noise.py`.*

**Por que p cresce com N?**
A parte serial S é fixa (no EP4, salvar a imagem: ~5,4 s), e a paralela cresce com N: p(N) = 1/(1 + S·v₁/N) → 1. Prevê 0,922 e 0,983; medido 0,921 e 0,980. *Slide 37; `parts/scaling.json`.*

**Por que não comparar com a CPU?**
A comparação "GPU inteira contra um núcleo" é a injusta clássica (Lee et al., ISCA 2010). A unidade aqui é o SM. Do mesmo jeito, um SM contra um núcleo dá 2,0× (FP64) e 23,6× (FP32). *Slide 43.*

## Escolhas de implementação

**Por que não um histograma em memória compartilhada, como o guia sugere?**
Não cabe: 1024² × 300 quadros × 4 observadores = 1,26·10⁹ contagens (5 GB), e a compartilhada tem ~100 KB. Nem precisa: com 1,26 bilhão de pixels, dois fótons quase nunca disputam o mesmo endereço. E contagens inteiras somam igual em qualquer ordem: a imagem sai bit a bit. *Slide 22.*

**Por que a estrela em memória constante?**
Medido: com a estrela em memória global, 0,996× os ciclos em FP64 e 1,007× em FP32, a mesma imagem. Dentro do ruído; a constante fica porque diz o que o dado é: só leitura, o mesmo para todos. *Slide 23; `parts/kernel.json`.*

**Por que threads persistentes e uma fila de pedaços?**
Um bloco por SM, e cada thread pega um pedaço de 1024 fótons com `atomicAdd` num contador. Isso deixa medir Amdahl de 1 a 36 SMs com o mesmo lançamento (os blocos fora da máscara leem `%smid` e saem), e faz qualquer divisão do trabalho dar a mesma imagem. *Slides 8–11, 19–20.*

**Por que 4 passes na imagem 2048² do laptop?**
20 GB de imagem não cabem em 8 GB. Cada passe traça todos os fótons de novo e guarda só alguns observadores. Na A30 (24 GB) é um passe. *Slide 39.*

**Por que não usou o Nsight Compute?**
Ele precisa dos contadores de desempenho da GPU liberados no Windows, uma configuração do driver. Em vez dele: ciclos lidos por SM, o código de máquina (SASS) lido com `cuobjdump`, e variantes compiladas e medidas.

## Os slides extras (depois do "Obrigado")
- **O fio da aula:** a tabela conceito → projeto, se alguém pedir a ligação com a aula passada.
- **Ponte para o EP3:** contar agulhas é uma redução.
- **Onde mora cada coisa:** registradores, constante, global, a fila.
- **Para levar:** o guia, com o nosso código (`cuda_class/deck/guia.html`).

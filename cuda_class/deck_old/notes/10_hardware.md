## divisor
• Parte 2 de 4, ~48 min
• do hardware ao kernel; compilar; cooperar; bits; números aleatórios; memória; ocupação; Amdahl
Parte 2: os fundamentos. Tudo o que os dois projetos usam, subindo do hardware até a lei de Amdahl. Cada conceito com o nosso código como exemplo. Nos projetos, eu não ensino de novo: aponto de volta para cá.

## CPU e GPU
• CPU: controle + cache, uma tarefa rápida (latência)
• GPU: unidades de cálculo, muitas tarefas (vazão)
• laptop: 36 × 128 = 4 608 faixas FP32
• Monte Carlo: milhões de tarefas iguais e independentes
À esquerda, uma CPU: poucos núcleos grandes, e boa parte do chip gasta em controle e em cache. Tudo isso serve para que uma tarefa termine o mais rápido possível: é feita para a latência.
À direita, a GPU: o chip é quase todo unidades de cálculo, agrupadas em SMs. Cada tarefa sozinha é lenta, mas milhares andam juntas: é feita para a vazão. O próprio guia da NVIDIA diz isso: a GPU troca o desempenho de um thread pela vazão total.
No meu laptop são 36 SMs com 128 faixas FP32 cada: 4 608 faixas. E Monte Carlo é o caso perfeito para isso: milhões de tarefas iguais e independentes.

## O que há dentro de um SM
• a GPU = 36 SMs iguais; abrir um
• 4 partições: escalonador + 32 faixas + registradores
• 4 × 32 = 128 faixas; 2 FP64 para o SM inteiro
• warp = 32 threads juntos, 1 por faixa
A GPU do meu laptop são 36 SMs iguais. Vamos abrir um.
Um SM tem quatro partições. Cada uma tem o seu escalonador de warps, que decide qual warp roda agora, 32 faixas que fazem contas FP32 ou de inteiros, cada quadradinho azul é uma faixa, e 16 384 registradores. Quatro vezes 32: 128 faixas por SM. Vezes 36 SMs: 4 608 no laptop.
Uma palavra que vai aparecer o tempo todo: warp. Um warp é um grupo de 32 threads que andam juntos: a mesma instrução, ao mesmo tempo, cada thread numa faixa. Por isso cada partição tem 32 faixas: uma por thread do warp. O escalonador guarda vários warps prontos e, a cada ciclo, escolhe um que não está esperando.
Embaixo, o que é do SM inteiro: só duas unidades FP64, os quadradinhos laranja; os tensor cores, para produtos de matrizes; e a memória L1, rápida, compartilhada pelo SM.
▶ Apontar: a GPU, o SM aberto, uma partição, os 32 quadradinhos, os 2 laranja.

## As nossas duas GPUs
• laptop: RTX 5070, Blackwell, 36 SMs, cc 12.0, 8 GB
• A30 (pituna, IAG): Ampère, 56 SMs, cc 8.0, 24 GB
• FP64 : FP32 = 1 : 64 no laptop, 1 : 2 na A30
As duas GPUs desta aula. A RTX 5070 do meu laptop: Blackwell, 36 SMs, compute capability 12.0, 8 GB de memória. E a A30 do IAG, a máquina se chama pituna: Ampère, 56 SMs, compute capability 8.0, 24 GB.
A linha que importa é a última de baixo: a razão entre FP64 e FP32 é de 1 para 64 no laptop e de 1 para 2 na A30. Vamos ver por quê, olhando um SM de cada.

## Um SM do laptop e um SM da A30
• laptop: 128 FP32, 2 FP64
• A30: 64 FP32, 32 FP64
• 2× FP32 no laptop; 16× FP64 na A30
• pergunta: qual ganha em FP64? E em FP32?
Agora um SM de cada GPU, lado a lado, com as unidades desenhadas na escala.
O SM do laptop tem 128 faixas FP32 e só 2 unidades FP64: é uma placa de jogos, e jogos usam FP32. O SM da A30 tem 64 faixas FP32 e 32 unidades FP64: é uma placa de ciência.
Então o laptop tem o dobro de faixas FP32, e a A30 tem 16 vezes mais FP64. A razão entre FP64 e FP32 é de 1 para 64 no laptop e de 1 para 2 na A30.
Os registradores são os mesmos, 65 536 por SM. E cada SM guarda no máximo um certo número de warps ao mesmo tempo: 48, ou 1 536 threads, no laptop; 64, ou 2 048 threads, na A30. É um limite do hardware, fixo pela compute capability. Quantos cabem de fato depende dos registradores do kernel: isso é a ocupação.
▶ Clique: a conclusão. Apontar as duas fileiras laranja.
▶ Clique: a pergunta "qual ganha em FP64? E em FP32?". Deixar a turma apostar; anotar no quadro. A resposta, medida, vem no EP4.
▶ Se perguntarem "quantos threads por faixa?": uma instrução de um thread por ciclo; mas o SM guarda até 1 536 threads no laptop (12 por faixa) e 2 048 na A30 (32 por faixa), e troca de warp de graça para esconder a espera. O nosso FP64: 6 por faixa no laptop, 8 na A30. Isso é a ocupação.

## Uma GPU nova tem mais SMs
• SMs: 15 → 160 em doze anos
• threads por SM: 2048, parado
• muitos blocos → roda na GPU seguinte
• a unidade é o SM
Uma tabela de uma palestra da própria NVIDIA. De Kepler, em 2012, até Blackwell, o número de SMs foi de 15 para 160. E o tamanho de cada SM, quantos threads ele segura, ficou parado em 2048.
Isso é uma decisão de projeto: o programa escrito para uma GPU roda na seguinte sem mudar nada, desde que ele tenha muito mais blocos do que SMs. A GPU nova só tem mais SMs para distribuir os mesmos blocos.
Por isso, nesta aula, a unidade de aceleração é o SM. É com SMs que eu meço a lei de Amdahl, no EP3 e no EP4.
▶ Um clique por item.
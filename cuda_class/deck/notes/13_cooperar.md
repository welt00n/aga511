## Redução paralela
• somar N números
• distribuição → parciais → árvore → resultado final
• serial N passos; paralelo N/p + log₂ p
• metade dos threads para a cada nível
O exemplo prático que o roteiro do professor pede: a redução paralela, somar N números.
Distribuição: cada thread pega o seu número. Combinação em árvore: a cada passo, metade dos threads soma o valor de um vizinho. No fim, um thread tem a soma do bloco, e faz um atômico no total.
Serialmente são N passos. Em paralelo, N sobre p mais log de p. E reparem no cinza: a cada nível metade dos threads para. É a limitação da redução, e o motivo de a árvore ser curta.
▶ Um clique por nível. No fim, o atomicAdd.

## A redução em CUDA
• memória compartilhada (do bloco)
• __syncthreads() por nível
• só sincroniza dentro do bloco; ~100 KB por SM
O mesmo desenho, em código. O vetor parcial está na memória compartilhada, que é do bloco. Depois de cada nível, um __syncthreads, para que todos terminem antes do próximo passo.
Duas limitações: __syncthreads só sincroniza dentro de um bloco; entre blocos, o guia é explícito, não há mecanismo. E a memória compartilhada é pequena, uns 100 KB por SM.
▶ Cliques: compartilhada, distribuição, árvore, atômico.

## Quando todos escrevem no mesmo lugar
• corrida: os dois leem 5, os dois escrevem 6
• atomicAdd: ler-somar-escrever indivisível, na L2
• Buffon: 1 atômico por thread; estrela: 1 por fóton, em bilhões de pixels
O que acontece quando vários threads escrevem no mesmo lugar? À esquerda, sem atômico: os dois threads leem 5, os dois somam 1, os dois escrevem 6. Uma soma se perdeu. É uma condição de corrida.
O atomicAdd faz ler, somar e escrever como uma operação indivisível, na cache L2. No mesmo endereço, os atômicos fazem fila; em endereços diferentes, andam em paralelo.
O Buffon soma em registrador e faz um atômico só por thread. A estrela faz um por fóton, mas em bilhões de pixels diferentes, então quase nunca há fila.
▶ Clique: o atomicAdd. Clique: a nota.

## Os padrões paralelos
• map, reduce, scan, histogram, sort
• reduce: log₂ N passos com N/2 threads
• muitos jeitos de fazer; cada um custa
• bibliotecas: CUB, Thrust, cuda.cooperative
• nós: cuRAND, cuda_fp16, o runtime; o resto à mão
Quase todo programa paralelo é feito de poucos padrões. Map: a mesma função em cada elemento, que é cada agulha e cada fóton. Reduce: somar tudo, que é contar as agulhas que cruzam. Com N sobre 2 threads, a árvore faz isso em log de N passos, em vez de N. Scan: todas as somas parciais. Histogram: contar por caixa, que é a nossa imagem. E sort.
E não tem um jeito só de fazer cada um: árvore, somas parciais em cada thread, atômicos. Cada jeito tem um custo diferente, e escolher é parte do trabalho.
Na prática, existem bibliotecas prontas: o CUB tem esses padrões para um warp, um bloco ou a GPU inteira; o Thrust é o equivalente da biblioteca padrão do C++; e em Python tem o cuda.cooperative.
Nos nossos EPs, usamos o cuRAND no device, o cuda_fp16 no EP3, e o runtime do CUDA. A redução e o histograma, nós escrevemos: cada thread soma em registrador, e um atômico junta. Daqui a pouco, nos projetos, vocês vão ver por quê.
▶ Um clique por item.

## E se houver mais elementos que threads?
• grid-stride loop: passo = blockDim.x · gridDim.x
• divisão fixa: o thread k faz k, k + passo, …
• EP3/EP4: divisão dinâmica, uma fila
O kernel mínimo lança um thread por elemento. Mas e se houver mais elementos que threads? O padrão, que o guia mostra, é o grid-stride loop: um grid do tamanho da GPU, e cada thread anda de passo em passo, onde o passo é o número total de threads.
Aqui a divisão é fixa: o thread k faz o elemento k, depois k mais o passo, e assim por diante.
No EP3 e no EP4 a divisão é dinâmica: uma fila. Quem termina antes pega mais. Isso importa quando cada elemento custa um tempo diferente, como um fóton que bate numa mancha.
▶ Cliques: o passo, o laço. Clique: grid-stride. Clique: a fila.

## Os blocos vão inteiros
• guia 1.2.2.1: um bloco, um SM; qualquer ordem
• inteiro: __syncthreads precisa de todos vivos
• a API escolhe o bloco que cabe inteiro: 24 warps
• pergunta: bloco 0 escreve uma flag, bloco 1 espera. Funciona?
O guia é bem claro: todos os threads de um bloco rodam num único SM, os blocos rodam em qualquer ordem, e não há garantia de escalonamento entre eles.
Por que o bloco vai inteiro? Porque os threads dele podem chamar __syncthreads, e para isso precisam estar todos vivos ao mesmo tempo. Por isso a API de ocupação escolhe um bloco que caiba inteiro: no EP4 em FP64, no laptop, com 80 registradores cabem 24 warps no SM, e o bloco tem exatamente 24, um por SM. A conta vem na ocupação.
Uma pergunta: o bloco 0 escreve uma flag, e o bloco 1 fica esperando por ela. Funciona?
▶ Cliques: inteiro, 24 warps, qualquer ordem. Clique: a pergunta.
▶ Resposta: depende da ordem; se o bloco 1 ocupar o lugar e ficar esperando, o 0 nunca entra e a GPU trava. Nos EPs, os blocos só se falam por atômicos que nunca esperam.

## Threads persistentes
• API de ocupação → lançar exatamente o que cabe
• CS149: "persistent threads"; o risco: supor todos juntos
• lançamento cooperativo: todos entram, ou falha (guia 4.4.8)
• uma leva só → a máscara mede de fato n SMs
Este é o código real do lançamento. A API de ocupação do CUDA diz quantos threads cabem por bloco e quantos blocos por SM; e eu lanço exatamente o que cabe.
Em Stanford, no curso CS149, isso se chama persistent threads. E eles apontam o risco: o código supõe que todos os blocos rodam ao mesmo tempo, e CUDA não promete isso.
A nossa garantia é o lançamento cooperativo. O guia diz que ele é atômico: se a chamada funciona, todos os blocos entram juntos; se não cabem, ela falha. Com uma leva só, cada SM recebe exatamente os seus blocos, e a máscara mede de verdade n SMs.
▶ Cliques no código: ocupação, lançamento, máscara, fila. Depois, um por item.

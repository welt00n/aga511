## Compilar: do .cu
• nvcc separa: host → g++; device → PTX → SASS
• compute capability = versão do SM: 12.0 e 8.0
• PTX: virtual, JIT; SASS: real; fatbin: os dois
• nós: direto para a GPU da máquina
Como um arquivo .cu vira código na GPU? O nvcc separa o arquivo em dois. O código do host vai para o compilador C++ normal. O código do device vira primeiro PTX, que é um assembly virtual, e depois o ptxas transforma o PTX em SASS, o código de máquina de verdade daquela GPU.
Cada GPU tem uma compute capability, que é a versão do SM. O meu laptop é 12.0, a A30 é 8.0. O SASS só roda naquela família. O PTX pode ser compilado pelo driver na hora, para uma GPU mais nova. O executável pode levar os dois, num fatbin.
A nossa escolha foi compilar direto para a GPU da máquina, com -arch=native. Na pituna, o nvcc é velho, 11.5, e não conhece essa opção: o orquestrador pergunta ao driver qual é a compute capability e passa sm_80. Sem PTX e sem compilação na hora: o que roda é exatamente o que foi compilado e medido.
▶ Um clique por item.

## Lendo o binário
• -Xptxas -v: registradores, pilha, derramamentos
• cuobjdump -sass: as instruções de verdade
• 80 no laptop, 102 na A30: o compilador decide
Dá para ler o que o compilador fez. Com -Xptxas -v ele imprime, para cada kernel, quantos registradores cada thread usa, a pilha, e se derramou alguma coisa para a memória. O nosso kernel em FP64, no laptop: 80 registradores, nada derramado. O orquestrador guarda esse relatório a cada compilação.
E com o cuobjdump a gente vê as instruções de máquina de verdade: 2 744 no kernel FP64, das quais 1 063 são NOPs, esperas. Isso volta no EP4.
Na tabela: o mesmo código pede 80 registradores no laptop, 96 se o CUDA 13 compila para a A30, e 102 com o compilador da pituna. Quem decide é o compilador, para cada GPU. E os registradores decidem quantos warps cabem num SM, que é a ocupação, daqui a pouco.
▶ Clique: a conclusão.

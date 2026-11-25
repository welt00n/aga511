## O modelo de memória
• perto do thread: rápida e pequena
• no SM: registradores, compartilhada · fora: global, constante (DRAM)
• registradores (thread), compartilhada (bloco), global (todos), constante (todos, só leitura)
• EP4: fóton, estrela, imagem
A regra geral: quanto mais perto do thread, mais rápida e menor. E onde cada uma fica: os registradores e a memória compartilhada estão dentro do SM, no chip; cada bloco mora num SM e usa as desse SM. A global e a constante ficam fora dos SMs, na memória da GPU, a DRAM, os 8 GB do laptop, passando pela cache L2; a constante tem ainda uma cache pequena em cada SM. Registradores são de um thread. A memória compartilhada é de um bloco. A global é de todos, tem gigabytes, e custa centenas de ciclos. A constante é de todos, só para leitura.
▶ Clique: o EP4. O fóton vive em registradores, a estrela em memória constante, a imagem em memória global.

## A tabela do guia, com uma coluna nossa
• fóton: 80 registradores (FP64)
• local: 40 bytes de pilha, 0 derramados
• compartilhada: não usamos
• global: imagem de 5 GB; constante: estrela de 18 KB
Esta é a tabela 1 do guia, com uma coluna a mais: o que o EP4 guarda em cada espaço. Os números vêm do orquestrador.
O fóton ocupa 80 registradores por thread, em FP64. Na memória local, 40 bytes de pilha, nada derramado. A memória compartilhada não usamos: a imagem não cabe. Na global, a imagem de 5 gigabytes, a fila e as somas. E na constante, a descrição da estrela: 18 mil bytes.
▶ Clique: "local" é o escopo, não o lugar: fica na memória do device, com a latência da global.
▶ Clique: é para lá que vão os derramamentos, na ocupação.

## CUDA: os projetos
• a segunda parte: os dois EPs
• semana passada: história e fundamentos · hoje: as decisões e as medidas
Boa tarde. Semana passada a gente viu de onde vem a GPU e os fundamentos de CUDA. Não deu tempo dos projetos, então hoje é a vez deles: o EP3, a agulha de Buffon, e o EP4, a estrela.
▶ Ligar o relógio do tablet com o primeiro ▶.

## Roteiro
• 4 partes: recapitulação, EP3, EP4, conclusão
• o que não é trivial, ligado ao fundamento
Hoje são quatro partes. Uma recapitulação rápida dos fundamentos, o EP3, o EP4, e a conclusão.
Em cada projeto eu não vou mostrar o trivial: vou mostrar as decisões que não são óbvias, cada uma ligada a um fundamento da semana passada, e o que eu medi.
▶ Não ler a lista. Apontar as quatro partes.

## divisor
• Parte 1 de 4, ~3 min
• recapitular, não reensinar
Parte 1: uma recapitulação rápida. Só os fundamentos da semana passada que os projetos usam.

## Onde paramos
• SM, warp · kernel, índice, threads persistentes
• redução, atômicos, a fila
• Philox, um fluxo por pedaço
• memória, ocupação · Amdahl, Gustafson
Onde paramos. Seis ideias da semana passada, que hoje vão aparecer o tempo todo.
O SM: a unidade da GPU, 36 no meu laptop, 56 na A30, cada um com 4 partições de 32 faixas; e o warp, 32 threads que andam juntos.
O kernel: um programa escrito para um thread e lançado em milhares; o índice de cada thread, os blocos, e os threads persistentes.
Cooperar: a redução, os atômicos, e a fila de pedaços, onde quem termina antes pega mais.
Números aleatórios: o Philox, um contador em vez de um estado, e um fluxo por pedaço.
Memória e ocupação: onde cada dado mora, e os registradores decidindo quantos warps cabem.
E Amdahl: a parte serial é o teto, e com N maior o p cresce.
Nos projetos, cada slide tem no canto uma setinha dizendo de qual dessas ideias ele vem.
▶ Ler os cartões rápido; é recapitulação, não aula nova.


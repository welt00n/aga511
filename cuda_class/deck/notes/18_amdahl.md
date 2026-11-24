## A lei de Amdahl, com SMs
• S(n) = 1 / (s + p/n); teto 1/s
• n = SMs (a máscara)
• a pergunta: qual é a parte serial de um programa de GPU?
Amdahl vocês conhecem: S de n é 1 sobre s mais p sobre n, e o teto é 1 sobre s, quantos processadores houver. No desenho, com s igual a 0,1, o teto é 10.
A novidade aqui é que n são SMs, graças à máscara de SMs, que vamos ver no EP3. E a pergunta que importa: o que é a parte serial de um programa de GPU?

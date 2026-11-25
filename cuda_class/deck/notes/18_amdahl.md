## A lei de Amdahl, com SMs
• S(n) = 1 / (s + p/n); teto 1/s
• n = SMs (a máscara)
• a pergunta: qual é a parte serial de um programa de GPU?
Amdahl vocês conhecem: S de n é 1 sobre s mais p sobre n, e o teto é 1 sobre s, quantos processadores houver. No desenho, com s igual a 0,1, o teto é 10.
A novidade aqui é que n são SMs, graças à máscara de SMs, que vamos ver no EP3. E a pergunta que importa: o que é a parte serial de um programa de GPU?

## Escala forte e escala fraca
• forte (Amdahl): o mesmo N, mais SMs → teto 1/s
• fraca (Gustafson): N cresce com os SMs → s + p·n
• duas perguntas diferentes: mais rápido × maior
• os EPs medem as duas
Há duas maneiras de perguntar quanto um programa escala.
A escala forte é a de Amdahl: o mesmo problema, o mesmo N, em mais SMs. Quanto mais rápido fica? Aí a parte serial impõe o teto, 1 sobre s.
A escala fraca é a de Gustafson, de 1988: o problema cresce junto com a máquina, cada SM com a mesma quantidade de trabalho. Aí a pergunta é outra: quanto problema maior eu resolvo no mesmo tempo? A aceleração é s mais p vezes n, e não tem teto, se a parte serial não crescer.
Gustafson mostrou isso em Sandia, com mil e vinte e quatro processadores: acelerações de umas mil vezes, em problemas reais, porque eles cresciam com a máquina.
No EP4 eu meço as duas. E vai aparecer a lição: quando a parte serial pesa, a cura não é mais SMs, é mais trabalho por execução.
▶ Clique: Gustafson. Clique: a nota.

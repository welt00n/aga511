## Extras
• só para perguntas
Estes slides saíram da apresentação. Ficam aqui para responder perguntas.

## O fio da aula
• cada linha: uma ponte
• exemplo: o SM nasce em 2006 → por dentro → unidade de toda aceleração
• voltamos aqui no fim
Esta tabela vocês já viram: é o mapa das pontes. Cada linha é um conceito: onde ele nasceu na história, onde eu o expliquei semana passada, e onde ele aparece medido num dos projetos. As duas primeiras colunas já atravessamos; hoje é a terceira.
Um exemplo: o SM, o multiprocessador. Ele nasce em 2006, com a G80. Semana passada vimos o que há dentro dele. E hoje ele vira a unidade de toda aceleração que eu meço: um SM contra trinta e seis SMs.
Não vou ler a tabela agora. Vamos voltar a ela no fechamento, e aí cada linha vai fazer sentido.
▶ Escolher uma linha (o SM) e contar a ponte inteira, como exemplo.

## Ponte para o EP3
• pergunta: contar agulhas que cruzam = que operação?
• resposta: uma redução
Antes de começar, uma pergunta. O Buffon conta quantas agulhas cruzam uma linha. Que operação é essa, do que vimos até agora?
É uma redução. Cada thread soma as suas agulhas em registrador, e um atômico junta tudo no fim.
▶ Ler a frase e esperar respostas. Clique: a resposta.

## Onde mora cada coisa
• estrela: constante · fóton: registradores
• imagem: global, 1 atômico por fóton
• fila: 1 atômico por pedaço
A memória, dos fundamentos, aplicada. A estrela fica em memória constante, lida por todos. Cada fóton vive nos registradores do seu thread. A imagem fica na global, e cada fóton faz um atômico nela. E a fila de pedaços faz um atômico por pedaço.

## Para levar
• o guia, com o nosso código: 4 seções
• cada uma: seção do guia, código, número, comando
O material para levar: o guia, com o nosso código. As quatro partes do guia que usamos hoje, cada uma com a seção para citar, o nosso código, o nosso número medido, e o comando que o reproduz.
▶ Mostrar onde está: o repositório.

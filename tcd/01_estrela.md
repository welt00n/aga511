# A estrela: o modelo e o método de Monte Carlo

Este capítulo segue o enunciado do professor (AGA0511, 2026) passo a passo. Cada equação vem acompanhada do trecho de código que a implementa e do resultado que a confere. O código da física está todo em `EP4/engine/physics/photon.cuh` e `scene.cu`.

A figura 1 mostra aonde o capítulo chega: a estrela de 2048², vista pelos quatro observadores, do equador ($i = 90°$) até perto do polo ($i = 8°$). O disco é mais escuro na borda (seção 1.3), as três manchas têm umbra e penumbra (seção 1.5), e cada observador vê a estrela de uma inclinação (seção 1.6).

![A estrela simulada a 2048², com 300 quadros por rotação e SNR 10 na borda ($N = 1{,}565 \times 10^{13}$ fótons): o quadro 0 de cada um dos quatro observadores. As inclinações são as dos centros das caixas: o observador pedido no polo cai na caixa do polo, centrada em $8°$. Ali as manchas aparecem esticadas na vertical: é o borrão dessa caixa, a mais larga em $\theta$ (seção 1.6).](figures/estrela_2048.png){width=100%}

## O método de Monte Carlo

Seja um processo físico descrito por uma variável $x$ no intervalo $[a, b]$, com densidade de probabilidade $p(x)$: $p(x)\,dx$ é a probabilidade de $x$ cair entre $x$ e $x + dx$. A função cumulativa
$$P(x) = \int_a^x p(x')\,dx', \qquad 0 \le P \le 1,$$
tem uma propriedade que é a base do método. A probabilidade de $P$ cair em $[P, P + dP]$ é a mesma de $x$ cair em $[x, x + dx]$, isto é, $\wp(P)\,dP = p(x)\,dx$. Como $p(x) = dP/dx$, segue que $\wp(P) = 1$: **os valores de $P$ são uniformes em $[0, 1]$**. Para sortear um valor $x_s$, basta então sortear um número $\xi$ uniforme em $[0, 1]$ e resolver
$$\xi = P(x_s) = \int_a^{x_s} p(x)\,dx.$$

Este é o princípio fundamental do método de Monte Carlo, ou método da transformação inversa (figura 2). Todas as variáveis da estrela são sorteadas assim. Os números $\xi$ vêm de um gerador de números aleatórios (seção 2.3), e cada fóton consome cinco deles, ou seis quando nasce numa penumbra.

![A transformação inversa. Cada $\xi$ uniforme em $[0, 1]$ é levado pela curva $P(x)$ a um valor $x_s$. Valores de $\xi$ igualmente espaçados dão valores de $x$ mais juntos onde $P$ sobe mais depressa, isto é, onde $p(x)$ é grande. A curva, $P(x) = 3x^2 - 2x^3$, é só um exemplo.](figures/diagrama_inverse.png){width=58%}

## Um ponto na superfície

A estrela tem raio $R = 1$, sem perda de generalidade. Dois números sorteiam o ponto de emissão:
$$z_e = 2\xi_1 - 1, \qquad \phi = 2\pi\xi_2, \qquad x_e = \sqrt{1 - z_e^2}\,\cos\phi, \qquad y_e = \sqrt{1 - z_e^2}\,\sin\phi.$$

Sortear $z$ uniforme dá pontos uniformes na esfera por causa de um resultado de Arquimedes: a área da zona esférica entre $z$ e $z + dz$ é $2\pi R\,dz$, independente de $z$. Fatias de mesma altura têm a mesma área (figura 3), então a densidade é uniforme em $z$, e uniforme em $\phi$ por simetria.

![O resultado de Arquimedes. Duas zonas de mesma altura $\Delta z$, uma no equador e outra perto do polo, têm a mesma área, $2\pi R\,\Delta z$: a do polo é mais estreita, mas mais inclinada. Por isso $z$ uniforme dá pontos uniformes na esfera.](figures/diagrama_zones.png){width=55%}

```cpp
template <typename Rng>
static inline HD SurfacePoint sample_surface_point(Rng *rng) {
    real z = 2 * uniform(rng) - 1;
    real phi = TWO_PI * uniform(rng);
    SurfacePoint point;
    point.ring_radius = sine_from_cosine(z);
    point.cos_phi = real_cos(phi);
    point.sin_phi = real_sin(phi);
    point.position.x = point.ring_radius * point.cos_phi;
    point.position.y = point.ring_radius * point.sin_phi;
    point.position.z = z;
    return point;
}
```

O raio do anel, $\sqrt{1 - z^2}$, é calculado como $\sqrt{(1 - z)(1 + z)}$ (a função `sine_from_cosine`). As duas formas são iguais na matemática, mas não em ponto flutuante: perto dos polos, $1 - z^2$ em precisão simples perde quase todos os algarismos por cancelamento, e o produto não perde.

## O escurecimento de limbo

A intensidade emitida depende do ângulo $\theta$ entre a direção de emissão e a normal à superfície. A aproximação linear usada no enunciado é
$$\frac{I(\mu)}{I_0} = 1 + a\mu, \qquad \mu = \cos\theta,$$
em que $a$ controla a intensidade do efeito ($a = 1$ em todas as simulações deste trabalho). A radiação na direção normal é mais intensa do que a radiação quase tangente, e por isso o disco é mais escuro na borda.

Para sortear a direção, é preciso a densidade de probabilidade de $\mu$. A energia que um elemento de área $dA$ emite no ângulo sólido $d\Omega$ em torno de uma direção que faz ângulo $\theta$ com a normal é proporcional a $I(\mu)\cos\theta\,dA\,d\Omega$: quem olha nessa direção vê a área projetada $dA\cos\theta = dA\,\mu$. Com $d\Omega = d\mu\,d\phi'$, $\phi'$ uniforme e $\mu \in [0, 1]$ (só o hemisfério de fora), a densidade de $\mu$ é
$$p(\mu) \propto \mu\,I(\mu) = \mu + a\mu^2.$$

Normalizando com $\int_0^1 (\mu + a\mu^2)\,d\mu = \tfrac{1}{2} + \tfrac{a}{3} = \tfrac{3 + 2a}{6}$:
$$p(\mu) = \frac{6}{3 + 2a}\,(\mu + a\mu^2) = \underbrace{\frac{3}{3 + 2a}}_{w}\,(2\mu) + \underbrace{\frac{2a}{3 + 2a}}_{1 - w}\,(3\mu^2).$$

Separada assim, $p(\mu)$ é uma **mistura** de duas densidades normalizadas em $[0, 1]$, $2\mu$ e $3\mu^2$, com pesos $w$ e $1 - w$. Pela lei da probabilidade total, pode-se primeiro escolher a componente e depois sortear $\mu$ dela. Cada componente se inverte em uma linha: para $2\mu$, $F_1(\mu) = \mu^2$, então $\mu = \sqrt{\xi}$; para $3\mu^2$, $F_2(\mu) = \mu^3$, então $\mu = \sqrt[3]{\xi}$. Com $a = 1$, $w = 0{,}6$ (figura 4).

![A densidade de $\mu = \cos\theta$ com $a = 1$, separada nas suas duas componentes: $w \cdot 2\mu$, em azul, e $(1 - w) \cdot 3\mu^2$, em laranja, com $w = 0{,}6$. As emissões rasantes ($\mu \to 0$) são raras, e as normais ($\mu \to 1$), as mais prováveis.](figures/diagrama_mixture.png){width=58%}

```cpp
template <typename Rng>
static inline HD real sample_emission_mu(const Scene *scene, Rng *rng) {
    real xi_mu = uniform(rng);
    real xi_branch = uniform(rng);
    return xi_branch < scene->linear_branch_probability ? real_sqrt(xi_mu) : real_cbrt(xi_mu);
}
```

O peso $w$ é calculado uma vez, ao preparar a estrela: `linear_branch_probability = 3 / (3 + 2a)` em `scene.cu`. A derivação da mistura é a do relatório do EP2 (Silva, 2026). O enunciado sugere também o método da rejeição. A mistura tem duas vantagens: é exata, e usa sempre exatamente dois números. Assim, todo fóton consome um número fixo de sorteios, o que importa para os fluxos de números aleatórios do capítulo 3.

## A direção de emissão

Com $\mu'$ sorteado, o ângulo azimutal em torno da normal é uniforme: $\phi' = 2\pi\xi$. Falta escrever a direção no sistema $(x, y, z)$ da estrela. No ponto $P$, com $r = \sqrt{1 - z^2}$, três vetores unitários formam uma base local (figura 5):
$$\hat n = (r\cos\phi,\; r\sin\phi,\; z), \qquad \hat e_\theta = (z\cos\phi,\; z\sin\phi,\; -r), \qquad \hat e_\phi = (-\sin\phi,\; \cos\phi,\; 0),$$
a normal, a direção para o sul e a direção para o leste. A direção do fóton é
$$\hat s = \mu'\,\hat n + \sin\theta'\,(\cos\phi'\,\hat e_\theta + \sin\phi'\,\hat e_\phi), \qquad \sin\theta' = \sqrt{1 - \mu'^2}.$$

![A base local no ponto de emissão $P$: a normal $\hat n$, o sul $\hat e_\theta$ e o leste $\hat e_\phi$, que sai do papel. A direção $\hat s$ do fóton faz o ângulo $\theta'$ com a normal e gira em torno dela pelo azimute $\phi' = 2\pi\xi$, no cone tracejado.](figures/diagrama_basis.png){width=55%}

Em componentes, são exatamente os cossenos diretores do enunciado:
$$\begin{aligned}
u_0 &= -\sin\theta'\sin\phi\sin\phi' + \cos\phi\,\big(\sin\theta'\,z\cos\phi' + \mu' r\big),\\
v_0 &= \phantom{-}\sin\theta'\cos\phi\sin\phi' + \sin\phi\,\big(\sin\theta'\,z\cos\phi' + \mu' r\big),\\
w_0 &= \mu' z - r\sin\theta'\cos\phi'.
\end{aligned}$$

```cpp
template <typename Rng>
static inline HD Vec3 sample_emission_direction(const Scene *scene, SurfacePoint point, Rng *rng) {
    real mu = sample_emission_mu(scene, rng);
    real phi_local = TWO_PI * uniform(rng);
    real sin_theta = sine_from_cosine(mu);
    real cos_local = real_cos(phi_local);
    real sin_local = real_sin(phi_local);
    real z = point.position.z;
    real radial = sin_theta * z * cos_local + mu * point.ring_radius;
    Vec3 direction;
    direction.x = -sin_theta * point.sin_phi * sin_local + point.cos_phi * radial;
    direction.y = sin_theta * point.cos_phi * sin_local + point.sin_phi * radial;
    direction.z = mu * z - point.ring_radius * sin_theta * cos_local;
    return direction;
}
```

O termo comum `radial` é o parêntese das duas primeiras linhas. Como a base é ortonormal, $\hat s$ sai unitário sem normalização.

## As manchas

Uma mancha é um centro $\hat c$ na superfície e dois raios angulares: a umbra, $\alpha_u$, e a penumbra, $\alpha_p$ (por padrão, 3 manchas com $\alpha_u = 0{,}05$ rad e $\alpha_p = 0{,}10$ rad). Um fóton que nasce na umbra não sai. Um fóton que nasce na penumbra sai com probabilidade 0,6, o que faz a penumbra brilhar 60% do resto da superfície.

Para saber se o ponto $P$ está a menos de um ângulo $\alpha$ do centro, não é preciso calcular nenhum ângulo. Na esfera unitária, $|P - \hat c|^2 = 2 - 2\,P\cdot\hat c$, e então
$$\angle(P, \hat c) < \alpha \iff |P - \hat c|^2 < 2\,(1 - \cos\alpha),$$
a corda ao quadrado (figura 6). Os dois limites, da umbra e da penumbra, são calculados uma vez (`chord_squared` em `scene.cu`), e cada fóton faz só uma diferença e um produto escalar por mancha.

![Uma mancha em corte: a umbra e a penumbra são calotas em torno do centro $\hat c$. O ponto $P$ está a menos de um ângulo $\alpha$ do centro quando a corda $|P - \hat c|$ é menor do que a da borda da calota, $\sqrt{2\,(1 - \cos\alpha)}$. Os ângulos estão fora de escala.](figures/diagrama_spot.png){width=55%}

```cpp
template <typename Rng>
static inline HD bool escapes_spots(const Scene *scene, Vec3 position, Rng *rng) {
    for (unsigned int i = 0; i < scene->spot_count; i++) {
        real distance = distance_squared(position, scene->spot_centers[i]);
        if (distance < scene->umbra_chord_squared) {
            return false;
        }
        if (distance < scene->penumbra_chord_squared) {
            return uniform(rng) <= scene->penumbra_escape_probability;
        }
    }
    return true;
}
```

As manchas são colocadas ao acaso na superfície, com o mesmo sorteio da seção 1.2, a partir de um fluxo de números próprio (seção 3.5) que depende só da semente. **A semente define a estrela**: outra semente põe as manchas em outro lugar. Um centro sorteado a menos de $2\alpha_p$ de outro é descartado e sorteado de novo, então as manchas não se sobrepõem, um ponto está no máximo em uma mancha, e o teste pode parar na primeira que o contém.

**Uma correção ao relatório do EP2.** O relatório diz que, na penumbra, "existe uma probabilidade de 0,6 de que ele seja descartado". O código dos dois EPs faz o contrário: o EP2 descarta quando $\xi > 0{,}6$ (`EP2/engine/star.c`, linha 97), e o EP4 deixa sair quando $\xi \le 0{,}6$. A penumbra deixa passar 60% dos fótons, não 40%.

**A conferência.** Como o ponto de emissão é uniforme, a fração de fótons bloqueados tem de ser a área das umbras mais 40% da área das penumbras. Uma calota de raio angular $\alpha$ cobre $(1 - \cos\alpha)/2$ da esfera. As três umbras cobrem 0,187461% da superfície e as três penumbras 0,561914%, e a fração bloqueada prevista é então 0,412227%. Na imagem de 2048² foram bloqueados 64 503 134 475 de 15 647 443 627 071 fótons, ou 0,412228%, a +0,80$\sigma$ da previsão (`EP4/research/spot_fractions.py`). Essa imagem é a melhor amostra disponível, porque nela cada pedaço de fótons é traçado uma vez só.

## Os observadores

O enunciado define os observadores dividindo uma esfera imaginária em torno da estrela em caixas de mesmo ângulo sólido,
$$\Omega_\text{caixa} = \frac{4\pi}{N_\mu N_\phi},$$
com $N_\mu$ divisões em latitude e $N_\phi$ em azimute. Como $d\Omega = d\mu\,d\phi$, caixas de mesmo ângulo sólido são divisões iguais em $\mu = \cos\theta$ e em $\phi$. Um fóton que escapa com direção $(u, v, w)$ cai na caixa
$$i_\mu = \left\lfloor \frac{w + 1}{2}\,N_\mu \right\rfloor, \qquad i_\phi = \left\lfloor \frac{\operatorname{atan2}(v, u)}{2\pi}\,N_\phi \right\rfloor,$$
com o ângulo de `atan2` levado a $[0, 2\pi)$, e os índices começando em 0 (o código em Fortran do enunciado soma 1).

```cpp
static inline HD ObserverBin observer_bin(const Scene *scene, Vec3 direction) {
    real azimuth = real_atan2(direction.y, direction.x);
    if (azimuth < 0) {
        azimuth += TWO_PI;
    }
    ObserverBin bin;
    bin.iphi = bin_index(azimuth / TWO_PI, scene->nphi);
    bin.imu = bin_index((direction.z + 1) / 2, scene->nmu);
    return bin;
}
```

**A estrela não gira no código.** Os observadores de uma mesma latitude, em azimutes diferentes, veem a estrela girada de um ângulo $\phi$. Observar todos eles em sequência é o mesmo que ver a estrela girar diante de um observador parado. Por isso as $N_\phi$ caixas de uma latitude são os $N_\phi$ quadros do vídeo de rotação do observador naquela inclinação, e o azimute em que o fóton escapa é a fase da rotação.

O EP4 guarda só as latitudes pedidas. Cada inclinação $i$ escolhida vira a caixa
$$i_\mu = \left\lfloor \frac{\cos i + 1}{2}\,N_\mu \right\rfloor,$$
e o nome do arquivo registra o centro da caixa (por exemplo, `observer_mu0047_i1.5708` é a caixa 47 de 95, centrada no equador). Os fótons que caem em outras latitudes são contados, mas não registrados.

O número de caixas em latitude sai do número de quadros: $N_\mu$ é o ímpar mais próximo de $N_\phi/\pi$ (`nmu_from_frames` em `options.cu`). Há duas razões. No equador, $\Delta\mu \approx \Delta\theta$, e $\Delta\mu = 2/N_\mu$ igual a $\Delta\phi = 2\pi/N_\phi$ faz as caixas quadradas. E com $N_\mu$ ímpar o equador cai no centro de uma caixa, não numa borda. Com 300 quadros, $N_\mu = 95$.

A caixa tem tamanho, e isso borra a imagem: todos os fótons de uma caixa vão para a mesma imagem, vindos de direções um pouco diferentes. A 1024², 300 quadros e $N_\mu = 95$, um ponto no centro do disco anda $\tfrac{\text{tamanho}}{2}\,\Delta\phi = 10{,}7$ pixels dentro de um quadro. Na latitude, a largura da caixa borra 10,8 pixels no equador, 12,5 a 60°, 21,4 a 30° e 105 pixels na caixa do polo, que é a mais larga em $\theta$ (`EP4/lab/blur.py`). Na figura 1, a 2048², é o borrão vertical das manchas a $i = 8°$. É esse borrão, e não o número de pixels, que limita a resolução do método; mais quadros o reduzem (seção 4.10).

## O parâmetro de impacto e o pixel

Encontrada a caixa, falta saber onde o fóton aparece na imagem do observador. O enunciado gira o sistema $(x, y, z)$ em torno de $z$ pelo azimute $\phi$, o que leva a direção do observador para o plano $x'z'$. Depois gira em torno de $y'$ por $90° - \arccos w$, o que alinha $x''$ com o observador. As coordenadas $(y'', z'')$ são o parâmetro de impacto, a posição do ponto de emissão no plano do céu. Com $c_\phi = u/\sqrt{1 - w^2}$, $s_\phi = v/\sqrt{1 - w^2}$, $c_\theta = w$ e $s_\theta = \sqrt{1 - w^2}$:
$$y'' = -s_\phi\,x + c_\phi\,y, \qquad z'' = -(c_\phi\,x + s_\phi\,y)\,c_\theta + z\,s_\theta,$$
e $x'' = (c_\phi x + s_\phi y)\,s_\theta + z\,c_\theta$ é a profundidade, que a imagem não usa. Se o observador está num polo ($\sqrt{1 - w^2} = 0$), $z'' = -x$ e $y'' = y$. O pixel, que o enunciado deixa como exercício, leva o quadrado $[-1, 1]^2$, onde cabe o disco, à imagem de $\text{tamanho} \times \text{tamanho}$ pixels (figura 7):
$$i_x = \left\lfloor \frac{y'' + 1}{2}\,\text{tamanho} \right\rfloor, \qquad i_y = \left\lfloor \frac{z'' + 1}{2}\,\text{tamanho} \right\rfloor.$$

![O plano do céu. O disco da estrela cabe no quadrado $[-1, 1]^2$ das coordenadas $(y'', z'')$, e $x''$ aponta para o observador. Um fóton emitido em $(y'', z'')$ cai no pixel que contém esse ponto; aqui, num quadro de $8 \times 8$ pixels, o pixel $(5, 6)$.](figures/diagrama_sky.png){width=50%}

```cpp
static inline HD unsigned long long pixel_index(const Scene *scene, Vec3 position, Vec3 direction,
                                                ObserverBin bin, int slot) {
    real u = direction.x, v = direction.y, w = direction.z;
    real root = sine_from_cosine(w);
    real ypp, zpp;
    if (root == 0) {
        zpp = -position.x;
        ypp = position.y;
    } else {
        real cf = u / root;
        real sf = v / root;
        ypp = -sf * position.x + cf * position.y;
        zpp = -(cf * position.x + sf * position.y) * w + position.z * root;
    }
    unsigned int ix = bin_index((ypp + 1) / 2, scene->size);
    unsigned int iy = bin_index((zpp + 1) / 2, scene->size);
    unsigned long long frame = (unsigned long long) slot * scene->nphi + bin.iphi;
    return (frame * scene->size + iy) * scene->size + ix;
}
```

É o código em Fortran do enunciado, linha por linha, mais o pixel. A função devolve a posição do fóton na imagem toda, que tem a ordem [observador][quadro][$i_y$][$i_x$].

## A imagem

O fóton inteiro, então, é uma sequência de cinco passos, com cinco números aleatórios, ou seis na penumbra:
$$\text{superfície}\;(\xi_1, \xi_2) \;\to\; \text{direção}\;(\xi_\mu, \xi_\text{ramo}, \xi_{\phi'}) \;\to\; \text{manchas}\;(\xi_\text{penumbra}) \;\to\; \text{observador} \;\to\; \text{pixel}.$$

O registro soma 1 ao pixel, como no `image(nx, ny, nmu, nphi)` do enunciado (figura 8). Cada pixel guarda um inteiro sem sinal de 32 bits, e a imagem ocupa tamanho² × quadros × observadores × 4 bytes. Para a estrela medida, 1024² × 300 × 4 × 4 bytes = 5,03 GB; a 2048², 20,1 GB. As contagens são inteiras de propósito: somas de inteiros dão o mesmo resultado em qualquer ordem, e é isso que permite que a imagem da GPU seja idêntica, bit a bit, à da CPU (capítulo 3).

![A imagem de um observador é uma pilha de quadros, um por caixa de azimute, isto é, uma por fase da rotação. Cada fóton registrado soma 1 a um pixel de um quadro. São quatro pilhas, uma por observador.](figures/diagrama_stack.png){width=50%}

```cpp
template <typename Rng, typename Laps>
static inline HD long long trace_photon(const Scene *scene, Rng *rng, Laps *laps) {
    SurfacePoint point = sample_surface_point(rng);
    Vec3 direction = sample_emission_direction(scene, point, rng);
    bool escaped = escapes_spots(scene, point.position, rng);
    if (!escaped) {
        return PHOTON_BLOCKED_BY_SPOT;
    }
    ObserverBin bin = observer_bin(scene, direction);
    int slot = scene->slot_of_imu[bin.imu];
    if (slot == NOT_IN_PASS) {
        return PHOTON_MISSES_OBSERVERS;
    }
    return (long long) pixel_index(scene, point.position, direction, bin, slot);
}
```

(Sem os cronômetros por etapa, que não mudam o cálculo.) A função devolve o pixel, ou um código negativo se o fóton foi bloqueado ou não chegou a nenhum observador guardado. Ela não escreve nada: é isso que a torna a mesma na CPU e na GPU (capítulo 2).

## Quantos fótons: a relação sinal-ruído

A contagem de um pixel é uma variável de Poisson: se a média é $n$, o desvio é $\sqrt{n}$, e a relação sinal-ruído é $n/\sqrt{n} = \sqrt{n}$. Para saber quantos fótons uma imagem precisa, basta prever $n$, em três passos.

1. **Por caixa.** Ignorando as manchas, a estrela é esfericamente simétrica, então os fótons escapam em todas as direções por igual. Cada caixa de observador recebe $N/(N_\mu N_\phi)$ dos $N$ fótons.
2. **No disco.** Dentro de uma caixa, o brilho por unidade de área projetada é proporcional a $I(\mu) = 1 + a\mu$, com $\mu = \sqrt{1 - r^2}$ no raio projetado $r$. A integral sobre o disco é
   $$\int_0^1 \big(1 + a\sqrt{1 - r^2}\big)\,2\pi r\,dr = \pi\left(1 + \frac{2a}{3}\right).$$
3. **Por pixel.** Um pixel tem área $4/\text{tamanho}^2$ no quadrado $[-1, 1]^2$.

Então
$$n(\mu) = \frac{N}{N_\mu N_\phi}\cdot\frac{4}{\text{tamanho}^2}\cdot\frac{1 + a\mu}{\pi\,(1 + 2a/3)},$$
e para uma relação sinal-ruído desejada na borda ($\mu \to 0$):
$$N = \text{SNR}^2\, N_\mu N_\phi\,\frac{\pi}{4}\,\text{tamanho}^2\left(1 + \frac{2a}{3}\right).$$

É assim que o comando `main.py make --snr` escolhe $N$ (`EP4/lab/snr.py`). Para a imagem de 2048², com 300 quadros, $N_\mu = 95$, $a = 1$ e SNR 10 na borda, $N = 1{,}565 \times 10^{13}$. A previsão para o centro ($\mu \approx 0{,}99$) é de 199 fótons por pixel, ou SNR 14,1, e para o anel entre 0,90 e 0,95 do raio ($\mu \approx 0{,}38$), 138 fótons, ou SNR 11,7. Medido: 14,0 e 11,7.

A escada de imagens de 1024² com $N$ de $10^9$ a $10^{13}$ confere a lei $\text{SNR} \propto \sqrt{N}$: dez vezes mais fótons dão $\sqrt{10} \approx 3{,}2$ vezes a relação sinal-ruído (figura 9). A tabela compara a relação sinal-ruído medida com a prevista, na borda e no centro do disco.

![A escada de SNR: o quadro 0 do observador a $i = 60°$, a 1024² e 300 quadros, com $N$ de $10^9$ a $10^{13}$ fótons. Acima de cada imagem, a relação sinal-ruído medida na borda do disco e a prevista pela equação acima. Com $N = 10^9$, menos de um fóton por pixel: a estrela mal aparece.](figures/escada_snr.png){width=100%}

| $N$ | borda: medida | borda: prevista | centro: medida | centro: prevista |
|--:|------:|------:|------:|------:|
| $10^{9}$ | 0,19 | 0,19 | 0,23 | 0,23 |
| $10^{10}$ | 0,59 | 0,59 | 0,71 | 0,71 |
| $10^{11}$ | 1,87 | 1,88 | 2,26 | 2,26 |
| $10^{12}$ | 5,90 | 5,93 | 7,13 | 7,13 |
| $10^{13}$ | 18,67 | 18,77 | 22,54 | 22,55 |

Medida e previsão concordam em menos de 0,6% (`EP4/runs/make/2026-11-23_04-02-09-ladder-1024-f300-gpu32-n1e09-n1e13`). O custo do método fica claro: para reduzir o ruído à metade são precisos quatro vezes mais fótons, e cada caixa a mais, em latitude ou em quadros, divide os fótons de cada imagem.

## A física conferida: o EP4 contra o EP2

O EP4 foi escrito do zero, então a primeira pergunta é se ele reproduz a física do EP2. Os dois programas usam geradores diferentes (o EP2, `rand()`; o EP4, o Philox), então os fótons são outros, e as imagens só podem concordar estatisticamente.

**O método.** Os dois simulam a mesma estrela sem manchas, porque cada programa sortearia as manchas com os seus próprios números e as estrelas seriam outras. Os observadores são os mesmos, as caixas da grade do EP2. Sem manchas, todos os quadros mostram a mesma estrela, então eles são somados para ter mais fótons por pixel. Para duas contagens de Poisson independentes $a$ e $b$ com a mesma média, $(a - b)^2/(a + b)$ vale em média 1. A soma sobre os pixels, nos pixels com $a + b \ge 20$, onde a aproximação vale, dá o $\chi^2$, e $\chi^2$ por grau de liberdade perto de 1 significa a mesma física.

**O resultado.** $\chi^2/\text{gl} = 1{,}0033$ em 10 350 pixels, a +0,24$\sigma$ de 1, com $10^7$ fótons, imagens de 200², 150 quadros e 4 observadores, o EP4 sequencial em FP64 (`EP4/runs/checks/2026-11-22_11-29-37-ep2-cpu64`, código `72b86b63cbf7`). O EP4 reproduz o EP2 na superfície, no limbo, na direção, nos observadores e no pixel (figura 10). As manchas, que ficaram de fora desse teste, são conferidas pela fração de fótons bloqueados (seção 1.5).

![A comparação com o EP2, no gráfico do próprio teste (com rótulos em inglês). Da esquerda para a direita: as imagens do EP4 e do EP2 de um observador, somados os quadros; o resíduo $(a - b)/\sqrt{a + b}$ de cada pixel, em unidades de $\sigma$, sem estrutura no disco; e o histograma dos resíduos, sobre a normal padrão. Os picos do histograma vêm de as contagens serem inteiras e pequenas.](figures/ep2_comparison.png){width=100%}

A comparação com o EP2 saiu do código no mesmo dia: desde então, a referência de todo o trabalho é o EP4 sequencial (capítulo 2). O resultado acima é o registro dessa última execução.

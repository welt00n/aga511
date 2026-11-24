# GPUs before GPUs: parallel and neural-inspired hardware, 1950s-1990s

Format of each finding: fact, then source, then a Portuguese slide line ("Slide:"), then a confidence level (High = primary or institutional source plus a cross-check; Medium = one good source or minor conflicts; Low = secondary only, or contested).

## SNARC (Marvin Minsky, 1951): what was it, how many neurons and tubes, what did it do?

### Takeaway
SNARC was arguably the first hardware neural network: about 40 "synapses" or "neurons", roughly 300 vacuum tubes, the size of a grand piano, and driven by a surplus B-24 bomber autopilot motor. It "learned" to guide a simulated rat through a maze. Almost all of it is lost; one neuron survives.

### Cited Findings
- Built in 1951 by Marvin Minsky, then a Princeton math graduate student, and Dean Edmonds, a Princeton physics graduate student. George A. Miller secured "a few thousand dollars" from the US Office of Naval Research. — [Wikipedia: SNARC](https://en.wikipedia.org/wiki/Stochastic_Neural_Analog_Reinforcement_Calculator). Slide: "1951: dois estudantes de Princeton constroem uma rede neural com tubos de vácuo, paga pela Marinha dos EUA." Confidence: High (widely repeated; Minsky's own interviews are the root source).
- It was a randomly connected network of about 40 Hebbian synapses. Each unit had a probability knob from 0 to 1, a capacitor for short-term memory, and an electromagnetic clutch. — [Wikipedia: SNARC](https://en.wikipedia.org/wiki/Stochastic_Neural_Analog_Reinforcement_Calculator). Slide: "40 'neurônios' com botões de probabilidade, capacitores e embreagens." Confidence: Medium-High.
- About 300 vacuum tubes in total, roughly 6 tubes and a motor per neuron. The machine was "the size of a grand piano". Tubes failed regularly, but the network kept working anyway. — [Wikipedia: SNARC](https://en.wikipedia.org/wiki/Stochastic_Neural_Analog_Reinforcement_Calculator). Slide: "~300 válvulas, tamanho de um piano de cauda, e funcionava mesmo com válvulas queimadas." Confidence: Medium (6 x 40 = 240, so "300 tubes" includes shared circuitry; treat as approximate).
- When an operator pressed a "reward" button, a motor from a surplus Minneapolis-Honeywell C-1 gyroscopic autopilot (from a B-24 bomber) drove a chain that adjusted all 40 clutches at once. — [Wikipedia: SNARC](https://en.wikipedia.org/wiki/Stochastic_Neural_Analog_Reinforcement_Calculator). Slide: "O aprendizado era movido por um motor de piloto automático de bombardeiro B-24." Confidence: Medium-High.
- Task: simulated rats (shown as lights) learning Shannon's maze through Skinner-style reinforcement learning. Surprise: the "rats" interacted. If one found a good path, the others tended to follow. — [Wikipedia: SNARC](https://en.wikipedia.org/wiki/Stochastic_Neural_Analog_Reinforcement_Calculator). Slide: "Ele ensinava 'ratos' de luz a sair de um labirinto, e os ratos copiavam uns aos outros." Confidence: Medium-High.
- Minsky lent the machine to Dartmouth students and it was later lost, except for a single neuron (photo shows 6 tubes). — [Wikipedia: SNARC](https://en.wikipedia.org/wiki/Stochastic_Neural_Analog_Reinforcement_Calculator). Slide: "Hoje resta apenas um único neurônio." Confidence: Medium.

### Inferences
- SNARC links to GPUs as the first case of many identical simple units updated together by one shared signal (the chain moving all clutches at once). That is a physical ancestor of a SIMD weight update.
- Careful wording: SNARC simulated a maze-running rat with lights. It was not a robot rat. Popular retellings often get this wrong.

### Gaps
- No freely licensed photo of SNARC itself was found. The only on-Commons image is the Honeywell C-1 autopilot control panel (see Images). The surviving-neuron photo is hosted by The Scientist and is not freely licensed.
- Exact neuron count: "40" is standard, but I found no primary 1951 document. Minsky's later interviews are the root source.

## Mark I Perceptron (Frank Rosenblatt, 1958-1960): hardware, funding, the 1958 NYT claims, where it is today

### Takeaway
The famous July 1958 Navy press event and New York Times story covered a software simulation on an IBM 704, not the Mark I hardware. The Mark I was a custom machine built at Cornell Aeronautical Laboratory in Buffalo in 1959 and first shown publicly on 23 June 1960. It had a 20x20 photocell "retina", 512 hidden units and 8 outputs, and its weights were potentiometers turned by electric motors. It is now in the Smithsonian's National Museum of American History.

### Cited Findings
- Hardware: 400 cadmium-sulfide photocells in a 20x20 grid (the "retina"). S-to-A wiring was random, through a plugboard, with fixed weights. There were 512 association units (a hidden layer) and 8 response units. The learnable A-to-R weights were potentiometers, updated by electric motors. — [Wikipedia: Perceptron](https://en.wikipedia.org/wiki/Perceptron); primary: [Mark I Perceptron Operators' Manual, 1960 (DTIC AD0236965)](https://apps.dtic.mil/sti/tr/pdf/AD0236965.pdf). Slide: "Uma 'câmera' de 20x20 = 400 fotocélulas; os 'pesos' eram potenciômetros girados por motores elétricos." Confidence: High for the architecture. The exact unit counts come from Wikipedia citing the manual, and I did not read the manual's component section myself. Different versions used different unit counts ([Wikipedia: Mark I Perceptron](https://en.wikipedia.org/wiki/Mark_I_Perceptron)).
- Timeline: Rosenblatt simulated the perceptron on an IBM 704 at CAL (from 1957). The machine was assembled and tested at CAL in Buffalo from June to 14 December 1959, and first demonstrated publicly on 23 June 1960. — [Wikipedia: Perceptron](https://en.wikipedia.org/wiki/Perceptron). The US Navy photo of the machine is dated "released June 24, 1960" ([Commons file](https://commons.wikimedia.org/wiki/File:330-PSA-80-60_(USN_710739)_(20897323365).jpg)). Slide: "1958: só software num IBM 704. 1960: a máquina física." Confidence: High.
- Funding: the Office of Naval Research (ONR) and the Rome Air Development Center. ONR had awarded $153,000 by September 1961. The machine was later used in classified photo-interpretation work (CIA Photo Division 1960-64; NPIC 1963-66). — [Wikipedia: Perceptron](https://en.wikipedia.org/wiki/Perceptron); ONR's July 1958 unveiling is confirmed by [Cornell Chronicle (2019)](https://news.cornell.edu/stories/2019/09/professors-perceptron-paved-way-ai-60-years-too-soon). Slide: "Financiado pela Marinha dos EUA, e depois usado para reconhecer alvos em fotos aéreas." Confidence: High for ONR; Medium for the CIA/NPIC detail.
- The 1958 demo: after 50 trials, the IBM 704 (described as "a 5-ton computer the size of a room", fed punch cards) learned to tell cards marked on the left from cards marked on the right. — [Cornell Chronicle](https://news.cornell.edu/stories/2019/09/professors-perceptron-paved-way-ai-60-years-too-soon). Slide: "Depois de 50 tentativas, ele aprendeu a distinguir esquerda de direita." Confidence: High.
- NYT, 8 July 1958, p. 25. Headline: "New Navy Device Learns by Doing; Psychologist Shows Embryo of Computer Designed to Read and Grow Wiser". The story says the Navy expects the device "will be able to walk, talk, see, write, reproduce itself and be conscious of its existence." — [NYT archive mirror at AITopics](https://aitopics.org/doc/news:C85C11EF); headline also in [Cornell Chronicle](https://news.cornell.edu/stories/2019/09/professors-perceptron-paved-way-ai-60-years-too-soon). Slide: "NYT, 1958: a Marinha espera que ele 'ande, fale, veja, escreva... e tenha consciência da própria existência'." Confidence: High. Commonly misquoted: the claim is credited to "the Navy", and it described the 704 simulation, not the Mark I hardware. Rosenblatt called it "the first machine which is capable of having an original idea" ([Cornell Chronicle](https://news.cornell.edu/stories/2019/09/professors-perceptron-paved-way-ai-60-years-too-soon)).
- The New Yorker called it "the first serious rival to the human brain ever devised". — [Cornell Chronicle](https://news.cornell.edu/stories/2019/09/professors-perceptron-paved-way-ai-60-years-too-soon). Confidence: High (as quoted by Cornell).
- Results reported for the Mark I include square vs. circle at 99.8% accuracy (500 neurons, 10,000 training images, about 3 s per image), and X vs. E at 100% with 20 training images. — [Wikipedia: Mark I Perceptron](https://en.wikipedia.org/wiki/Mark_I_Perceptron). Slide: "~3 segundos por imagem de treino. Hoje uma GPU faz milhões por segundo." Confidence: Medium.
- Backlash: Minsky and Papert's 1969 book *Perceptrons* "essentially, sealed its fate". — [Cornell Chronicle](https://news.cornell.edu/stories/2019/09/professors-perceptron-paved-way-ai-60-years-too-soon). Slide: "1969: Minsky (o mesmo do SNARC!) ajuda a enterrar o perceptron." Confidence: High. The Minsky link between SNARC and *Perceptrons* makes a good story beat.
- Where it is today: the Smithsonian National Museum of American History. — [Cornell Chronicle](https://news.cornell.edu/stories/2019/09/professors-perceptron-paved-way-ai-60-years-too-soon); [Wikipedia: Perceptron](https://en.wikipedia.org/wiki/Perceptron); Smithsonian Magazine says the machine is "now in the Smithsonian's collections" ([Smithsonian Magazine](https://www.smithsonianmag.com/innovation/early-days-machine-learning-massive-computers-said-george-harrison-was-woman-ai-come-long-way-180988805/), via search snippet; direct fetch returned 403). Confidence: High that the Smithsonian holds it. Low on display status: a personal blog says it was transferred in 1967 and is not on display, which I could not verify with the museum.

### Inferences
- The Mark I is the cleanest "neural network in hardware" story. The motors turning potentiometers are literally the operation y = W·x, with weights learned by gradient-like updates. Today that is a matrix multiply running on tensor cores.
- The 1958 hype followed by the 1969 crash makes a good hook: deep learning only took off when GPUs (around 2012) supplied the compute.

### Gaps
- No official NMAH catalog record was found online (accession number and display status unverified).
- I did not personally read the operator's manual pages that give unit counts. The counts come from Wikipedia, which cites them.

## ILLIAC IV (1960s-1981): massively parallel SIMD, cost overruns, protests, NASA Ames

### Takeaway
ILLIAC IV was the archetypal early SIMD array: one control unit broadcasting each instruction to 64 processing elements (256 were planned). It was funded by ARPA and designed by Daniel Slotnick. Cost rose from an $8M estimate to $31M. Anti-war protests at the University of Illinois pushed it to NASA Ames, where it ran fluid dynamics codes until 1981.

### Cited Findings
- Slotnick conceived the array-processor idea in 1952. ARPA signed the contract with the University of Illinois in 1964, and development began in 1965. — [Wikipedia: ILLIAC IV](https://en.wikipedia.org/wiki/ILLIAC_IV). Confidence: High.
- The plan was 256 64-bit processing elements in 4 quadrants, aiming at about 1 billion operations per second. Only one 64-PE quadrant was built. — [Wikipedia: ILLIAC IV](https://en.wikipedia.org/wiki/ILLIAC_IV). Slide: "Planejado: 256 processadores. Construído: 64. Uma instrução, 64 dados: SIMD em 1972." Confidence: High.
- Cost went from an $8M estimate for the full machine to a $31M final total. Texas Instruments could not make the 64-pin chips, so the design fell back to 16-pin parts and the clock dropped from 25 MHz to 16, then 13 MHz. — [Wikipedia: ILLIAC IV](https://en.wikipedia.org/wiki/ILLIAC_IV). Slide: "Orçamento: US$ 8 milhões. Custo final: US$ 31 milhões, por 1/4 da máquina." Confidence: High.
- Protests: in January 1970, *The Daily Illini* claimed the machine would design nuclear weapons. In May 1970 came Kent State and the national student strike. In August 1970 the Sterling Hall bombing (Wisconsin) raised fears for the machine. In January 1971 the decision was made to move it to NASA Ames, which had Navy-base security. — [Wikipedia: ILLIAC IV](https://en.wikipedia.org/wiki/ILLIAC_IV). Slide: "Por medo de protestos e bombas, o supercomputador 'fugiu' da universidade para uma base da NASA." Confidence: High for the sequence. The "fled" framing is a light simplification.
- It was delivered to Ames in April 1972. Programs first ran in summer 1973. A 1975 repair replaced 110,000 resistors. It joined ARPANET in November 1975. — [Wikipedia: ILLIAC IV](https://en.wikipedia.org/wiki/ILLIAC_IV). Confidence: High.
- Performance: 50 MFLOPS peak. Early programs ran at about 15 MFLOPS, roughly 3x a CDC 7600. On parallel problems it was 2-6x the 7600, and it is called the world's fastest until 1981. It was shut off on 7 September 1981. — [Wikipedia: ILLIAC IV](https://en.wikipedia.org/wiki/ILLIAC_IV). Confidence: Medium-High ("world's fastest" is contested against the Cray-1 from 1976; flag it).
- At Ames it was used for computational fluid dynamics (CFD), with custom languages IVTRAN, TRANQUIL and Glypnir. A control unit and a PE chassis are on display at the Computer History Museum, less than a mile from the original site. — [Wikipedia: ILLIAC IV](https://en.wikipedia.org/wiki/ILLIAC_IV). Confidence: High.
- Verdict often quoted: it "cost too much, took too long, doesn't do enough" (paraphrase attributed to Slotnick). — [Wikipedia: ILLIAC IV](https://en.wikipedia.org/wiki/ILLIAC_IV). Confidence: Medium (Wikipedia notes it is paraphrased).

### Inferences
- ILLIAC IV maps directly onto CUDA ideas. One control unit broadcasting to 64 PEs is a warp-like lockstep model, and "filling the PEs with data" is the same problem as occupancy and data layout. The new parallel languages foreshadow CUDA as a language extension.

### Gaps
- No specific astronomy application found. CFD for aircraft design is the documented use.

## Cray-1 (1976): vector processing, C-shape and "loveseat", Freon, price, Los Alamos, performance

### Takeaway
The Cray-1 got its speed from vector registers (8 registers of 64 x 64-bit elements) at 80 MHz, peaking at 160 MFLOPS. The C-shape kept wires short, the padded bench hid power supplies and Freon cooling, and it cost about $7.9M. Serial 001 went to Los Alamos in 1976 for a 6-month trial, and NCAR was the first paying customer in 1977.

### Cited Findings
- 80 MHz clock (12.5 ns), 160 MFLOPS theoretical peak, and 8 vector registers of 64 elements x 64 bits each. — [Wikipedia: Cray-1](https://en.wikipedia.org/wiki/Cray-1); 160 MFLOPS also at [Computer History Museum, Revolution](https://www.computerhistory.org/revolution/supercomputers/10/7/16?position=0). Slide: "1976: 160 MFLOPS, num móvel que parece um sofá. Uma GPU moderna faz ~100.000x mais." Confidence: High for the specs. The "100,000x" comparison is my own rough figure (modern GPUs are in the tens of TFLOPS FP64/FP32 range) and should be checked against whatever GPU the class uses.
- The C-shape put the speed-critical parts on the inner edge so that wire runs were shorter. — [Wikipedia: Cray-1](https://en.wikipedia.org/wiki/Cray-1). Slide: "Formato de 'C' para encurtar os fios: a velocidade da luz já era um gargalo." Confidence: High.
- The "world's most expensive loveseat": a ring of padded benches covered the power supplies and cooling. The nickname dates from 1976 (Computerworld/Auerbach). — [Wikipedia: Cray-1](https://en.wikipedia.org/wiki/Cray-1) (benches); [HPCwire, 2018](https://www.hpcwire.com/2018/11/27/first-cray-1-on-display-at-sc18/) (nickname origin). Slide: "Apelido: 'o sofá mais caro do mundo'." Confidence: Medium. The nickname is well attested, but sources split on who coined it (Richard M. Russell vs. editor Steve Callahan).
- Freon ran through stainless-steel pipes between paired boards, and cooling problems delayed the first machine by 6 months. Weight was 5.5 tons, or 10,500 lb with the Freon system. Power was about 115 kW. — [Wikipedia: Cray-1](https://en.wikipedia.org/wiki/Cray-1). Slide: "Refrigerado a Freon, 5,5 toneladas, 115 kW." Confidence: High.
- Price: $7.9M (1977). NCAR paid $8.86M for serial 3, including $1M of disks. CHM gives a range of $6-10M. — [Wikipedia: Cray-1](https://en.wikipedia.org/wiki/Cray-1); [CHM](https://www.computerhistory.org/revolution/supercomputers/10/7/16?position=0). Slide: "Preço: ~US$ 8 milhões (de 1977)." Confidence: High for the range.
- Customers: Los Alamos got serial 001 in 1976 for a 6-month trial. NCAR was the first official customer (1977). The NSA bought one. Over 80 Cray-1s were sold. Each was hand-wired and took nearly a year to assemble (CHM). — [Wikipedia: Cray-1](https://en.wikipedia.org/wiki/Cray-1); [CHM](https://www.computerhistory.org/revolution/supercomputers/10/7/16?position=0). Slide: "Primeiro cliente: Los Alamos (1976). Mais de 80 vendidos." Confidence: High. Commonly misstated: Los Alamos is often called the "first customer", but it was a trial. NCAR (atmospheric science) was the first buyer.
- Memory: up to 1,048,576 64-bit words (about 8 MB) in 16 interleaved banks. — [Wikipedia: Cray-1](https://en.wikipedia.org/wiki/Cray-1); conflicts with CHM's "32 MB" ([CHM](https://www.computerhistory.org/revolution/supercomputers/10/7/16?position=0)). Confidence: Medium. 1M words x 8 bytes = 8 MB, so the CHM figure looks wrong; avoid putting memory size on a slide.

### Inferences
- The Cray-1 shows the vector or throughput idea, one instruction over 64 elements, and its packaging fights physical limits: wire length (latency) and heat (power). Both are still central to GPU design today. Its vector registers are a conceptual ancestor of SIMT lanes and of a warp's 32 threads.

### Gaps
- Sustained (not peak) performance figures vary widely. Wikipedia gives only Argonne's 2.5-10x speedup over an IBM 370/195.

## Connection Machine (Thinking Machines, Danny Hillis, 1985-86): 65,536 one-bit processors, LEDs, Feynman, science, Jurassic Park

### Takeaway
The CM-1 packed up to 65,536 one-bit SIMD processors joined by a 12-dimensional hypercube router. Its red LEDs showed processor activity, and programmers added code just to make them blink for visitors. Richard Feynman spent the summer of 1983 there, called the idea "positively the dopiest idea I ever heard", and then used partial differential equations to show the router needed 5 buffers, not 7. A CM-5 appears in *Jurassic Park*.

### Cited Findings
- Thinking Machines was founded in 1983 by Danny Hillis and Sheryl Handler, growing out of Hillis's MIT PhD (ACM Distinguished Dissertation, 1985). Early plans called for about a million processors. — [Wikipedia: Connection Machine](https://en.wikipedia.org/wiki/Connection_Machine). Confidence: High.
- CM-1: up to 65,536 one-bit processors, each with 4 kbit of RAM, SIMD, on a 12-dimensional hypercube network linking 2^12 chips. — [Wikipedia: Connection Machine](https://en.wikipedia.org/wiki/Connection_Machine). Slide: "65.536 processadores de 1 bit, ligados num hipercubo de 12 dimensões." Confidence: High. Date conflict: Wikipedia says the CM-1 was released in 1986, while CHM labels its exhibit "CM-1 (1985)" ([Commons/CHM photo title](https://commons.wikimedia.org/wiki/File:Connection_Machine_CM-1_(1985)_-_Computer_History_Museum_(2007-11-10_22.57.53_by_Carlo_Nardone).jpg)). Use "1985-86" or "meados dos anos 80".
- CM-2 (1987) added Weitek floating-point units (1 per 32 bit-processors) and up to 512 MB of RAM, at about 2.5 GFLOPS. — [Wikipedia: Connection Machine](https://en.wikipedia.org/wiki/Connection_Machine). Confidence: Medium-High.
- LEDs: on the CM-1/2/200 the red LEDs lit when a processor was executing. Visitors wanted blinking, so finished programs often added operations just to blink them. — [Wikipedia: Connection Machine](https://en.wikipedia.org/wiki/Connection_Machine). Slide: "As luzes vermelhas mostravam processadores trabalhando, e programadores adicionavam código só para elas piscarem." Confidence: Medium (one source; widely retold).
- Feynman's recruitment: told about the million-processor plan, he said it was "positively the dopiest idea I ever heard", then agreed to spend the summer. On arrival he called advising on parallel processing "a bunch of baloney" and asked for "something real to do". He was first sent to buy office supplies, then given the router to analyze. — [Hillis, "Richard Feynman and The Connection Machine", Physics Today 42(2):78, 1989, reprinted at Long Now](https://longnow.org/essays/richard-feynman-connection-machine/). Slide: "Feynman: 'a ideia mais idiota que já ouvi'. Primeiro trabalho dele: comprar material de escritório." Confidence: High (primary first-person source). Correction: many retellings say "quixotic". The essay's words are "dopiest idea".
- Router: Feynman modeled the router with partial differential equations, which baffled the engineers. Their discrete analysis said 7 buffers per chip, he said 5, and they went with 5 when the chips became too big to make. "Fortunately, he was right." — [Hillis/Long Now](https://longnow.org/essays/richard-feynman-connection-machine/); also [Wikipedia: Connection Machine](https://en.wikipedia.org/wiki/Connection_Machine). Slide: "Feynman resolveu o roteador com equações diferenciais de física: 5 buffers, não 7. E ele estava certo." Confidence: High.
- Science: Feynman wrote a parallel BASIC and hand-simulated QCD (quantum chromodynamics) on it, concluding the machine "can actually do something" useful. The CM-1 computed QCD faster than a special-purpose Caltech machine. Cellular-automaton fluid dynamics (Wolfram) also excited him. — [Hillis/Long Now](https://longnow.org/essays/richard-feynman-connection-machine/); [Wikipedia: Connection Machine](https://en.wikipedia.org/wiki/Connection_Machine). Confidence: High / Medium.
- Poignant ending: about a year before his death, recovering from cancer surgery, Feynman told Hillis he had already "told most of the good stuff you know to other people anyway". — [Hillis/Long Now](https://longnow.org/essays/richard-feynman-connection-machine/). Confidence: High. Possibly better kept for spoken narration than a slide.
- CM-5 (1991) switched to MIMD with SPARC processors but could emulate SIMD. It was #1 on the June 1993 TOP500. It appears in the *Jurassic Park* (1993) control room, replacing the novel's Cray X-MP. At least 70 Connection Machines were sold, and the NSA's "FROSTBURG" was a CM-5. — [Wikipedia: Connection Machine](https://en.wikipedia.org/wiki/Connection_Machine). Slide: "Ator de Hollywood: o CM-5 aparece em Jurassic Park (1993)." Confidence: High for Jurassic Park and TOP500.

### Inferences
- The Connection Machine is the closest ancestor of the CUDA programming model: tens of thousands of tiny processors, one per data element ("data parallelism"; Hillis's later *Data Parallel Algorithms* paper), with a communication network as the bottleneck. Feynman's 5-vs-7 buffers is a memory/communication design trade-off, the same kind of problem as shared memory and bank conflicts on a GPU.
- Feynman is a great hook for physics and astronomy students: a Nobel physicist solving a computer-engineering problem with PDEs.

### Gaps
- Price of a CM-1/CM-2 and the 1994 bankruptcy were not verified in this pass. Don't put numbers on slides for those.
- No specific astronomy use of the Connection Machine was verified.

## Other vivid early SIMD/vector/neural stories (Goodyear MPP, etc.)

### Takeaway
The Goodyear MPP (delivered to NASA Goddard in May 1983) was a 128x128 grid of 16,384 one-bit processors, designed for processing Landsat satellite images. It sorted land-use areas in a Landsat image in 18 seconds versus 7 hours on a VAX-11/780, a ~1,400x speedup on image data. It is now in the Smithsonian's Udvar-Hazy Center. It is the best "GPU before GPUs" story for astronomy and space students.

### Cited Findings
- Built by Goodyear Aerospace for NASA Goddard: 16,384 one-bit PEs in a 128x128 array (physically 132x128, with spares for fault tolerance), 10 MHz. Delivered May 1983 after about 4 years of development, and in general use 1985-1991. — [Wikipedia: Goodyear MPP](https://en.wikipedia.org/wiki/Goodyear_MPP); [NASA NTRS report](https://ntrs.nasa.gov/api/citations/19870019701/downloads/19870019701.pdf) (delivery date). Slide: "NASA, 1983: 16.384 processadores numa grade 128x128, como os pixels de uma imagem." Confidence: High.
- It was designed in the mid-1970s for LANDSAT image processing. Each processor was 1 bit wide, with only a full adder and no built-in fixed- or floating-point arithmetic. — [Springer chapter](https://link.springer.com/chapter/10.1007/978-1-4615-7957-1_9) (via search snippet). Confidence: Medium-High.
- Performance: 430 M ops/s for 32-bit float addition and 216 M for multiplication. A Landsat land-use classification took 18 s versus 7 h on a VAX-11/780. Other uses included SAR, stereo topography, ocean circulation, ray tracing, neural networks, Mandelbrot sets, and cosmic-ray charged-particle transport. — [Wikipedia: Goodyear MPP](https://en.wikipedia.org/wiki/Goodyear_MPP). Slide: "Imagem de satélite: 7 horas num VAX, 18 segundos no MPP." Confidence: Medium (one source for the 18 s vs 7 h figure).
- Retired in 1991 and donated to the Smithsonian in 1995. It is now at the National Air and Space Museum's Udvar-Hazy Center. Successors at Goddard were the MasPar MP-1 and Cray T3D. — [Wikipedia: Goodyear MPP](https://en.wikipedia.org/wiki/Goodyear_MPP); [Smithsonian NASM object record](https://airandspace.si.edu/collection-objects/massively-parallel-processor-unit/nasm_A19960047000). Confidence: High.

### Inferences
- The MPP's 128x128 grid of processors maps one processor to one pixel, which is exactly how students will write their first CUDA image kernels (one thread per pixel). It is the best bridge to astronomy image processing.

### Gaps
- Transputers (Inmos, 1980s) and MasPar were not researched in this pass because of tool-call limits. No verified facts to offer.
- No direct astronomical-image (telescope) use of the MPP was verified. Landsat is Earth observation.

## Why each machine matters for understanding GPUs

### Takeaway
Each machine shows one GPU concept: SNARC and the Mark I show neural nets as many simple units with learnable weights; ILLIAC IV shows SIMD lockstep; the Cray-1 shows vector throughput and the physical limits of wires and heat; the Connection Machine and MPP show massive data parallelism with one processor per data element, and the interconnect as the bottleneck.

### Cited Findings
- ILLIAC IV: a single control unit drove 64 PEs, and the main programming challenge was filling the PEs with data (dedicated parallel languages). — [Wikipedia: ILLIAC IV](https://en.wikipedia.org/wiki/ILLIAC_IV).
- Cray-1: vector registers of 64 elements, and a chassis shaped to minimize wire length. — [Wikipedia: Cray-1](https://en.wikipedia.org/wiki/Cray-1).
- Connection Machine: 65,536 SIMD processors, and the router/buffer design was critical (Feynman). — [Wikipedia: Connection Machine](https://en.wikipedia.org/wiki/Connection_Machine); [Hillis/Long Now](https://longnow.org/essays/richard-feynman-connection-machine/).
- Goodyear MPP: 128x128 bit-serial array for satellite images. — [Wikipedia: Goodyear MPP](https://en.wikipedia.org/wiki/Goodyear_MPP).
- Mark I: motor-driven potentiometer weights in an S-A-R layered network. — [Wikipedia: Perceptron](https://en.wikipedia.org/wiki/Perceptron).

### Inferences
- Suggested narrative arc for the opening slides: (1) 1951-60, brains in hardware (SNARC, Mark I), with hype and then an "AI winter"; (2) 1972-76, two roads to speed: many processors (ILLIAC IV, SIMD) vs. long vectors (Cray-1); (3) 1983-93, massive data parallelism (MPP, Connection Machine, Feynman); (4) GPUs bring the cheap version of all of this to gaming cards, and neural nets return (bringing the story back to the Mark I).
- CUDA mapping: SIMD broadcast (ILLIAC IV) is the warp; one processor per pixel (MPP) is one thread per pixel; the router and buffers (CM) correspond to memory hierarchy and communication; vector registers (Cray-1) correspond to lanes; motor-turned weights (Mark I) are matrix multiply and tensor cores.

### Gaps
- None of the sources explicitly trace a lineage from these machines to NVIDIA GPU design. That connection is conceptual and should be phrased as an analogy, not a historical lineage claim.

## Freely licensed images (Wikimedia Commons)

### Takeaway
Good public-domain or CC images exist for the Mark I (US Navy, PD), Cray-1 (PD and CC BY), ILLIAC IV (CC BY 2.0), CM-1 and CM-2 (CC BY-SA 2.0 and CC BY 4.0), Goodyear MPP (NASA, PD) and Seymour Cray (CC BY 2.0). No free image of SNARC itself exists; the closest is the B-24 autopilot panel. All licenses below come from the Commons API (extmetadata LicenseShortName/Artist).

### Cited Findings
- Mark I Perceptron (photo): [File:330-PSA-80-60 (USN 710739) (20897323365).jpg](https://commons.wikimedia.org/wiki/File:330-PSA-80-60_(USN_710739)_(20897323365).jpg). Public domain (US Navy). Author: National Museum of the U.S. Navy. Shows the Mark I at Cornell Aeronautical Lab, released 24 June 1960. Best choice.
- Mark I Perceptron (diagram): [File:Mark I Perceptron, Figure 2 of operator's manual.png](https://commons.wikimedia.org/wiki/File:Mark_I_Perceptron,_Figure_2_of_operator%27s_manual.png). Public domain. Authors: John C. Hay, Albert E. Murray (Operators' Manual, 15 Feb 1960, Contract Nonr-2381(00)).
- Frank Rosenblatt portrait: [File:Frank Rosenblatt.jpg](https://commons.wikimedia.org/wiki/File:Frank_Rosenblatt.jpg). CC BY-SA 4.0. Author: unknown; credit Heinz Nixdorf MuseumsForum.
- Cray-1 at CHM: [File:Cray-1 (1).jpg](https://commons.wikimedia.org/wiki/File:Cray-1_(1).jpg). Public domain. Author: NecroBones (Ed Toton), English Wikipedia, 2007. Shows the C-shape and bench well.
- Cray-1, alternative: [File:Cray-1-deutsches-museum.jpg](https://commons.wikimedia.org/wiki/File:Cray-1-deutsches-museum.jpg). CC BY 2.5. Author: Clemens Pfeiffer. Also [File:Cray1LondonScienceMuseum.jpg](https://commons.wikimedia.org/wiki/File:Cray1LondonScienceMuseum.jpg), CC BY 3.0, author Cth103.
- Seymour Cray behind a Cray-1: [File:Seymour Cray.jpg](https://commons.wikimedia.org/wiki/File:Seymour_Cray.jpg). CC BY 2.0. Author: Michael Hicks (Flickr "mulad"). This is likely a photo of a portrait or display; check the file page before captioning it as a 1970s photo.
- ILLIAC IV control unit: [File:ILLIAC 4 parallel computer.jpg](https://commons.wikimedia.org/wiki/File:ILLIAC_4_parallel_computer.jpg). CC BY 2.0. Author: Steve Jurvetson. Also [File:ILLIAC IV Processing Unit.JPG](https://commons.wikimedia.org/wiki/File:ILLIAC_IV_Processing_Unit.JPG), CC BY-SA 3.0, author Shervinafshar (CHM display).
- Connection Machine CM-1 (CHM): [File:Connection Machine CM-1 (1985) - Computer History Museum (2007-11-10 22.57.53 by Carlo Nardone).jpg](https://commons.wikimedia.org/wiki/File:Connection_Machine_CM-1_(1985)_-_Computer_History_Museum_(2007-11-10_22.57.53_by_Carlo_Nardone).jpg). CC BY-SA 2.0. Author: Carlo Nardone. A detail shot is also available: [File:Connection Machine CM-1 (1985) detail - Computer History Museum (2007-11-10 22.58.06 by Carlo Nardone).jpg](https://commons.wikimedia.org/wiki/File:Connection_Machine_CM-1_(1985)_detail_-_Computer_History_Museum_(2007-11-10_22.58.06_by_Carlo_Nardone).jpg).
- Connection Machine CM-2 (LED cube): [File:Connection Machine CM-2 and DataVault at The Mimms Museum of Technology and Art.webp](https://commons.wikimedia.org/wiki/File:Connection_Machine_CM-2_and_DataVault_at_The_Mimms_Museum_of_Technology_and_Art.webp). CC BY 4.0. Author: Logg Tandy. An animated version with blinking LEDs exists (same license and author): [File:Connection Machine CM-2 and DataVault at The Mimms Museum of Technology and Art (Animated).webp](https://commons.wikimedia.org/wiki/File:Connection_Machine_CM-2_and_DataVault_at_The_Mimms_Museum_of_Technology_and_Art_(Animated).webp). Alternative: [File:Thinking Machines CM-2.jpg](https://commons.wikimedia.org/wiki/File:Thinking_Machines_CM-2.jpg), CC BY 3.0, author Gert Svensson.
- CM-5 LED animation: [File:Thinking Machines CM-5 LED pattern animation.gif](https://commons.wikimedia.org/wiki/File:Thinking_Machines_CM-5_LED_pattern_animation.gif). CC0. Author: Morn. Also FROSTBURG CM-5: [File:Frostburg (CM-5) - National Cryptologic Museum - DSC07914.JPG](https://commons.wikimedia.org/wiki/File:Frostburg_(CM-5)_-_National_Cryptologic_Museum_-_DSC07914.JPG), CC0, author Daderot.
- Goodyear MPP at NASA Goddard: [File:Goodyear MPP.jpg](https://commons.wikimedia.org/wiki/File:Goodyear_MPP.jpg). Public domain (NASA). Author: NASA.
- SNARC proxy: [File:Honeywell C-1 Autopilot Control Panel.jpg](https://commons.wikimedia.org/wiki/File:Honeywell_C-1_Autopilot_Control_Panel.jpg). CC BY-SA 4.0. Author: Sanjay Acharya. This is the control panel of the autopilot type whose motor SNARC reused. It is not SNARC itself.

### Inferences
- Recommended set of 6: Mark I photo (PD), Cray-1 at CHM (PD), ILLIAC IV (CC BY 2.0), CM-2 at Mimms, animated if the slide software supports webp (CC BY 4.0), Goodyear MPP (PD), and CM-1 (CC BY-SA 2.0). CC BY and BY-SA require an attribution line on the slide (author, license, "via Wikimedia Commons").

### Gaps
- Avoid [File:Thinking machines cm2.jpg](https://commons.wikimedia.org/wiki/File:Thinking_machines_cm2.jpg): it is GPL-licensed, which is awkward for slides.
- No free image of SNARC was found.
- .webp files may not embed in older PowerPoint or Google Slides versions; convert if needed (CC BY 4.0 permits it, with attribution).

# The CUDA era (2006–2026): GPUs as scientific and AI infrastructure, and why CUDA won

Notes for the opening of a GPU/CUDA class for astronomy students in Brazil (in Portuguese, 2026-11-24). Each fact has a one-line slide version (PT-BR) and a confidence level: **Alta** (high) means a primary source or several reliable sources agree; **Média** (medium) means one reliable secondary source or sources disagree on small details; **Baixa** (low) means unverified, so use with care. Researched on 2026-11-23.

Method note: a WebFetch summary of the AlexNet PDF came back with wrong numbers (39.7%/18.9%, "500,000 neurons"). The real text, extracted locally from the PDF, says 37.5%/17.0% and 650,000 neurons. Treat any number in these notes that was not checked against a primary text as Média at best.

## 1. G80 / GeForce 8800 and the birth of CUDA (2006–2007): what changed and who led it

### Takeaway
CUDA grew out of Ian Buck's Stanford PhD work on "Brook", a language for streaming computation on GPUs (SIGGRAPH 2004). At NVIDIA, Buck worked with architecture director John Nickolls. The G80 (GeForce 8800, 2006) brought the unified "streaming multiprocessor" design that CUDA programs run on, and NVIDIA was presenting "GeForce 8800 & NVIDIA CUDA" publicly by November 2006.

### Cited Findings
- Ian Buck and a small graphics team at Stanford began around 2000 to explore using gaming GPUs for computation. The Brook "stream" language became Buck's PhD thesis, and "Brook for GPUs: Stream Computing on Graphics Hardware" was presented at SIGGRAPH 2004. His advisor was Pat Hanrahan. — [NVIDIA Developer Blog / The Next Platform, "Inside the programming evolution of GPU computing"](https://www.nextplatform.com/2015/10/28/inside-the-programming-evolution-of-gpu-computing); [Ian Buck CV, Stanford](https://graphics.stanford.edu/~ianbuck/resumeWeb.html)
  - Slide: "CUDA nasceu de uma tese de doutorado em Stanford: a linguagem Brook, de Ian Buck (2004)." Confidence: **Alta**
- NVIDIA hired Buck and paired him with John Nickolls, its director of architecture (for GPU computing), who was instrumental in building CUDA. The hire year is disputed: NVIDIA's bio says 2004, Buck himself has said 2005. — [Business Insider (NL)](https://www.businessinsider.nl/ian-buck-built-nvidias-secret-weapon-he-may-spend-the-rest-of-his-career-defending-it/); [Tom's Hardware interview with Ian Buck](https://www.tomshardware.com/reviews/ian-buck-nvidia,2393.html)
  - Slide: "Ian Buck (software) + John Nickolls (arquitetura) = os 'pais' do CUDA na NVIDIA." Confidence: **Alta** for the roles, **Média** for the year (2004 vs 2005).
- The G80 introduced streaming multiprocessors (SMs) that ran both vertex and fragment shaders, so one pool of processors did all the work (unified shaders). This greatly reduced the barriers to general-purpose and scientific computing on GPUs. — [The Next Platform](https://www.nextplatform.com/2015/10/28/inside-the-programming-evolution-of-gpu-computing)
  - Slide: "G80 (2006): acabou a divisão 'vértices vs. pixels'; todos os núcleos viraram processadores genéricos (SMs)." Confidence: **Alta**
- On Nov 29, 2006 Ian Buck (NVIDIA) gave a Stanford EE380 colloquium titled "Computing on the GPU: GeForce 8800 & NVIDIA CUDA". This shows CUDA was public alongside the 8800 launch in late 2006. — [Stanford EE380 abstract](https://web.stanford.edu/class/ee380/Abstracts/061129.html)
  - Slide: "Novembro de 2006: GeForce 8800 + CUDA apresentados juntos em Stanford." Confidence: **Alta**
- The Computer History Museum (CHM) states that NVIDIA "had led the way in the 2000s in making GPUs more generalizable and programmable," especially with "the CUDA programming system, released in 2007." — [CHM blog, AlexNet source code release](https://computerhistory.org/blog/chm-releases-alexnet-source-code/)
  - Slide: "CUDA: anunciado em 2006, lançado em 2007." Confidence: **Alta**
- Fun origin anecdote, from a German gaming magazine: as a student, Buck linked 32 GeForce cards to play Quake 3, and this is framed as the seed of CUDA. — [GameStar.de](https://www.gamestar.de/artikel/,3444642.html)
  - Slide: "Antes do CUDA: um estudante juntou 32 GeForces para rodar Quake 3." Confidence: **Média** (popular-press framing, not checked in detail; widely repeated, said to be an 8K-resolution Quake 3 wall)

### Inferences
- Story for the class: "a gaming chip + a PhD thesis = the tool you'll learn today." The G80 made every core general-purpose, and that is what made the C-like CUDA model possible.

### Gaps
- No primary NVIDIA press release confirming the exact G80 launch date (widely given as Nov 8, 2006) or the CUDA SDK 1.0 date (widely given as June 2007, with a public beta in Feb 2007) was fetched this session. Both are well known but should be marked "≈" or checked before printing exact days.
- John Nickolls died in 2011 (widely reported). Not verified this session.

## 2. Tesla and Fermi for science (FP64, ECC) and Jensen Huang's bet on compute

### Takeaway
Putting CUDA on every consumer GeForce was a costly, multi-year bet that investors doubted. Huang has said it raised costs about 50% when NVIDIA was a ~35% gross-margin company, and that market cap fell to about $1.5B. By 2010, NVIDIA Tesla GPUs powered three of the top five supercomputers.

### Cited Findings
- Huang (on the Lex Fridman podcast, as reported) said putting CUDA on GeForce "increased our cost by 50%" when "we were a 35% gross margin company", and that "our market cap went down to like one and a half billion dollars." — [Wccftech, reporting Huang's interview](https://wccftech.com/nvidia-ceo-reveals-how-the-company-survived-an-existential-threat-after-forcing-cuda-on-gaming-gpus/)
  - Slide: "A aposta: CUDA em toda GeForce aumentou o custo ~50%; a NVIDIA chegou a valer ~US$ 1,5 bi." Confidence: **Média** (Huang's own recollection via secondary reporting; check the exact quote in the podcast if used verbatim)
- Shareholders and analysts complained and scoffed at the CUDA investment. — [Yahoo Finance / AOL, "Going all-in with Nvidia"](https://ca.finance.yahoo.com/news/going-all-in-with-nvidia-how-jensen-huangs-high-stakes-bets-paid-off-113053891.html)
- NVIDIA stock fell about 80% between Dec 2007 and Dec 2008. That drop mixed the financial crisis, earnings misses and CUDA costs, so don't attribute it to CUDA alone. — [Proactive Investors](https://www.proactiveinvestors.com.au/companies/news/1019922/jensen-huang-s-big-bet-nvidia-s-future-on-the-line-once-again-1019922.html)
  - Slide: "2008: ação da NVIDIA caiu ~80% (crise + aposta no CUDA)." Confidence: **Média**
- Contemporary press covered the bet as it happened: Fortune's 2008 profile "Nvidia CEO Jen-Hsun Huang's chip shot". — [Fortune, 2008-08-27](https://fortune.com/2008/08/27/nvidia-ceo-jen-hsun-huangs-chip-shot/)
- November 2010: NVIDIA said Tesla GPUs powered three of the world's top five supercomputers. — [NVIDIA press release (zh-tw), 2010-11-17](https://www.nvidia.com/zh-tw/about-nvidia/press-releases/2010/world-top-five-supercomputers-powered-by-tesla-20101117)
  - Slide: "2010: 3 dos 5 supercomputadores mais rápidos do mundo usavam GPUs NVIDIA Tesla." Confidence: **Alta**

### Inferences
- The economic logic of "one chip for gaming and science" (Q8) was also the risky part: every gamer subsidised hardware few of them used, until science and later AI became the customers.

### Gaps
- Fermi (GF100, 2010) details were not fetched from a primary source this session. Widely documented: the first NVIDIA architecture with ECC memory, much higher double-precision (FP64) throughput (half the FP32 rate on Tesla parts), and an L1/L2 cache hierarchy. The Tesla M2050 used in Tianhe-1A was a Fermi part. Verify against NVIDIA's Fermi whitepaper before stating exact ratios.
- The first Tesla-brand compute product (Tesla C870, 2007) was not verified this session.

## 3. GPU supercomputers: Tianhe-1A, Titan, Summit, Frontier, El Capitan, LineShine; accelerator share of TOP500

### Takeaway
GPU supercomputers have led the TOP500 several times in 15 years. Tianhe-1A (China, 2010) was the first GPU-accelerated #1, Titan (2012) and Summit (2018) were NVIDIA-powered at Oak Ridge, and Frontier (2022), the first official exascale machine, used AMD GPUs. As of the 68th list (Nov 16, 2026) China's LineShine is #1 at 2.198 EF and El Capitan is #2. More than half the list uses accelerators.

### Cited Findings
- **Tianhe-1A** (National Supercomputing Center, Tianjin): #1 on the Nov 2010 TOP500 at 2.57 petaflop/s Linpack, the first time a Chinese system topped the list. It had 14,336 Intel Xeon CPUs and 7,168 NVIDIA Tesla (M2050) GPUs. Jaguar (Oak Ridge, a CPU-only Cray) was second at 1.75 PF. — [TOP500 news](https://www.top500.org/news/china-grabs-supercomputing-leadership-spot-in-latest-ranking-of-worlds-top-500-supercomputers/); [TOP500 Nov 2010 list](https://top500.org/lists/top500/2010/11/); [IEEE Spectrum](https://spectrum.ieee.org/china-builds-worlds-fastest-supercomputer)
  - Slide: "2010: Tianhe-1A, primeiro nº 1 do TOP500 movido a GPUs (7.168 GPUs NVIDIA): 2,57 petaflops." Confidence: **Alta** (NVIDIA's own release gives 2.507 PF; 2.57 is the TOP500 headline)
- **Titan** (Oak Ridge, Cray XK7): operational Oct 29, 2012, #1 on the Nov 2012 TOP500, decommissioned Aug 2, 2019. It had 18,688 AMD Opteron CPUs plus 18,688 NVIDIA Tesla K20 GPUs. — [ORNL news](https://www.ornl.gov/news/ornls-supercomputer-named-worlds-most-powerful); [OLCF: ORNL debuts Titan](https://www.olcf.ornl.gov/2012/10/29/ornl-debuts-titan-supercomputer/)
  - Slide: "Titan (2012): uma GPU NVIDIA para cada CPU, 18.688 de cada." Confidence: **Alta** (the 17.59 PF Linpack figure is widely cited but was not re-checked this session)
- **Summit** (Oak Ridge, IBM): 4,356 nodes, each with two 22-core POWER9 CPUs and six NVIDIA V100 GPUs (about 26,000 GPUs). Summit's later HPL was 148.8 PF, with HPL-AI (mixed precision) about 445 PF. — [OSTI report](https://www.osti.gov/servlets/purl/2224161); [The Next Platform](https://www.nextplatform.com/2022/05/30/frontier-step-by-step-over-decades-to-exascale/)
  - Slide: "Summit (2018): 27 mil GPUs V100; em precisão mista, ~3x mais rápido." Confidence: **Alta** for the configuration. The GPU total (4,356 × 6 = 26,136) is computed, so round to "~26 mil".
- **Frontier** (Oak Ridge, HPE/AMD): 59th TOP500 (May 2022), "the first true exascale machine" at 1.102 EF HPL. It uses AMD EPYC CPUs and AMD Instinct MI250X GPUs. China probably had exascale-class systems that were never submitted to TOP500. — [TOP500 news: Frontier first to break the exaflop ceiling](https://top500.org/news/ornls-frontier-first-to-break-the-exaflop-ceiling/); [Tom's Hardware](https://www.tomshardware.com/news/amd-powered-frontier-supercomputer-breaks-the-exascale-barrier-now-fastest-in-the-world)
  - Slide: "2022: Frontier, primeira máquina exascale oficial (10¹⁸ operações/s), com GPUs AMD, não NVIDIA." Confidence: **Alta**
- **El Capitan** (LLNL, HPE Cray EX255a, AMD MI300A APUs): #1 on the Nov 2025 list at 1.809 EF. JUPITER Booster (Germany) became Europe's first exascale system. — [TOP500 news, 66th list](https://top500.org/news/el-capitan-retains-1-as-jupiter-becomes-europes-first-exascale-system-in-the-66th-top500-list/); [TOP500 Nov 2025](https://top500.org/lists/2025/11)
  - Slide: "El Capitan (EUA): 1,8 exaflops, nº 1 entre nov/2024 e nov/2025." Confidence: **Alta** for the Nov 2025 figure. El Capitan's debut on the Nov 2024 list was not re-fetched.
- **LineShine** (National Supercomputing Centre, Shenzhen, China): new #1 in June 2026 at 2,198.40 TFlop/s (2.198 EF) with 13,789,440 cores. It stayed #1 on the 68th list (SC26, Chicago, Nov 16, 2026) with the top 10 unchanged. Five systems on the list are at or above 1 EF (LineShine, El Capitan 1.809, Frontier 1.353, Aurora 1.012, JUPITER 1.000). — [TOP500 June 2026 highlights](https://www.top500.org/lists/top500/2026/06/highs); [HPCwire, 2026-11-16](https://www.hpcwire.com/2026/11/16/no-change-at-the-top-of-top500-lineshine-still-no-1/); [TOP500.org home, Nov 2026 release](https://top500.org/)
  - Slide: "Hoje (nov/2026): nº 1 é o chinês LineShine, 2,2 exaflops." Confidence: **Alta** for rank and Rmax. LineShine's accelerator type was not found in the sources checked.
- **Accelerator share:** June 2026: "276 systems on the list are using accelerator/co-processor technology, up from 255 six months ago." That is 55% of the 500. Of these, 107 use NVIDIA Hopper, 62 NVIDIA Ampere, and 32 AMD Instinct. — [TOP500 June 2026 highlights](https://www.top500.org/lists/top500/2026/06/highs)
  - Slide: "Mais da metade dos 500 supercomputadores do mundo usa aceleradores (276/500, jun/2026)." Confidence: **Alta** for the June 2026 count. Network World reported 291 (58.2%) for Nov 2025, which conflicts with TOP500's stated 255 for that list ([Network World](https://www.networkworld.com/article/4249297/chinas-lineshine-remains-worlds-fastest-supercomputer.html)), so prefer TOP500's own numbers.
- Total list performance (Nov 2025) was 19.57 EF HPL. — [Network World](https://www.networkworld.com/article/4249297/chinas-lineshine-remains-worlds-fastest-supercomputer.html). Confidence: **Média**
- Context: new-system turnover on the Nov 2026 list hit a historic low (27–28 new systems), and commentators blame the AI data-center boom for drawing hardware away from TOP500-submitted machines. — [TOP500.org](https://top500.org/); [ITPro](https://www.itpro.com/infrastructure/the-ai-data-center-boom-is-sapping-the-strength-of-the-top500)

### Inferences
- "Kill your CUDA monopoly assumption" slide: the first official exascale machine (Frontier) and El Capitan both use AMD GPUs, programmed largely through HIP, a CUDA-like model. So the CUDA *programming model* won even where NVIDIA *hardware* didn't.
- Scale for astronomers: Tianhe-1A (2.57 PF, 2010) to LineShine (2,198 PF, 2026) is about 850× in 16 years.

### Gaps
- The share of total TOP500 *performance* (not system count) from accelerated systems was not found on the pages fetched. TOP500 does publish it in list statistics, so check the "Statistics → Accelerator/Co-processor" view at top500.org before printing a percentage.
- Titan's 17.59 PF and Summit's June 2018 debut figure (122.3 PF) are widely known but were not re-verified this session.
- No Brazilian system (e.g., LNCC's Santos Dumont) was researched. That would be a nice local hook, but it is not sourced here.

## 4. Folding@home on GPUs (2006 with ATI) and the COVID-19 exaflop (2020)

### Takeaway
Folding@home released a beta GPU client for ATI Radeon X1900-series cards on Oct 2, 2006, a month before CUDA was announced, claiming 20–40× over CPUs. In March 2020, volunteers fighting COVID-19 pushed it past 1 exaflop, mostly with GPUs. That beat any supercomputer of the time, two years before Frontier.

### Cited Findings
- Folding@home's GPU beta (developed with ATI) launched around Oct 2, 2006 for ATI X19xx (R580) cards, with no NVIDIA support at first. The project claimed it was 20–40× faster than its CPU clients. — [AnandTech](https://anandtech.com/show/2095/3); [Slashdot, 2006-10-02](https://slashdot.org/story/06/10/02/2139222/foldinghome-releases-gpu-client); [Folding@home blog, Sept 2006](https://foldingathome.org/?p=12591)
  - Slide: "Out/2006: Folding@home já rodava em GPUs ATI, 20–40x mais rápido que CPU (segundo o projeto)." Confidence: **Alta** for the date and hardware, **Média** for the speedup (the project's own claim).
- Folding@home passed 1 exaflop around Mar 25, 2020. Estimates were about 1.5 EF from roughly 4.63 M CPU cores and about 430,000 GPUs, about 10× Summit's 148.6 PF. NVIDIA said more than 356,000 of the GPUs were NVIDIA, and the total later topped 2.4 EF. Caveat: it is a distributed network, not one machine. — [NVIDIA blog](https://blogs.nvidia.com/blog/foldingathome-exaflop-coronavirus/); [AnandTech](https://www.anandtech.com/show/15661/folding-at-home-reaches-exascale-1000000000000000000-operations-per-second-for-covid-19); [TechCrunch](https://techcrunch.com/2020/03/26/coronavirus-pushes-foldinghomes-crowdsourced-molecular-science-to-exaflop-levels)
  - Slide: "Mar/2020: PCs de voluntários contra a COVID somaram >1 exaflop, 2 anos antes do 1º supercomputador exascale." Confidence: **Alta** for the threshold, **Média** for exact counts (sources differ).
- Growth was very fast: after the COVID call went out on Mar 15, 2020, hundreds of thousands of home PCs joined within 10 days. — [NVIDIA blog](https://blogs.nvidia.com/blog/foldingathome-exaflop-coronavirus/)

### Inferences
- A good "citizen science" hook for astronomers, who know BOINC/SETI@home-style projects.

### Gaps
- The precise 2006 GPU client used ATI's pre-CUDA programming path (often described as Brook/"Close to Metal"), not fully verified here.

## 5. AlexNet (2012), tensor cores (2017) and the transformer/ChatGPT boom

### Takeaway
AlexNet was trained for 5–6 days on two consumer GTX 580 (3 GB) GPUs, in Krizhevsky's bedroom at his parents' house. It won ILSVRC-2012 with 15.3% top-5 error against 26.2% for the runner-up, and that gap convinced the field that GPU-trained deep nets work. CHM released the original code in March 2025.

### Cited Findings
- Verbatim from the paper: "Our network takes between five and six days to train on two GTX 580 3GB GPUs." — [Krizhevsky, Sutskever, Hinton, NeurIPS 2012 (PDF)](https://papers.nips.cc/paper_files/paper/2012/file/c399862d3b9d6b76c8436e924a68c45b-Paper.pdf) (text extracted locally from the PDF)
  - Slide: "AlexNet: 2 placas de videogame (GTX 580, 3 GB), 5–6 dias de treino." Confidence: **Alta**
- ILSVRC-2012: "a winning top-5 test error rate of 15.3%, compared to 26.2% achieved by the second-best entry." The network had 60 M parameters and 650,000 neurons. — [AlexNet paper](https://papers.nips.cc/paper_files/paper/2012/file/c399862d3b9d6b76c8436e924a68c45b-Paper.pdf)
  - Slide: "Erro de 15,3% contra 26,2% do 2º lugar, um salto de ~11 pontos." Confidence: **Alta**
- Same paper: "All of our experiments suggest that our results can be improved simply by waiting for faster GPUs and bigger datasets." This is a prophetic line, fine to quote since it is under 15 words: "simply by waiting for faster GPUs and bigger datasets". — [AlexNet paper](https://papers.nips.cc/paper_files/paper/2012/file/c399862d3b9d6b76c8436e924a68c45b-Paper.pdf)
  - Slide: "A profecia de 2012: 'basta esperar por GPUs mais rápidas e mais dados'." Confidence: **Alta**
- CHM: AlexNet was trained "on a computer with two NVIDIA cards in Krizhevsky's bedroom at his parents' house." It grew from his earlier CUDA code "cuda-convnet" (for CIFAR-10), extended to multi-GPU, with about a year of iteration. Hinton's quip: "Ilya thought we should do it, Alex made it work, and I got the Nobel Prize." — [CHM blog](https://computerhistory.org/blog/chm-releases-alexnet-source-code/)
  - Slide: "A IA moderna começou num quarto, na casa dos pais do Alex Krizhevsky." Confidence: **Alta**
- CHM, with Google, released the original 2012 AlexNet source code on GitHub on Mar 20, 2025, after about five years of negotiation. — [CHM press release](https://computerhistory.org/press-releases/chm-makes-alexnet-source-code-available-to-the-public/); [GitHub: computerhistory/AlexNet-Source-Code](https://github.com/computerhistory/AlexNet-Source-Code); [IEEE Spectrum](https://spectrum.ieee.org/alexnet-source-code)
  - Slide: "Desde mar/2025, o código original do AlexNet (em CUDA) está no GitHub." Confidence: **Alta**

### Inferences
- AlexNet links straight to the class: it was hand-written CUDA (cuda-convnet), the same skill the students are learning.

### Gaps
- Tensor cores (Volta V100, 2017), the transformer paper ("Attention Is All You Need", 2017) and the ChatGPT launch (Nov 30, 2022) are well known but were not fetched from primary sources this session. Summit's six V100s per node (Q3) indirectly confirm that V100s were deployed by 2018. Verify on NVIDIA's Volta page / arXiv 1706.03762 / OpenAI's blog before printing dates.
- Hinton shared the 2024 Nobel Prize in Physics, as implied by the CHM quote. The year and co-laureate (Hopfield) were not fetched.

## 6. Crypto mining, GPU shortages, LHR cards, and the Ethereum Merge

### Takeaway
Ethereum mining drained the GPU market. In Feb 2021 NVIDIA added a "Lite Hash Rate" limiter to the RTX 3060 that halved Ethash performance, plus separate CMP mining cards. The Merge to proof-of-stake (Sept 15, 2022) ended GPU mining of ETH, and NVIDIA dropped the limiter about a month later.

### Cited Findings
- Feb 18, 2021: NVIDIA said RTX 3060 drivers would cut Ethereum mining performance by about 50%, triggered by Ethash/Dagger-Hashimoto-like workloads. It launched CMP ("Cryptocurrency Mining Processor") cards for miners, under the line "GeForce Is Made for Gaming, CMP Is Made to Mine". — [NVIDIA blog, 2021-02-18](https://blogs.nvidia.com/blog/2021/02/18/geforce-cmp); [Tom's Hardware](https://www.tomshardware.com/news/nvidia-announces-cryptocurrency-mining-processor-gpu-line)
  - Slide: "2021: a NVIDIA 'sabotou' suas próprias placas para mineradores (LHR: ~50% do hash rate)." Confidence: **Alta**
- The limiter was briefly bypassed: NVIDIA's own GeForce 470.05 beta driver accidentally removed it in March 2021. Tests found RTX 3060 LHR at about 20–22 MH/s, half of an unlocked card. — [XDA Developers](https://www.xda-developers.com/nvidia-rtx-3060-hash-rate-limiter-unlocked/); [Tom's Hardware LHR tests](https://www.tomshardware.com/uk/news/geforce-lhr-graphics-cards-tested-in-ethereum)
  - Slide: "O limitador vazou: um driver beta da própria NVIDIA desbloqueou a mineração." Confidence: **Alta**
- Ethereum switched to proof-of-stake on Sept 15, 2022 ("the Merge"). About a month later NVIDIA removed LHR, which PC Gamer called "mostly meaningless" by then. — [PC Gamer](https://www.pcgamer.com/nvidia-kills-mostly-meaningless-crypto-mining-limiter-on-rtx-30-series-gpus); [Shacknews](https://shacknews.com/article/132667/nvidia-removes-lite-hash-rate-crypto-limiter-rtx-30?amphtml=1)
  - Slide: "15/set/2022: Ethereum deixa de ser minerado com GPUs e o limitador vira peça de museu." Confidence: **Alta**

### Inferences
- A good aside on why GPUs are good at SHA-like and memory-hard hashing: massively parallel, identical, independent work. That is the same property that makes N-body or image processing fast.

### Gaps
- The 2017–2018 shortage and NVIDIA's crypto-related revenue write-down (2018), plus price-inflation statistics for 2020–2022, were not researched this session.

## 7. NVIDIA market capitalization milestones (dated)

### Takeaway
NVIDIA went from about $1.5B (Huang's recollection of the CUDA-bet low point) to the first $5T company in October 2025. Market values change daily, so always state the date.

### Cited Findings
- **May 30, 2023:** briefly crossed $1 trillion intraday, the first chipmaker ever to do so. It retreated below in the afternoon. TSMC, the next-largest chipmaker, was about $535B. — [Bloomberg via BNN](https://www.bnnbloomberg.ca/nvidia-surge-results-in-historic-1-trillion-market-valuation-1.1926528); [Fortune](https://fortune.com/2023/05/30/nvidia-hits-trillion-dollar-mark/)
  - Slide: "30/mai/2023: primeira fabricante de chips a valer US$ 1 trilhão." Confidence: **Alta**
- **June 18, 2024:** became the world's most valuable company at $3.34T, passing Microsoft (about $3.32T) and Apple. It was the first semiconductor firm ever at #1. It went from $2T to $3T in 96 days (Bespoke Investment Group). — [CNN](https://amp.cnn.com/cnn/2024/06/18/markets/nvidia-largest-public-company); [Reuters via Inc.](https://www.inc.com/reuters/nvidia-beats-apple-microsoft-most-valuable-company-world.html)
  - Slide: "18/jun/2024: empresa mais valiosa do mundo (US$ 3,34 tri)." Confidence: **Alta** (the lead was held only briefly at first; it traded places with Microsoft and Apple during 2024–2025)
- **Early July 2025:** first company ever above $4T. — [SCMP (Reuters)](https://www.scmp.com/news/world/united-states-canada/article/3330810/nvidia-becomes-worlds-first-us5-trillion-company-ai-boom-powers-meteoric-rise)
  - Confidence: **Alta** for the month. The exact day (widely reported as July 9, 2025) was not fetched.
- **Oct 29, 2025:** first company to close above $5T, at $207.04 a share, about $5.03T. Microsoft (about $4.03T) and Apple (about $4.0T) were next. — [SCMP (Reuters)](https://www.scmp.com/news/world/united-states-canada/article/3330810/nvidia-becomes-worlds-first-us5-trillion-company-ai-boom-powers-meteoric-rise); [Fortune](https://fortune.com/2025/10/29/nvidia-first-5-trillion-company-ceo-jensen-huang-500-billion-revenue-blackwell-rubin-gpus-china/); [OPB/NPR](https://www.opb.org/article/2025/10/29/ai-chipmaker-nvidia-is-the-first-dollar5-trillion-company)
  - Slide: "29/out/2025: primeira empresa da história a valer US$ 5 trilhões." Confidence: **Alta**

### Inferences
- About $1.5B (around 2008, per Huang) to $5T (2025) is roughly 3,000×. That is arithmetic from the two figures, so present it as "≈" and note the low point is Huang's recollection.

### Gaps
- NVIDIA's market cap as of Nov 2026 (class week) was not checked. If shown, look it up the day before and date it. No investment commentary.

## 8. Why CUDA won, and the fate of the alternatives (OpenCL, ROCm/HIP, oneAPI/SYCL, OpenACC); the "CUDA moat"

### Takeaway
CUDA had about a two-year head start (2006/07 vs OpenCL 1.0 in Dec 2008) and a C-like model that ran on every NVIDIA gaming card. A decade of libraries, tuning and teaching built up on top of it. Today's "moat" is mostly that accumulated software and know-how, not the compiler. AMD's answer (HIP) is itself a near-clone of CUDA.

### Cited Findings
- OpenCL 1.0 was ratified and published by Khronos on Dec 9, 2008 (SIGGRAPH Asia, Singapore). Apple proposed the draft about six months earlier for Mac OS X Snow Leopard. AMD, NVIDIA, Intel and ARM backed it, and NVIDIA announced full support. Khronos billed it as the first open, royalty-free standard for cross-platform parallel programming. — [Macworld](https://www.macworld.com/article/137413/2008/12/opencl.html); [The Register](https://www.theregister.com/2008/12/09/opencl_1_released/); [MacRumors](https://macrumors.com/2008/12/09/opencl-1-0-specification-completed-and-released)
  - Slide: "OpenCL (padrão aberto, ideia da Apple) chegou em dez/2008, quase 2 anos depois do CUDA." Confidence: **Alta**
- The Register's analysis "Just how deep is Nvidia's CUDA moat really?" says the moat is a head start in developer habits and existing codebases. It is "very real" for low-level kernel programming, because code must be ported and re-optimized, but it matters less for users of high-level frameworks (PyTorch etc.). AMD's HIPIFY tool automates CUDA-to-HIP translation, though not perfectly. — [The Register, 2024-12-17](https://www.theregister.com/2024/12/17/nvidia_cuda_moat/)
  - Slide: "O 'fosso' do CUDA não é o compilador: são 15+ anos de código, bibliotecas e gente treinada." Confidence: **Alta** (analysis/opinion from a reputable outlet)
- HIP is a "portability platform" that is close to a CUDA clone, so code ports with minimal changes. AMD's own docs say smaller differences "often require manual intervention." — [DEV Community (secondary, opinion)](https://dev.to/mr_manushukla/rocm-vs-cuda-in-2026-can-enterprises-actually-escape-cuda-lock-in-3dgp)
  - Slide: "A resposta da AMD (HIP) é... quase CUDA com outro nome: troca `cuda` por `hip`." Confidence: **Média** (the clone-like API is well known; this source is low-tier)
- Counterpoint: Wired (May 2026, via Slashdot) argues "CUDA proves Nvidia is a software company". Opinion pieces (Built In, Jan 2026) argue that working at higher abstraction layers lets teams move across CUDA, ROCm and others. — [Slashdot summary of Wired](https://tech.slashdot.org/story/26/05/11/2030223/); [Built In](https://builtin.com/articles/nvidias-cuda-future-ai-infrastructure)
  - Confidence: **Média** (opinion)
- Supporting evidence for the "same chip for gaming and science" economics: CUDA shipped on consumer GeForce cards (Huang's 50% cost remark, Q2), and AlexNet was trained on two consumer GTX 580s (Q5). — [Wccftech](https://wccftech.com/nvidia-ceo-reveals-how-the-company-survived-an-existential-threat-after-forcing-cuda-on-gaming-gpus/); [AlexNet paper](https://papers.nips.cc/paper_files/paper/2012/file/c399862d3b9d6b76c8436e924a68c45b-Paper.pdf)
  - Slide: "Toda placa de jogo vendida era também uma máquina CUDA: milhões de alunos e pesquisadores com GPU em casa." Confidence: **Alta** that CUDA ran on GeForce. The "millions" framing is inference.

### Inferences
- Suggested "why CUDA won" slide: (1) first mover, with a C dialect in 2007; (2) ran on cheap gaming cards (economies of scale); (3) libraries (cuBLAS, cuFFT, cuRAND, later cuDNN); (4) PTX virtual ISA for forward compatibility; (5) universities and courses; (6) AI arrived (AlexNet) when CUDA was the only mature option. Points 3–5 are standard, uncontroversial explanations but were not individually sourced this session (see Gaps).
- An irony for the slide: the exascale machines Frontier and El Capitan use AMD GPUs, yet they are programmed mostly through HIP, a CUDA look-alike. The *model* won, not just the vendor.

### Gaps
- Dates not fetched this session: cuBLAS/cuFFT shipped with early CUDA (2007); cuDNN released 2014; PTX's role in forward compatibility (NVIDIA CUDA docs); OpenACC 1.0 (Nov 2011; Cray, PGI, NVIDIA, CAPS); AMD ROCm (2016) and HIP; Intel oneAPI (announced 2018, 1.0 in 2020) using Khronos SYCL; Apple deprecating OpenCL (macOS 10.14, 2018). All widely documented but unverified here, so check before printing exact years.
- No quantitative market-share figure (e.g., % of AI accelerators or of TOP500 GPUs that are NVIDIA) beyond the TOP500 June 2026 counts (107 Hopper + 62 Ampere vs 32 AMD Instinct among accelerated systems).

## 9. Freely licensed images (Wikimedia Commons)

### Takeaway
Seven usable images with verified licenses, taken from the Commons API extmetadata (none were opened visually). Three are public domain or CC0 (no attribution legally required), and four are CC BY / CC BY-SA (attribution required, and share-alike for the Tianhe one).

### Cited Findings
1. **GeForce 8800 GTX board** — [File:NVIDIA GeForce 8800 GTX Board.jpg](https://commons.wikimedia.org/wiki/File:NVIDIA_GeForce_8800_GTX_Board.jpg). License: **Public domain**. Author: Hyins (own work, 2011-07-23).
   - Slide use: "A placa que começou tudo (nov/2006)."
2. **G80 GPU chip (package)** — [File:NVIDIA G80 GPU.jpg](https://commons.wikimedia.org/wiki/File:NVIDIA_G80_GPU.jpg). License: **Public domain**. Author: Hyins (own work, 2011-07-20).
3. **G80 die shot (GeForce 8800 GTX)** — [File:NVIDIA GeForce 8800GTX G80 Stack-DSC04539-DSC04554 - ZS-PMax (23648913974).jpg](https://commons.wikimedia.org/wiki/File:NVIDIA_GeForce_8800GTX_G80_Stack-DSC04539-DSC04554_-_ZS-PMax_(23648913974).jpg). License: **CC0**. Author: Fritzchens Fritz (Berlin), via Flickr, 2016-01-09. Same photographer also has CC0 die shots of the GTX 280 (GT200), GTX 1070 (GP104) and GTX 980 Ti (GM200) on Commons, useful for an "evolution of the die" slide.
4. **Titan supercomputer (ORNL)** — [File:Titan supercomputer (12507365975).jpg](https://commons.wikimedia.org/wiki/File:Titan_supercomputer_(12507365975).jpg). License: **CC BY 2.0**. Author: Oak Ridge National Laboratory. Alternative: [File:Titan, 2013 (49912802521).jpg](https://commons.wikimedia.org/wiki/File:Titan,_2013_(49912802521).jpg), CC BY 2.0, OLCF at ORNL.
5. **Summit supercomputer (ORNL)** — [File:Summit Supercomputer 2018.jpg](https://commons.wikimedia.org/wiki/File:Summit_Supercomputer_2018.jpg). License: **CC BY 2.0**. Author: OLCF at ORNL (2018-04-05).
6. **Frontier supercomputer (ORNL)** — [File:Frontier Supercomputer (2).jpg](https://commons.wikimedia.org/wiki/File:Frontier_Supercomputer_(2).jpg). License: **CC BY 2.0**. Author: OLCF at ORNL (2022-06-01; Flickr original https://www.flickr.com/photos/olcf/52117623843/).
7. **Tianhe-1 supercomputer** — [File:Tianhe-1 supercomputer.jpg](https://commons.wikimedia.org/wiki/File:Tianhe-1_supercomputer.jpg). License: **CC BY-SA 4.0**. Author: Nakrut (own work, 2017-07-15). Caveat: the title says "Tianhe-1", not "1A", and the photo was taken in 2017, so check the file description to see whether it shows the 1A system or a display unit before captioning it "Tianhe-1A".

Suggested attribution format: "Foto: OLCF at ORNL, CC BY 2.0, via Wikimedia Commons". Licence data came from the [Commons API](https://commons.wikimedia.org/w/api.php) (extmetadata: LicenseShortName/Artist).

### Inferences
- A strong visual sequence: 8800 GTX board → G80 die → Titan → Summit → Frontier, roughly "from a gaming card to exascale".

### Gaps
- No freely licensed photo of El Capitan, LineShine, or Alex Krizhevsky's GTX 580 setup was searched. CHM's AlexNet images are likely not CC.
- Images were not inspected visually for quality or resolution.

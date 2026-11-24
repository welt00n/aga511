# GPUs in astronomy and in Brazilian science, plus the presenter's five videos

Notes for the opening of the GPU/CUDA class (IAG/USP, 2026-11-24, taught in Portuguese). Each fact gives a slide line (PT), the source, and a confidence level: **High** means a primary source was read directly; **Medium** means a secondary source or a search snippet only; **Low** means unverified or sources conflict. Research date: 2026-11-23.

---

## 1. GPUs in astronomy: the most vivid examples, with numbers

### Takeaway
Radio correlators and N-body gravity are the two showcase cases. CHIME's GPU correlator was called the most powerful radio correlator in existence (2020), and the Bonsai GPU tree code ran a Milky Way model at 24.77 Pflops on 18,600 GPUs (2014). For this class, the strongest hook is that GPU Monte Carlo radiative transfer codes, the presenter's own field, report 12x to more than 100x speedups.

### Cited Findings

**A. Radio astronomy correlators (CHIME, LOFAR, xGPU)**
- CHIME's GPU X-engine takes in 6.6 Tb/s of channelized data from an FPGA F-engine. It correlates 2048 receiver-polarizations across 400 MHz, which takes 8.39×10¹⁴ complex multiply-accumulates per second. It runs on AMD S9300x2 GPUs in liquid-cooled nodes, and the authors call it "the most powerful radio correlator currently in existence." Confidence **High** (abstract read). — [Denman et al. 2020, arXiv:2005.09481](https://arxiv.org/abs/2005.09481)
  - Slide line: *"CHIME (Canadá): GPUs correlacionam 2048 sinais, 6,6 Tb/s, quase 10¹⁵ operações/s."*
  - Caveat: CHIME's GPUs are **AMD with OpenCL, not CUDA**. That makes a nice point that "GPU ≠ só NVIDIA". The CHIME Pathfinder paper notes that most earlier GPU X-engines used **xGPU**, an optimized X-engine built on NVIDIA CUDA. — [CHIME Pathfinder X-engine, arXiv:1503.06202](https://arxiv.org/abs/1503.06202)
- The xGPU work, by Clark, La Plante and Greenhill (2011), reached up to 79% of peak, over 1 TFLOPS, on a single GeForce GTX 480 for cross-correlation. Confidence **Medium** (search summary of the arXiv PDF). — [arXiv:1107.4264](https://arxiv.org/pdf/1107.4264)
  - Slide line: *"2011: uma placa de videogame (GTX 480) correlaciona sinais de rádio a >1 TFLOPS."*
- LOFAR (Netherlands): the Cobalt correlator/beamformer is GPU-based, the third generation of LOFAR's software correlator. Cobalt 1 used 18 NVIDIA Tesla K10 GPUs in 9 nodes. Cobalt 2.0 (2019) uses 26 Tesla V100 GPUs in 13 nodes. Earlier LOFAR correlators ran on an IBM Blue Gene/P. Confidence **Medium** (search summaries of ASTRON pages and the arXiv paper). — [Broekema et al., arXiv:1801.04834](https://arxiv.org/abs/1801.04834); [ASTRON: Cobalt2.0](https://www.astron.nl/cobalt2-0-sets-the-stage-for-a-fully-multitasking-lofar/)
- In a comparison study, the Blue Gene/P correlator ran at 96% of peak against 32% on NVIDIA GPUs, but the GPUs were at least 4x more energy-efficient. This is a good "efficiency isn't everything; energy matters" point. Confidence **Medium**. — [van Nieuwpoort & Romein, arXiv:1702.00844](https://arxiv.org/abs/1702.00844)

**B. N-body simulations on GPUs (Bonsai)**
- Bonsai, a GPU gravitational tree code, reached 24.77 Pflops application performance (33.49 Pflops on the GPUs) on 18,600 GPUs of ORNL's Titan, for a 242-billion-particle Milky Way model. The 242-billion run was a timing and feasibility benchmark. The science run used 51 billion particles on Piz Daint (5,200 GPU nodes, 7.8 Pflops, 96% parallel efficiency). It was a **Gordon Bell finalist** at SC14. I could not confirm that it won, so do not say "winner." Confidence **High** for the numbers (paper title), **Medium** for the details. — [Bédorf et al., arXiv:1412.0659](https://arxiv.org/abs/1412.0659); [CSCS news 2014](https://www.cscs.ch/publications/news/2014/piz-daint-on-the-list-of-gordon-bell-prize-finalists)
  - Slide line: *"2014: a Via Láctea com 242 bilhões de partículas em 18.600 GPUs, 24,8 petaflops."*
  - Note: an ORNL press article says "51 million particles," which conflicts with the paper's 51 billion. Use 51 billion.

**C. Gravitational waves (LIGO/Virgo/KAGRA)**
- In the SPIIR low-latency pipeline, GPU filtering is 60 to 125 times faster than a single CPU core (Maxwell GPUs, 2017). That cut the whole pipeline's CPU usage by 21x. — [Guo et al., arXiv:1702.02256](https://arxiv.org/abs/1702.02256). Confidence **Medium**.
- SPIIR, a GPU-accelerated coherent search, had a median latency under 9 s in observing run O3, "the fastest among online pipelines." It was used for public alerts. — [Chu et al., arXiv:2011.06787](https://arxiv.org/abs/2011.06787). Confidence **Medium**.
  - Slide line: *"Ondas gravitacionais: GPUs ajudam a emitir o alerta em < 9 segundos (LIGO-Virgo O3)."*

**D. Monte Carlo radiative transfer on GPUs (the presenter's own field; best bridge to the class)**
- **GPUmonty** (Feb 2026) is a CUDA/C port of the relativistic MCRT code grmonty. Superphoton generation, sampling, tracking and scattering all run on the GPU. It is about **12x faster on one GPU**, limited mainly by register pressure, with errors below 1% and the expected N^-1/2 convergence. Confidence **Medium** (search summary of the arXiv abstract). — [arXiv:2602.13198](https://arxiv.org/abs/2602.13198)
  - Slide line: *"2026: GPUmonty, transferência radiativa Monte Carlo relativística em CUDA, ~12× mais rápida."*
- Dust temperature and SED calculation for the SUNRISE MCRT code, on a 2009 Tesla C1060: more than 100x faster than one CPU core and about 69x faster than 8 cores. — [arXiv:0907.3768](https://arxiv.org/abs/0907.3768). Confidence **Medium**.
- A GPU Monte Carlo dust scheme for AGN (2012) fell short of its theoretical 128x because of I/O and host-to-device memory transfers. This is a good teaching point: data transfer is often the bottleneck. — [arXiv:1203.2941](https://arxiv.org/abs/1203.2941). Confidence **Medium**.
- **Kratos-linerad** (2026) is a GPU MCRT code for spectral lines with imaging. No speedup figure was found. — [arXiv:2608.09340](https://arxiv.org/abs/2608.09340). Confidence **Medium**.

### Inferences
- The best order for slides is: CHIME (huge data rates) → Bonsai (huge N) → LIGO (speed equals faster alerts) → MCRT (the presenter's own spotted-star code). The last step moves from "the big projects" to "and you can do this too."
- Reported speedups (12x, 69x, 100x+, 60–125x) depend strongly on the baseline (one core or a full CPU). That is worth one sentence in class to keep the students skeptical.

### Gaps
- **EHT imaging and GPUs:** not verified. I found no source in this session showing that the M87* image reconstruction itself used GPUs. GPUs are widely used in the GRMHD simulation libraries that go with EHT work, but that is unverified here. Use the EHT image as a visual of "astronomy computing," not as a GPU claim.
- **Vera Rubin Observatory and SKA:** not researched in the time available. No GPU-specific numbers were verified. SKA's science data processing is largely planned around CPUs plus accelerators, but that is unverified, so do not put it on a slide.
- **MeerKAT GPU correlator/beamformer** details and **GADGET-4 GPU** were not verified.
- **xGPU authorship:** I used the 2011 Clark/La Plante/Greenhill paper as the source. Its link to the name "xGPU" comes from my knowledge and was not stated in the fetched text (Medium).

---

## 2. GRAPE: "astronomy's GPU before GPUs"

### Takeaway
At the University of Tokyo, astronomers built their own gravity chips, GRAPE (GRAvity piPE), starting in 1989. GRAPE-4 (1995) was the first machine to reach about 1 teraflop, and the team won Gordon Bell prizes in 1995 and 1996. It is the perfect ancestor story: one simple, massively repeated calculation (pairwise gravity) in dedicated hardware, attached to a host computer. That is the same host+device model as CUDA.

### Cited Findings
- The project began in **1989** with a University of Tokyo team led by **Daiichiro Sugimoto**. The first machine, **GRAPE-1**, was finished that autumn. Jun Makino later led the project. Confidence **Medium**: from search summaries of Makino/Sugimoto papers and the IAS history page, since direct fetch of IAS returned 403. — [IAS (Piet Hut): Hardware Projects, the GRAPE Family](https://www.ias.edu/piet/act/comp/hardware); [Makino, "First ten years of GRAPE" (IAU)](https://www.cambridge.org/core/services/aop-cambridge-core/content/view/85F6A61D6992CE3BE325587CEE0DB2EA/S0074180900206967a.pdf/first_ten_years_of_grape.pdf)
  - Note: a 1998 paper says the project started "10 years ago," which implies about 1988. Use "fim dos anos 1980 / 1989."
- GRAPE-1 speed: one source says "over 200 Mflops" at about 1% precision, and a Makino table lists 310 Mflops. Confidence **Low**, because the sources conflict. Say "algumas centenas de Mflops."
- **GRAPE-4** was completed in **1995** with a **peak of 1.08 Tflops**, for a total budget of 240 million yen (about US$2 million). — [Fukushige, Hut & Makino 1998, arXiv:astro-ph/9811419](https://arxiv.org/abs/astro-ph/9811419). Confidence **High** (paper read).
  - IAS describes it as the first computer rated at 1 Teraflops. It was built from 1692 chips of 640 Mflops each, and a Taiji paper gives about US$1.2 million for the hardware alone. Confidence **Medium**. — [IAS GRAPE page](https://www.ias.edu/piet/act/comp/hardware); [GRAPE-4: a teraflops machine for N-body simulations (IAU Symp.)](https://www.cambridge.org/core/services/aop-cambridge-core/content/view/B92FC7AF24CB00FA3D10AC9046EB175A/S0074180900001479a.pdf/grape4_a_teraflops_machine_for_nbody_simulations.pdf)
- For comparison, the 9000-processor ASCI Red reached a similar performance level for about US$50 million. — [arXiv:astro-ph/9811419](https://arxiv.org/abs/astro-ph/9811419). Confidence **High**.
  - Slide line: *"1995: astrônomos de Tóquio constroem o GRAPE-4, 1 teraflop por ~US$2 mi; o ASCI Red, de desempenho parecido, custou ~US$50 mi."*
- Gordon Bell prizes:
  - **1995:** Makino & Taiji, 112 Gflops sustained, on a simulation of a binary black hole in a galaxy core (128k particles, on 1/6 of GRAPE-4).
  - **1996:** Fukushige & Makino, 332 Gflops, on dark-matter halo formation (768k particles).
  - Confidence **High**. — [arXiv:astro-ph/9811419](https://arxiv.org/abs/astro-ph/9811419)
- **GRAPE-6** was finished in **2002** with a peak of **64 Tflops** (developed 1997–2002). — [Makino et al., arXiv:astro-ph/0310702](https://arxiv.org/abs/astro-ph/0310702). Confidence **Medium**.
- How it works: GRAPE hardware computes only the sum of forces on each particle from all others, as the innermost loop, and the host computer does everything else. GRAPE-1/3/5 used logarithmic arithmetic, GRAPE-2/4/6 used floating point, and GRAPE-DR moved to many simple SIMD processors. — [Wikipedia: Gravity Pipe](https://en.wikipedia.org/wiki/Gravity_Pipe). Confidence **Medium**.
  - Slide line: *"GRAPE = 'GRAvity piPE': hardware que só sabe fazer uma coisa, somar forças gravitacionais, muito rápido. O host faz o resto. Soa familiar? (host + device = CUDA)."*

### Inferences
- GRAPE-DR's move toward many simple SIMD processors mirrors where GPUs went. That is a neat "astronomers saw it coming" line, but it is my framing, not a quote.
- The GRAPE-4 vs ASCI Red cost comparison (about 25x cheaper) is my own arithmetic from the paper's figures.

### Gaps
- Wikipedia claims the name GRAPE was "an intentional reference to the Apple Inc. line of computers." That is **unverified**, so do not use it.
- I found **no freely licensed GRAPE board photo on Wikimedia Commons**: searches for GRAPE-4/6/DR and Gravity Pipe returned nothing relevant. Photos exist on the project and IAS pages but are not CC-licensed. To use one, ask the authors or cite it as "imagem: projeto GRAPE / Univ. Tóquio" under fair use for teaching. That decision is the presenter's.

---

## 3. Brazil: GPU supercomputers (Santos Dumont, Petrobras, USP/IAG)

### Takeaway
Santos Dumont (SDumont) at LNCC in Petrópolis was Brazil's first petaflop machine (2015). In 2024 it got a Petrobras-funded upgrade built on NVIDIA GH200 Grace Hopper superchips, reaching 14.29 PF Rmax and #89 on TOP500 (Nov 2024), then #148 on the newest list (Nov 2026). Petrobras runs the largest GPU machines in Latin America, such as Pégaso with 2,016 NVIDIA A100 GPUs. IAG/USP's own 2012 cluster was CPU-only.

### Cited Findings

**Santos Dumont (LNCC, Petrópolis-RJ)**
- **2015:** first facility in Brazil above 1 petaflop (1.1 PF). — [Pesquisa FAPESP, Mar 2024](https://revistapesquisa.fapesp.br/en/brazil-improves-its-supercomputer-infrastructure/). Confidence **High**.
- **2019:** expansion supported by the Libra oil consortium, led by Petrobras. FAPESP says it was "reconfigured to 5.1 petaflops," while a DCD report says the 2019 expansion added 1.85 PF. TOP500 lists the 2019 Bull Sequana X1000 part at Rmax 1.849 PF. Confidence **Medium**: sources differ, likely peak total vs Rmax of the new partition. — [Pesquisa FAPESP](https://revistapesquisa.fapesp.br/en/brazil-improves-its-supercomputer-infrastructure/); [TOP500 site page, LNCC](https://www.top500.org/site/50576)
  - A Commons photo shows the re-inauguration on 2019-11-25 (see section 5).
- **2024 upgrade:** Eviden (Atos group) won a US$19.4 million contract for five BullSequana XH3000 racks, including NVIDIA H100 (HGX) GPUs and Grace Hopper superchips, funded by Petrobras. — [DCD Brasil](https://www.datacenterdynamics.com/br/not%C3%ADcias/eviden-fornecera-upgrade-para-supercomputador-do-lncc-no-brasil/); [Eviden press release, Apr 2024](https://atos.net/es/2024/comunicados-de-prensa-es_2024_04_11/eviden-cuadruplica-la-capacidad-del-supercomputador-santos-dumont-del-lncc-para-satisfacer-las-crecientes-necesidades-de-la-comunidad-academica). Confidence **Medium** (search snippets).
  - Capacity figures disagree:
    - Press reports gave a total of "18.85 PF, +575%." — [Baguete](https://www.baguete.com.br/noticias/supercomputador-santos-dumont-aumenta-capacidade-em-575)
    - FAPESP gave "22–25 PF" (planned) and about R$100 million paid by Petrobras.
  - Use the official TOP500 figures below.
- **TOP500 entry, "Santos Dumont":** BullSequana XH3000 with **NVIDIA GH200 Grace Hopper Superchip**, installed 2024, 68,064 cores, quad-rail InfiniBand NDR200.
  - Performance: **Rmax 14.29 PF**, Rpeak 20.26 PF, power 312 kW.
  - Rank history: **#89 (Nov 2024)**, #107 (Jun 2025), #122 (Nov 2025), #141 (Jun 2026), **#148 (Nov 2026)**.
  - Confidence **High** (TOP500 system page read). — [TOP500 system 180305](https://top500.org/system/180305)
  - Slide line: *"Santos Dumont (LNCC, Petrópolis): GPUs NVIDIA Grace Hopper, 14,3 petaflops; #89 do mundo em 2024."*
  - The federal government publicized it as "top 100 do mundo" and part of the Brazilian AI Plan. — [Agência Gov, Dec 2024](https://agenciagov.ebc.com.br/noticias/202412/supercomputador-santos-dumont-esta-no-top-100-dos-mais-poderosos-do-mundo). Confidence **Medium**.
- SDumont is the Tier-0 node of SINAPAD. As of Dec 2023 it had supported 430 projects and had more than 2,000 active users. — [Pesquisa FAPESP](https://revistapesquisa.fapesp.br/en/brazil-improves-its-supercomputer-infrastructure/). Confidence **High**.

**Petrobras**
- **Pégaso** (Atos), operating since Dec 2022, cost about R$300 million:
  - 21 PF peak and 678 TB of RAM.
  - **2,016 NVIDIA A100 GPUs**.
  - The largest in Latin America: #33 on first listing, later #45 (Nov 2023). The rank decline over time is expected.
  - Confidence **Medium**. — [Pesquisa FAPESP](https://revistapesquisa.fapesp.br/en/brazil-improves-its-supercomputer-infrastructure/); [Tecnoblog: "2.016 GPUs Nvidia A100"](https://tecnoblog.net/noticias/supercomputador-da-petrobras-com-2-016-gpus-nvidia-a100-e-entregue/); [HPCwire 2022](https://www.hpcwire.com/2022/07/24/petrobras-to-launch-atos-built-pegaso-supercomputer/)
  - Slide line: *"Petrobras Pégaso (2022): 2.016 GPUs A100, o maior da América Latina. Usado para imageamento sísmico."*
- **Gaia** (Dell), Aug 2023, R$76 million: 7.7 PF announced, with AMD EPYC CPUs and NVIDIA A100 GPUs, for seismic imaging algorithms at CENPES. TOP500 figures are about 6.97 PF Rmax and #164. — [Tecnoblog](https://tecnoblog.net/noticias/gaia-sera-o-proximo-supercomputador-da-petrobras-com-77-petaflops/); [Pesquisa FAPESP](https://revistapesquisa.fapesp.br/en/brazil-improves-its-supercomputer-infrastructure/). Confidence **Medium**.
- Petrobras owned **6 of Brazil's 9 TOP500 machines**, with 63 PF total at the end of 2022 and a goal of 80 PF. Petrobras announced R$500 million for five more supercomputers. — [Pesquisa FAPESP](https://revistapesquisa.fapesp.br/en/brazil-improves-its-supercomputer-infrastructure/); [Agência Petrobras](https://agencia.petrobras.com.br/en/w/inovacao/petrobras-investira-r-500-milhoes-na-compra-de-cinco-supercomputadores). Confidence **Medium**.

**USP / IAG / São Paulo**
- **IAG/USP cluster (2012):** SGI Altix ICE 8400 with 2,300 AMD Opteron cores, 4.6 TB of RAM and about 20 Tflops, worth more than US$1 million. It was funded by FAPESP with Unicsul's NAT, for simulations of stars, galaxies and the ISM, and initially served about 150 users. Its predecessor had 40 cores. It was **CPU-only**. Confidence **Medium**. — [Agência FAPESP](https://agencia.fapesp.br/the-university-of-sao-paulo-starts-operation-of-a-computer-cluster-for-astronomy/15176); [Pesquisa FAPESP](https://revistapesquisa.fapesp.br/en/astronomy-research-gets-a-boost/)
  - Slide line: *"2012: o cluster do IAG tinha ~20 Tflops em 2.300 núcleos de CPU. Hoje uma única GPU de consumo passa disso."* The second sentence is an inference (see below).
- Other São Paulo systems: UNICAMP's **Coaraci** (801 Tflops, Jan 2024, FAPESP/CCES) and CENAPAD-SP's Lovelace (388 Tflops). — [Pesquisa FAPESP](https://revistapesquisa.fapesp.br/en/brazil-improves-its-supercomputer-infrastructure/). Confidence **Medium**.

### Inferences
- The upgraded SDumont uses about 312 kW for 14.29 PF Rmax, which is roughly 46 GFlops/W. This is my own arithmetic from the TOP500 page.
- "One consumer GPU beats the 2012 IAG cluster": modern high-end consumer GPUs exceed 20 TFLOPS in FP32. That is from my knowledge and was not verified this session, and it is an FP32 vs FP64 comparison, so mark it as **Low** or reword it as "uma GPU moderna tem ordem de grandeza comparável."

### Gaps
- I found no source on any current **GPU** cluster at IAG/USP (the name "Alphacrucis" could not be confirmed with GPUs). Ask colleagues locally.
- The final 2024 SDumont GPU count (number of GH200 and H100) was not confirmed from an official LNCC page. The gov.br LNCC pages returned 401 or were empty.
- Rumors (2024) that SDumont might leave Petrópolis because of energy costs were not confirmed. Do not use.
- Current TOP500 ranks for Pégaso and Gaia (Nov 2026 list) were not checked.

---

## 4. The presenter's five YouTube videos

### Takeaway
All five pages could be read for metadata: title, channel, length, date, description and chapters, extracted from the page HTML. **I did not watch the videos or read transcripts**, so the key points come only from the official descriptions and chapter lists, plus labeled context.

### Cited Findings

**Video 1: "The history of CUDA"**
- [Video page](https://www.youtube.com/watch?v=Cmh1EHXjJsk)
- Channel: **Nvidia Tesla**. Length: **3:21**. Published: **2008-11-19**. About 11.8k views.
- Key points (from the description): **Ian Buck** talks about developing **Brook for GPUs at Stanford** and the path to a **C platform for GPUs**, which became CUDA.
- Use: the "origin story" clip. CUDA began as academic research on stream programming on graphics cards. Confidence **High** for metadata; content beyond the description was not seen.

**Video 2: "Intro to CUDA - An introduction, how-to, to NVIDIA's GPU parallel programming architecture"**
- [Video page](https://www.youtube.com/watch?v=IzU4AVcMFys)
- Channel: **NVIDIA**. Length: **5:33**. Published: **2011-08-04**. About 293k views.
- Chapters: Intro (0:00), What is CUDA (0:18), Benefits of CUDA (0:50), Is CUDA right for you (1:46), How does it work (2:25), Example (2:57), Conclusion (4:57).
- Key points: an official short overview of the CUDA architecture and programming model, with a worked example section. Useful as a 5-minute "what is CUDA" before the first kernel. Confidence **High** for metadata and chapters.
- Note: it is from 2011, so any hardware specs shown are dated.

**Video 3: "How Nvidia GPUs Compare To Google's And Amazon's AI Chips"**
- [Video page](https://www.youtube.com/watch?v=RBmOgQi4Fr0)
- Channel: **CNBC**. Length: **15:58**. Published: **2025-11-21**. About 2.25M views.
- Chapters: Introduction (0:00), GPUs for general compute (1:31), ASICs for custom cloud AI (5:07), On-device chips for edge AI (10:29), Geopolitics and power (13:21).
- Key points (from the description):
  - NVIDIA became the world's most valuable company on GPU sales for AI.
  - As **inference outpaces training**, smaller and cheaper custom **ASICs** are gaining ground: Google's TPU first, then Amazon, Meta, Microsoft, and OpenAI with Broadcom.
- Use: GPUs are general-purpose, while ASICs (like GRAPE!) are specialized. This gives a natural bridge to the GRAPE story. Confidence **High** for metadata.

**Video 4: "The Entire History of NVIDIA: From Gaming Graphics to AI Giant (1993–2026)"**
- [Video page](https://www.youtube.com/watch?v=qPAnu0LEadg)
- Presenter's note: "cool for a pipeline."
- Channel: **EE uchch**. Length: **13:28**. Published: **2026-10-31**. About 100 views; no chapters.
- Key points (from the description): founding by Jensen Huang and co-founders (1993), how GeForce changed gaming, how **CUDA transformed GPU computing**, and the AI era (H100, Blackwell).
- Caution: a very small, new channel, so its accuracy is unverified. Check any specific claim from it before putting it on a slide. Confidence **High** for metadata, **Low** for content reliability.
- Inference: "cool for a pipeline" probably means it works as a timeline/narrative arc (1993 → GeForce → CUDA → AI) for structuring the intro.

**Video 5: "GPU Tier List - Nvidia Edition!"**
- [Video page](https://www.youtube.com/watch?v=ykDuoq-MpHg)
- Presenter's note: "CUDA came also with the largest leap."
- Channel: **Linus Tech Tips**. Length: **28:46**. Published: **2023-02-15**. About 4.5M views.
- Key points (from the description and chapters): it ranks every NVIDIA GeForce generation from the FX 5000 to the RTX 40. Chapters run in order: FX 5000 (1:09), GeForce 6000 (3:18), 7000 (4:20), **GeForce 8000 (6:18)**, 9000 (8:21), 100, GTX 200 through 900, GTX 10 (20:50), RTX 20/GTX 16 (22:40), RTX 30 (24:24), RTX 40 (26:18).
- The presenter's note points to the **GeForce 8000 chapter (6:18)**. The GeForce 8800 GTX (G80) launched on **8 Nov 2006**, with 681 million transistors on a 90 nm, 480 mm² die. It was NVIDIA's **first unified-shader architecture ("Tesla")**. — [Wikipedia: GeForce 8 series](https://en.wikipedia.org/wiki/GeForce_8_series). Confidence **High** for these specs.
  - Slide line: *"Nov/2006: GeForce 8800 GTX: shaders unificados e a 1ª geração CUDA. O maior salto da história da NVIDIA."*

### Inferences
- A suggested intro arc:
  1. Brook/Stanford → CUDA (Video 1)
  2. G80 as "the big leap" (Video 5)
  3. What CUDA is (Video 2)
  4. GPUs vs ASICs today (Video 3), echoing GRAPE
  5. The whole story (Video 4)

### Gaps
- Video content beyond descriptions and chapter titles was not seen, and no transcripts were read.
- "G80 was the first CUDA-capable GPU" is my knowledge (CUDA was announced with G80 in Nov 2006). The Wikipedia page I fetched did not state it explicitly, so confidence is **Medium**. Check NVIDIA's CUDA history page if it will be a headline claim.
- I did not check how LTT actually rated the GeForce 8000 generation.

---

## 5. Free images: Wikimedia Commons (licenses checked through the Commons API)

### Takeaway
Five usable CC images were found: M87*, the CHIME telescope and its GPU X-engine, an SKA-Mid/MeerKAT dish, and Santos Dumont. **No free GRAPE image was found.**

### Cited Findings
1. **M87* black hole (EHT, 2019)**
   - [File:Black_hole_-_Messier_87_crop_max_res.jpg](https://commons.wikimedia.org/wiki/File:Black_hole_-_Messier_87_crop_max_res.jpg)
   - License: **CC BY 4.0**. Author: **Event Horizon Telescope** (via ESO, eso1907a), cropped and converted by the uploader.
   - Released 2019-04-10, from 1.3 mm observations taken 11 Apr 2017.
   - Credit line: "EHT Collaboration / ESO, CC BY 4.0." Confidence **High**.
2. **CHIME X-engine, the GPU correlator racks (shows "GPUs in astronomy" literally)**
   - [File:Canadian_Hydrogen_Intensity_Mapping_Experiment_-_X-engine.jpg](https://commons.wikimedia.org/wiki/File:Canadian_Hydrogen_Intensity_Mapping_Experiment_-_X-engine.jpg)
   - License: **CC BY-SA 4.0**. Author: **Z22** (own work, 2019-08-09). Confidence **High**.
3. **CHIME telescope, overall view**
   - [File:Canadian_Hydrogen_Intensity_Mapping_Experiment_-_overall.jpg](https://commons.wikimedia.org/wiki/File:Canadian_Hydrogen_Intensity_Mapping_Experiment_-_overall.jpg)
   - License: **CC BY-SA 4.0**. Author: **Z22** (2019-08-09). Confidence **High**.
   - Pairs with item 2: "the telescope" next to "the computer that is part of the telescope."
4. **SKA-Mid dish with MeerKAT dishes in the background (Sept 2025)**
   - [File:SKA-Mid_dish_with_MeerKAT_telescope_dishes_in_background.jpg](https://commons.wikimedia.org/wiki/File:SKA-Mid_dish_with_MeerKAT_telescope_dishes_in_background.jpg)
   - License: **CC BY 3.0**. Author: **SKAO**. Confidence **High**.
5. **Santos Dumont supercomputer, 2019 inauguration**
   - [File:Supercomputador_Santos_Dumont_(49128242028).jpg](https://commons.wikimedia.org/wiki/File:Supercomputador_Santos_Dumont_(49128242028).jpg)
   - Alternate: [File:Supercomputador_Santos_Dumont_(49128727856).jpg](https://commons.wikimedia.org/wiki/File:Supercomputador_Santos_Dumont_(49128727856).jpg)
   - License: **CC BY 2.0**. Author: **Ministério da Ciência, Tecnologia e Inovações** (Brasília, via Flickr), 2019-11-25. Confidence **High**.
   - These show the 2019 configuration, not the 2024 GH200 racks.

### Inferences
- The CC BY-SA images (CHIME) need the slide or deck credit to say "CC BY-SA 4.0." The deck does not need to be relicensed for a simple attributed use, but adaptations of the image itself would carry the share-alike obligation.

### Gaps
- **GRAPE board:** no CC/PD image on Commons (multiple searches). The options are to ask Makino's group or the IAS page owner, or to show a diagram drawn by the presenter (host ↔ GRAPE pipeline).
- The LNCC building (File:Lncc-frontal.png, File:Lncc-frente.jpg) exists on Commons, but its license was not checked.

# From 3D Graphics Hardware to the Programmable GPU and Early GPGPU (c. 1979–2008)

Format: each fact gives a **slide line (PT-BR)**, a confidence level (High / Medium / Low), and its source. Confidence: High means primary source or several solid sources agree; Medium means one reliable secondary source or a small conflict; Low means a single weak source or a disputed claim.

## SGI, the Geometry Engine and Hollywood (Jurassic Park, T2)

### Takeaway
Real-time 3D hardware grew out of Jim Clark and Marc Hannah's Geometry Engine (Stanford, 1981), which became the basis of Silicon Graphics. In the early 1990s SGI workstations at ILM were Hollywood's CGI machines (T2, Jurassic Park).

### Cited Findings
- 1981: The Geometry Engine, a VLSI vector processor by Jim Clark and Marc Hannah at Stanford, did roughly 6 million operations/s. SGI's first product, the IRIS 1000 (Nov 1983), was based on it. **Slide:** "1981: Jim Clark coloca a geometria 3D num chip, e nasce a Silicon Graphics." Confidence: High — [Wikipedia: Graphics processing unit](https://en.wikipedia.org/wiki/Graphics_processing_unit)
- ILM had used SGI workstations since 1987, and the two firms formed a joint venture called JEDI (Joint Environment for Digital Imaging). A 1990s SGI press release says ILM used more than 70 SGI workstations, Onyx systems among them. Confidence: Medium (SGI promotional material) — [IRIXNet archive: Hollywood / Jurassic Park](https://archive.irixnet.org/sgistuff/funstuff/hollywood/jpark.html); [TechSpot: History of Silicon Graphics](https://www.techspot.com/article/2142-silicon-graphics)
- Jurassic Park's on-screen control room used SGI gear on loan: four Indigo, seven Indigo Elan, two IRIS 4D/440 VGXT and four IRIS Crimson machines, per an SGI press release. The famous "It's a UNIX system! I know this!" scene shows a 3D file browser (fsn) on an SGI machine. **Slide:** "'It's a UNIX system!': o computador de Jurassic Park era um SGI de verdade." Confidence: Medium (models from an SGI press release; that the scene happens on an SGI is widely documented) — [IRIXNet archive](https://archive.irixnet.org/sgistuff/funstuff/hollywood/jpark.html); [Fabien Sanglard: Jurassic Park computers](https://fabiensanglard.net/jurrasic_park_computers/)
- SGI released a limited "Jurassic Classic" edition of the Crimson after the film. The Crimson (1992) was succeeded by the Onyx (1993). Confidence: Medium — [Wikipedia: SGI Crimson](https://en.wikipedia.org/wiki/SGI_Crimson)
- Sources credit SGI computers with creating T2's liquid-metal T-1000 effects, but none of the sources I found names the exact model. Confidence: Medium — [IRIXNet Hollywood index](https://archive.irixnet.org/sgistuff/funstuff/hollywood/index.html)

### Inferences
- A good story arc for the class: in 1993 Hollywood's dinosaurs needed SGI machines costing tens of thousands of dollars. Six years later a $200–300 PC card (GeForce 256) did hardware geometry. (The card price is not verified; see Gaps.)

### Gaps
- I found no primary ILM source on the hardware used for the T2 shots, or on the exact number of machines used to render Jurassic Park. The "85 workstations used in the demo that convinced Spielberg" figure appeared only in a search summary I could not verify, so leave it out.

## 3dfx Voodoo (1996) and its fate

### Takeaway
The 3dfx Voodoo Graphics card (first retail board in Oct 1996) brought 3D to consumer PCs. It handled 3D only, so a pass-through cable linked it to a separate 2D card. Overreach, notably buying STB, sank the company, and NVIDIA bought its assets in December 2000.

### Cited Findings
- The Voodoo Graphics chip went to manufacturing on 6 Nov 1995. The first retail card, Orchid Righteous 3D, shipped 7 Oct 1996. **Slide:** "1996: a 3dfx Voodoo leva o 3D para o PC de casa." Confidence: High — [Wikipedia: 3dfx](https://en.wikipedia.org/wiki/3dfx_Interactive); [Orchid press release (archived)](https://web.archive.org/web/19961018045105/http://www.orchid.com/pressrel/pr100796.html)
- The card did only 3D: the PC still needed a normal 2D card, linked by an external VGA pass-through cable. **Slide:** "A primeira placa 3D popular nem sabia desenhar o Windows: precisava de uma segunda placa e um cabo 'loop'." Confidence: High — [Wikipedia: 3dfx](https://en.wikipedia.org/wiki/3dfx_Interactive)
- By the end of 1997, Voodoo was "by far the most widely adopted 3D accelerator." Confidence: Medium — [Wikipedia: 3dfx](https://en.wikipedia.org/wiki/3dfx_Interactive)
- Voodoo2 introduced SLI (Scan-Line Interleave): two boards each drew alternate lines. Fun link: NVIDIA later reused the "SLI" name. Confidence: High for SLI itself — [Wikipedia: 3dfx](https://en.wikipedia.org/wiki/3dfx_Interactive)
- 3dfx bought board maker STB Systems for US$141M (14 Dec 1998), "one of the main contributors to 3dfx's downfall." Confidence: High — [Wikipedia: 3dfx](https://en.wikipedia.org/wiki/3dfx_Interactive); [CNN Money 1998 (archived)](https://web.archive.org/web/20011120191027/https://money.cnn.com/1998/12/14/technology/3dfx/index.htm)
- 15 Dec 2000: NVIDIA agreed to buy 3dfx graphics assets (patents, trademarks, brand, inventory) for $70M cash plus 1M shares. The shares were conditional. The deal closed 18 Apr 2001 with $55M paid at closing, net of a $15M bridge loan. NVIDIA's 2007 10-Q puts the total at about $74.2M. **Slide:** "2000: a NVIDIA compra o que restou da rival 3dfx por ~US$70 milhões." Confidence: High (SEC filings) — [3dfx 10-K (SEC)](https://www.sec.gov/Archives/edgar/data/1010026/000089161801500803/f72487e10-k.txt); [NVIDIA 10-Q FY2007 (SEC)](https://www.sec.gov/Archives/edgar/data/0001045810/000104581007000045/q208form10q.htm); [HotHardware](https://hothardware.com/reviews/nvidia-buys-3dfx)
- 3dfx ended product support on 15 Feb 2001 and filed for bankruptcy on 15 Oct 2002. Confidence: High — [SEC 8-K](https://www.sec.gov/Archives/edgar/data/1010026/000095013402012752/d00519e8vk.txt)

### Inferences
- The 3dfx story makes a good cautionary tale: leaders fall fast in this industry.

### Gaps
- The Voodoo 1 launch price was not verified (often quoted as ~$300, but I did not confirm it). Market-share percentages were not found.

## NVIDIA's founding, the NV1 failure, the Sega rescue and the RIVA 128

### Takeaway
NVIDIA was founded on 5 April 1993 by Jensen Huang, Chris Malachowsky and Curtis Priem, after planning at a Denny's in San Jose. It started with $40,000. Its first chip, the NV1 (1995), bet on non-triangle primitives and flopped. A $5M payment from Sega kept it alive, and the RIVA 128 (1997) saved the company.

### Cited Findings
- Founded 5 April 1993 by Jensen Huang, Chris Malachowsky and Curtis Priem. Confidence: High (NVIDIA official) — [NVIDIA corporate timeline](https://www.nvidia.com/en-us/about-nvidia/corporate-timeline/)
- The founders agreed to start the company in late 1992 at a Denny's on Berryessa Road, East San Jose. The restaurant later dedicated a booth to NVIDIA with a plaque. **Slide:** "A NVIDIA nasceu numa mesa de lanchonete (Denny's), tomando café." Confidence: High — [Wikipedia: Nvidia](https://en.wikipedia.org/wiki/Nvidia); [Fortune 2023](https://fortune.com/2023/06/01/nvidia-started-dennys-now-worth-trillion/); [PC Gamer: Denny's booth](https://www.pcgamer.com/nvidia-was-born-in-dennys-and-now-a-booth-in-the-east-san-jose-restaurant-has-been-dedicated-to-the-trillion-dollar-company)
- Initial capital was $40,000 in the bank, followed by $20M in venture funding from Sequoia, Sutter Hill and others. **Slide:** "Capital inicial: US$40 mil. Hoje: uma das empresas mais valiosas do mundo." Confidence: Medium (Wikipedia; the primary source not checked) — [Wikipedia: Nvidia](https://en.wikipedia.org/wiki/Nvidia)
- NV1 (announced 1995) was a "multimedia accelerator" that drew curved **quadratic / quadrilateral surfaces** instead of triangles. When Microsoft's DirectX standardized on triangles, it failed. **Slide:** "O primeiro chip da NVIDIA apostou em quadrados em vez de triângulos, e perdeu." Confidence: High for the failure. Note on terms: Wikipedia says "quadrilateral primitives", while other accounts say "quadratic texture mapping/surfaces". Use "curved quadratic surfaces" carefully — [Wikipedia: Nvidia](https://en.wikipedia.org/wiki/Nvidia); [Sega Retro: NVidia](https://segaretro.org/NVidia)
- Sega had contracted NVIDIA for a next-console chip (NV2). NVIDIA's approach was wrong, and Huang went to Sega and told its CEO to cancel the deal, while still asking for the payment. Sega president Shoichiro Irimajiri persuaded Sega to put **$5 million** into NVIDIA anyway. Huang said that gave NVIDIA "six months to live." **Slide:** "Salva pela Sega: US$5 milhões compraram 6 meses de vida." Confidence: High that it happened. Medium on framing: Wikipedia calls it an "investment", while PC Gamer, quoting Huang, calls it the final contract payment — [Wikipedia: Nvidia](https://en.wikipedia.org/wiki/Nvidia); [PC Gamer: Huang on Sega](https://www.pcgamer.com/hardware/graphics-cards/during-nvidias-formative-years-its-ceo-reckons-it-had-a-mission-statement-for-a-company-that-has-no-chance-of-success-but-it-was-fine-because-segas-ceo-thought-jensen-was-a-young-man-he-liked/)
- In 1996 Huang laid off more than half the staff (100 down to 40) to focus on the RIVA 128. Confidence: Medium — [Wikipedia: Nvidia](https://en.wikipedia.org/wiki/Nvidia)
- The RIVA 128 came out in August 1997, when NVIDIA had money for only one month of payroll. It sold about 1 million units in 4 months. **Slide:** "1997: com caixa para 1 mês de salário, a RIVA 128 vende 1 milhão em 4 meses." Confidence: Medium (Wikipedia) — [Wikipedia: Nvidia](https://en.wikipedia.org/wiki/Nvidia)
- NVIDIA's unofficial motto: "Our company is thirty days from going out of business." Confidence: Medium/High (widely repeated; Wikipedia) — [Wikipedia: Nvidia](https://en.wikipedia.org/wiki/Nvidia)
- IPO on 22 Jan 1999. The Xbox contract included a $200M advance. Confidence: Medium — [Wikipedia: Nvidia](https://en.wikipedia.org/wiki/Nvidia)

### Inferences
- "Thirty days from bankruptcy" set against today's NVIDIA is the strongest emotional hook for the opening.

### Gaps
- I could not fetch the IEEE Computer Society "Famous Graphics Chips: RIVA 128" article (HTTP 403), so the RIVA 128 transistor count is not verified. The Sequoia "overnight success" article did not load. The Computer History Museum oral histories were not consulted.

## GeForce 256 (1999): "the world's first GPU" and the controversy

### Takeaway
NVIDIA marketed the GeForce 256 (announced 31 Aug 1999, released 11 Oct 1999) as "the world's first GPU", a term it defined narrowly to fit the chip: single-chip hardware transform & lighting plus at least 10 million polygons/s. The word "GPU" and the hardware T&L idea both predate it, so treat "first GPU" as **marketing that worked**, not a neutral historical fact.

### Cited Findings
- NVIDIA's definition: "a single-chip processor with integrated transform, lighting, triangle setup/clipping, and rendering engines that is capable of processing a minimum of 10 million polygons per second." **Slide:** "1999: a NVIDIA inventa a palavra 'GPU'... ou quase." Confidence: High — [Wikipedia: GeForce 256](https://en.wikipedia.org/wiki/GeForce_256); [NVIDIA GPU definition page (old)](http://www.nvidia.com/object/gpu.html)
- NVIDIA's own timeline still says that in 1999 NVIDIA "invents the GPU." Confidence: High (it is NVIDIA's claim) — [NVIDIA corporate timeline](https://www.nvidia.com/en-us/about-nvidia/corporate-timeline/)
- **Controversy, part 1:** Sony used the term "GPU" for the Toshiba-designed graphics chip in the 1994 PlayStation. **Slide:** "Spoiler: o PlayStation 1 (1994) já tinha uma 'GPU'." Confidence: Medium-High — [Wikipedia: Graphics processing unit](https://en.wikipedia.org/wiki/Graphics_processing_unit)
- **Controversy, part 2:** Hardware T&L existed earlier: the Nintendo 64's Reality Coprocessor (1996) on consoles, and Mitsubishi's 3Dpro/2MP (1997) on workstations. Earlier dedicated graphics silicon includes the Namco Galaxian arcade hardware (1979), the TMS34010 (1986, the first fully programmable graphics processor) and SGI's Geometry Engine (1981). Confidence: Medium-High — [Wikipedia: Graphics processing unit](https://en.wikipedia.org/wiki/Graphics_processing_unit)
- Contemporary critics, 3dfx among them, said hardware T&L had little real-world value at launch and that a fast CPU could make up for it. The biggest gains came on cheap CPUs. Confidence: Medium — [Wikipedia: GeForce 256](https://en.wikipedia.org/wiki/GeForce_256); [AnandTech GeForce 256 review (archived)](https://web.archive.org/web/20120720100048/http://www.anandtech.com/show/391)
- Specs (Wikipedia / TechPowerUp): TSMC 220 nm, 120 MHz core (SDR), ~480 Mpixel/s fill rate, **~960 MFLOPS FP32**, ~13 W TDP. Transistors: Wikipedia gives **17 million**. NVIDIA-era press material is often quoted as ~23 million. **Treat the transistor count as disputed.** **Slide:** "GeForce 256: ~1 GFLOPS e ~13 W." Confidence: Medium (Wikipedia's table was partly garbled in my extract) — [Wikipedia: GeForce 256](https://en.wikipedia.org/wiki/GeForce_256); [TechPowerUp GPU DB](https://www.techpowerup.com/gpu-specs/geforce-256-ddr.c734)

### Inferences
- A suggested class framing: "NVIDIA didn't invent the graphics chip; it invented the *category name* GPU and made it stick." This is honest and engaging.

### Gaps
- I found no source for ATI's "VPU" (Visual Processing Unit) term in this research. It is commonly linked to the Radeon 9700 era (2002), but this is **unverified**, so do not put it on a slide without checking.
- The 17M vs 23M transistor count is unresolved.

## Programmable shaders (GeForce 3, 2001) and floating point (2002–2004)

### Takeaway
The GeForce 3 (Feb 2001, DirectX 8) made the pipeline programmable with vertex and pixel shaders. DirectX 9-class chips (ATI Radeon 9700 in Oct 2002, NVIDIA GeForce FX) brought floating-point shading. Together these made the GPU usable for math.

### Cited Findings
- GeForce 3 (NV20), February 2001: the first GPU with DirectX 8.0 programmable vertex and pixel shaders, 57 million transistors, 150 nm. That was ~15M more transistors than the Pentium 4 of the time. **Slide:** "2001: a GPU vira programável, e ganha mais transistores que o Pentium 4." Confidence: High for the shaders and 57M; Medium for the P4 comparison — [Tom's Hardware: GeForce3 at 25](https://www.tomshardware.com/pc-components/gpus/the-geforce3-launched-25-years-ago-underappreciated-at-launch-its-impact-shaped-the-industry); [Tom's Hardware 2001 review](https://www.tomshardware.com/reviews/high,294-2.html); [Jon Peddie: Happy birthday GeForce 3](https://www.jonpeddie.com/news/happy-birthday-geforce-3/)
- The GeForce 3 was the first GPU able to run the Doom 3 demo. Confidence: Medium — [Tom's Hardware](https://www.tomshardware.com/pc-components/gpus/the-geforce3-launched-25-years-ago-underappreciated-at-launch-its-impact-shaped-the-industry)
- ATI Radeon 9700 (R300), October 2002: the first Direct3D 9.0 accelerator, whose shaders could loop and run lengthy floating-point math. Confidence: Medium-High — [Wikipedia: Graphics processing unit](https://en.wikipedia.org/wiki/Graphics_processing_unit)
- Direct3D 9 / Shader Model 2 brought the floating-point formats GPGPU needed (FP32/FP24 full precision, FP16 partial). Confidence: Medium — [Wikipedia: GPGPU](https://en.wikipedia.org/wiki/General-purpose_computing_on_graphics_processing_units)

### Inferences
- Floating point matters most to astronomers: before ~2002–2003, pixel math used 8-bit integers per color channel, which is useless for physics. FP shaders made "science on a game card" possible. (The 8-bit point is general knowledge, not sourced here.)

### Gaps
- The exact first NVIDIA FP32 pixel-shader product (GeForce FX 5800, 2003) and the date of FP32 throughout the pipeline (GeForce 6, 2004) were not verified.

## The GPGPU era: textures as arrays, gpgpu.org, BrookGPU and Ian Buck to CUDA

### Takeaway
Between 2001 and 2006, researchers disguised math as graphics. They stored arrays as textures, drew a rectangle and ran a pixel shader as the "kernel." Mark Harris named the movement (GPGPU, 2002). Ian Buck's BrookGPU at Stanford (SIGGRAPH 2004) gave it a C-like language, and Buck then joined NVIDIA and led the creation of CUDA (announced 2006, released 2007).

### Cited Findings
- 2001: Larsen & McAllister, "Fast matrix multiplies using graphics hardware" (Supercomputing 2001), was among the first GPU linear algebra papers. Confidence: High — [ACM DL](https://dl.acm.org/doi/10.1145/582034.582089)
- 2003: Krüger & Westermann and Bolz et al. independently showed GPU linear-algebra solvers faster than CPUs (ACM TOG / SIGGRAPH 2003). Confidence: High — [Krüger & Westermann](https://dl.acm.org/doi/10.1145/882262.882363); [Bolz et al.](https://dl.acm.org/doi/10.1145/882262.882364)
- How it worked: load data into textures, draw a quad, apply a pixel shader, read the pixels back. **Slide:** "Antes do CUDA: para somar vetores, você fingia que eles eram uma imagem." Confidence: High — [GPU Gems 2, Part IV (NVIDIA)](https://developer.nvidia.com/gpugems/gpugems2/part-iv-general-purpose-computation-gpus-primer); [Wikipedia: GPGPU](https://en.wikipedia.org/wiki/General-purpose_computing_on_graphics_processing_units)
- Mark Harris, then a PhD student at UNC, coined "GPGPU" in 2002 and founded GPGPU.org. Confidence: High (his own account) — [Mark Harris, NVIDIA blog](https://developer.nvidia.com/blog/even-easier-introduction-cuda); [NVIDIA author bio](https://developer.nvidia.cn/blog/author/mharris/)
- 1987 curiosity: Conway's Game of Life ran on the Amiga blitter, an early "general-purpose computing on graphics hardware." Confidence: Medium — [Amazing Computing, Dec 1987](https://archive.org/stream/amazing-computing-magazine-1987-12/Amazing_Computing_Vol_02_12_1987_Dec#page/n81/mode/2up)
- BrookGPU: "Brook for GPUs: Stream Computing on Graphics Hardware", SIGGRAPH 2004, by Ian Buck et al., advisor Pat Hanrahan. It was a compiler and runtime giving a C-like environment on GPUs. Confidence: High — [Ian Buck CV (Stanford)](https://graphics.stanford.edu/~ianbuck/resumeWeb.html); [NVIDIA blog / Next Platform: Inside the programming evolution of GPU computing](https://developer.nvidia.com/blog/inside-the-programming-evolution-of-gpu-computing)
- Buck joined NVIDIA after his PhD (NVIDIA bio says 2004; one secondary source cites 2005) and started CUDA there. **Slide:** "O aluno de doutorado que criou o BrookGPU em Stanford foi para a NVIDIA e criou o CUDA." Confidence: High for the path; Medium for the exact year — [Tom's Hardware interview with Ian Buck](https://www.tomshardware.com/reviews/ian-buck-nvidia,2393.html); [HPCwire: HPC Legends, Ian Buck](https://www.hpcwire.com/35-hpc-legends-ian-buck/)
- Origin anecdote: while at Stanford (~2000), Buck built an 8K gaming rig from 32 GeForce cards to play Quake, which led to DARPA-funded research. **Slide:** "Tudo começou com 32 GeForces rodando Quake." Confidence: Low-Medium (repeated by Wikipedia and GameStar; not confirmed in a primary source) — [GameStar](https://www.gamestar.de/artikel/,3444642.html); [Wikipedia: CUDA](https://en.wikipedia.org/wiki/CUDA)
- 2006: NVIDIA and ATI worked with Stanford on a GPU client for Folding@home, up to 40x faster than CPUs in some cases. Confidence: Medium — [Wikipedia: Graphics processing unit](https://en.wikipedia.org/wiki/Graphics_processing_unit)
- NVIDIA's timeline says it "unveiled CUDA" in 2006. CUDA targeted GeForce 8 (G80) and later, and the SDK went public in 2007. Confidence: High for 2006/2007 — [NVIDIA corporate timeline](https://www.nvidia.com/en-us/about-nvidia/corporate-timeline/); [Wikipedia: GPGPU](https://en.wikipedia.org/wiki/General-purpose_computing_on_graphics_processing_units)

### Inferences
- Nice link to the class: the CUDA kernel the students will write is the direct descendant of "a pixel shader run over a rectangle." Each thread corresponds to a pixel.

### Gaps
- Erik Lindholm's specific early papers (he was an NVIDIA architect on programmable vertex shading and later the Tesla architecture) were not found or verified in this research. The gpgpu.org launch month and its current status are not verified (one mirror says it went defunct in Oct 2018).

## Cell / PS3: Roadrunner and PS3 clusters for science (astronomy hooks)

### Takeaway
The Cell processor from the PlayStation 3 powered both IBM's Roadrunner, the first supercomputer to sustain 1 petaflop/s (May 2008), and homemade PS3 clusters. One of those, Gaurav Khanna's PS3 Gravity Grid, was used for real black-hole physics. These are the best hooks for astronomy students.

### Cited Findings
- Roadrunner (Los Alamos, built by IBM) passed **1 petaflop/s sustained at 3:30 a.m. on 26 May 2008**. TOP500 recorded 1.026 PF/s, the first machine ever to do so, and it was No. 1 from June 2008 to June 2009. **Slide:** "26/05/2008, 3h30 da manhã: o primeiro petaflop, movido a chips de PlayStation 3." Confidence: High — [TOP500: Roadrunner](https://top500.org/resources/top-systems/roadrunner-los-alamos-national-laboratory); [LANL Roadrunner factsheet (archived)](https://webarchive.library.unt.edu/eot2008/20090114035227/http://lanl.gov/news/factsheets/roadrunner.shtml)
- It was a hybrid: AMD Opteron CPUs (6,563 dual-core, per one source) plus IBM PowerXCell 8i accelerators, an enhanced variant of the PS3's Cell running at 3.2 GHz. Confidence: High for the hybrid design; Medium on exact counts — [LANL factsheet PDF (archived)](https://webarchive.library.unt.edu/web/20090506151615/http:/www.lanl.gov/asc/docs/rr_factsheet.pdf); [Computerworld](https://www.computerworld.com/article/2535322/high-performance-computing/ibm-s-roadrunner-smashes-4-minute-mile-of-supercomputing.html)
- DOE announced it on 9 June 2008. Roadrunner was decommissioned on 31 Mar 2013, under five years after being No. 1. **Slide:** "O nº 1 do mundo em 2008 foi desligado em 2013." Confidence: High — [eWeek](https://www.eweek.com/de/networking/los-alamos-computer-fastest-ever/); [Wikipedia: IBM Roadrunner](https://en.wikipedia.org/wiki/IBM_Roadrunner)
- **PS3 Gravity Grid:** Gaurav Khanna (UMass Dartmouth) built a cluster of **16 PS3s** (about $6,000 by one estimate) to simulate black holes. His group said it compared to "nearly 100 cores" of high-end Xeons (the group's own claim). **Slide:** "16 PlayStation 3 simulando buracos negros: o supercomputador de um físico." Confidence: High for the existence and size; Low-Medium for the performance claim — [Khanna group PS3 page (URI)](https://web.uri.edu/gravity/ps3/); [Space.com](https://www.space.com/6360-playstation-3-consoles-tackle-black-hole-vibrations.html); [PCWorld](https://www.pcworld.com/article/532597/ps3_black_hole.html)
- Science result: with Lior Burko (U. Alabama Huntsville), the Grid helped settle a dispute about how fast spinning black holes stop "ringing" (vibrating) after forming or being perturbed. It was published in *Classical and Quantum Gravity* (Jan 2009 issue). Burko estimated that renting supercomputer time would cost ~$5,000 per simulation. Confidence: Medium-High — [Space.com](https://www.space.com/6360-playstation-3-consoles-tackle-black-hole-vibrations.html); [ABC News / PCWorld](https://abcnews.go.com/Technology/PCWorld/story?id=6514083)
- Earlier (2007), Khanna replaced supercomputer time with **eight PS3s** to model a supermassive black hole swallowing a star. Confidence: Medium — [ABC News 2007](https://abcnews.go.com/Technology/story?id=3740738); [Universe Today](https://www.universetoday.com/22800/studying-black-holes-using-a-playstation-3); [Engadget 2008](https://www.engadget.com/2008/03/05/ps3s-used-to-simulate-black-hole-collisions/)
- **Condor Cluster (US Air Force Research Lab, Rome NY, 2010):** about 1,760 PS3s (Air Force announcement) or 1,716 (later AFRL papers and a DTIC report: 78 nodes x 22), plus 168 GPUs. About 500 TFLOPS for about $2M, against $50–80M for comparable systems. Uses included neuromorphic AI and radar image enhancement. **Slide:** "A Força Aérea dos EUA montou um supercomputador com ~1.700 PS3." Confidence: High for existence and approximate figures; the console count conflicts between sources — [af.mil](https://www.af.mil/News/Article-Display/Article/114782/playstation-3-supercomputer-can-read-correct-input); [WPAFB ribbon cutting](https://www.wpafb.af.mil/News/Article-Display/Article/399987/afrl-to-hold-ribbon-cutting-for-condor-supercomputer/); [DTIC report](https://apps.dtic.mil/sti/tr/pdf/ADA588429.pdf)

### Inferences
- The PS3 story ended when newer PS3 firmware dropped Linux ("OtherOS"), which killed homemade clusters. This is a lesson about building on consumer hardware. (A Habr article says Condor was shut by 2015 for this reason, but it is unverified in English sources.)

### Gaps
- I did not find a primary UMass Dartmouth press release, or the CQG paper DOI for the Burko–Khanna result. Note the Khanna group page has moved to URI (web.uri.edu/gravity).

## Vivid number comparisons

### Takeaway
The numbers jump about six orders of magnitude between 1999 and 2008: one GeForce 256 at about 1 GFLOPS versus Roadrunner at about 1 PFLOPS.

### Cited Findings
- GeForce 256: ~960 MFLOPS FP32, 17M (or ~23M, disputed) transistors, ~13 W — [Wikipedia: GeForce 256](https://en.wikipedia.org/wiki/GeForce_256)
- GeForce 3: 57M transistors, ~15M more than the Pentium 4 of its day — [Tom's Hardware](https://www.tomshardware.com/pc-components/gpus/the-geforce3-launched-25-years-ago-underappreciated-at-launch-its-impact-shaped-the-industry)
- Roadrunner: 1.026 PFLOPS (Linpack, FP64) — [TOP500](https://top500.org/resources/top-systems/roadrunner-los-alamos-national-laboratory)
- Condor: ~500 TFLOPS for ~$2M (2010) — [af.mil](https://www.af.mil/News/Article-Display/Article/114782/playstation-3-supercomputer-can-read-correct-input)
- SGI Geometry Engine (1981): ~6 million operations/s — [Wikipedia: GPU](https://en.wikipedia.org/wiki/Graphics_processing_unit)

### Inferences
- Roadrunner's 1.026 PF divided by the GeForce 256's 0.96 GF is about 1 million. **Slide:** "Roadrunner (2008) ≈ 1 milhão de GeForce 256 (1999)." Caveat: FP64 Linpack versus peak FP32, so this is only an order-of-magnitude comparison. Confidence: Medium as an order of magnitude.
- From the Geometry Engine (~6 Mops/s, 1981) to Roadrunner (~10^15 flop/s, 2008) is roughly 8 orders of magnitude in 27 years. Same caveat (different kinds of operations).

### Gaps
- Modern-GPU comparison figures (e.g., an RTX 4090/5090 or H100 FP32 TFLOPS and transistor counts) were **not researched here**. Take them from NVIDIA spec sheets before putting "GeForce 256 vs today" on a slide. One modern consumer GPU would roughly match or beat Roadrunner's FP32 peak, but verify this.

## Freely licensed images (Wikimedia Commons)

### Takeaway
I verified licenses for 10 files through the Commons API (extmetadata). The best picks for slides are the VisionTek GeForce 256 (public domain), the Voodoo Graphics card (CC0), the SGI Onyx or Indigo (CC BY-SA / CC0), Roadrunner (LANL, Attribution) and the Condor cluster (public domain, US DoD).

### Cited Findings
License data from the [Commons API imageinfo query](https://commons.wikimedia.org/w/api.php?action=query&prop=imageinfo&iiprop=extmetadata&format=json&titles=File:VisionTek%20GeForce%20256.jpg):
1. **GeForce 256 card**: [File:VisionTek GeForce 256.jpg](https://commons.wikimedia.org/wiki/File:VisionTek_GeForce_256.jpg). **Public domain**, author Hyins (2010). It shows a VisionTek GeForce 256 DDR. Recommended.
   - Alternative chip close-up: [File:KL NVIDIA Geforce 256.jpg](https://commons.wikimedia.org/wiki/File:KL_NVIDIA_Geforce_256.jpg), **CC BY-SA 3.0**, Konstantin Lanzet. It shows the NV10 die package.
2. **3dfx Voodoo Graphics card**: [File:3Dfx@Voodoo Graphics FrontsideA.jpg](https://commons.wikimedia.org/wiki/File:3Dfx@Voodoo_Graphics_FrontsideA.jpg). **CC0**, author FritzchensFritz (2022). Recommended.
   - Alternative: [File:3dfx Voodoo Graphics Card (230080711).jpeg](https://commons.wikimedia.org/wiki/File:3dfx_Voodoo_Graphics_Card_(230080711).jpeg), **CC BY-SA 3.0**, Dennis Lamczak.
   - Fun extra (the pass-through cable): [File:Loop kabel voodoo 1.jpg](https://commons.wikimedia.org/wiki/File:Loop_kabel_voodoo_1.jpg). License **not checked**.
3. **SGI workstation**:
   - [File:SGI-onyx.jpg](https://commons.wikimedia.org/wiki/File:SGI-onyx.jpg). **CC BY-SA 4.0**, Retro-Computing Society of Rhode Island. It shows a deskside Onyx, the ILM-era visualization system.
   - [File:Graphics workstation SGI Indigo (c. 1991) and Espresso machine 'SGI Espressigo' built as a marketing gag.jpg](https://commons.wikimedia.org/wiki/File:Graphics_workstation_SGI_Indigo_(c._1991)_and_Espresso_machine_%27SGI_Espressigo%27_built_as_a_marketing_gag.jpg). **CC0**, Wolfgang Stief. It shows an SGI Indigo next to a "SGI Espressigo" espresso machine sold as merchandise. Fun picture.
   - [File:SGI-indigo-front.jpg](https://commons.wikimedia.org/wiki/File:SGI-indigo-front.jpg). **CC BY-SA 3.0**, Retro-Computing Society of Rhode Island.
4. **Roadrunner**: [File:Roadrunner supercomputer HiRes.jpg](https://commons.wikimedia.org/wiki/File:Roadrunner_supercomputer_HiRes.jpg). License listed as **"Attribution"** (Los Alamos National Laboratory). Author: LeRoy N. Sanchez, Records Management/Media Services and Operations (LANL), 2007. Credit "Los Alamos National Laboratory". Check the exact attribution terms on the file page.
5. **PS3 cluster**:
   - [File:CondorCluster.png](https://commons.wikimedia.org/wiki/File:CondorCluster.png). **Public domain**, US Department of Defense (2010). Recommended.
   - [File:Clúster de PS3 (1431168841).jpg](https://commons.wikimedia.org/wiki/File:Cl%C3%BAster_de_PS3_(1431168841).jpg). **CC BY-SA 2.0**, JJ Merelo (2007). A small university PS3 cluster.
6. **Jensen Huang**: [File:Jensen Huang (cropped).jpg](https://commons.wikimedia.org/wiki/File:Jensen_Huang_(cropped).jpg). License **GODL-India** (Government Open Data License – India), Prime Minister's Office of India (2023). It is freely reusable with attribution but is **not a CC license**. The original photo shows a meeting with PM Modi, so check the crop. More candidates exist ("Jensen Huang Stanford 2026-04-30 ..." files) with licenses not checked.

### Inferences
- A good 6-image set: VisionTek GeForce 256 (PD), Voodoo FrontsideA (CC0), SGI Indigo + Espressigo (CC0), Roadrunner (LANL attribution), CondorCluster (PD), Jensen Huang (GODL-India).

### Gaps
- No freely licensed image of the Khanna PS3 Gravity Grid was found on Commons. Photos on the group's page are likely copyrighted.
- Licenses for NV1/RIVA 128 card images and for the Denny's booth plaque were not checked.

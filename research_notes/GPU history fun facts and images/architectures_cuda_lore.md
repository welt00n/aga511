# NVIDIA GPU architecture generations and CUDA lore (for the 2026-11-24 class)

Notes compiled 2026-11-23. Format of each fact: **slide line (PT)** — detail — source — confidence (High / Medium / Low).
"Verified" = read in this session from the cited page. "Memory" = from well-known NVIDIA whitepaper figures, not re-fetched this session (cross-check before putting on a slide).

## 1. Architecture names: the scientists behind the chips (and the Vera Rubin announcement)

### Takeaway
Since Tesla (2006), every NVIDIA GPU architecture has been named after a scientist. The 2026 platform is named after the astronomer Vera Rubin: the GPU is "Rubin" and the CPU is "Vera". She found the galaxy-rotation evidence for dark matter, and her observatory is in Chile, next door to the students. Jensen Huang announced it at Computex 2024 (Taipei), launched it at CES 2026, and full production started in 2026. The next generation is named after Feynman.

### Cited Findings
Names and years (year = first product or announcement):
- **Tesla (2006), após o Curie.** Nikola Tesla, electrical engineer (AC power). Wikipedia says Tesla was "the successor to Curie microarchitecture", so Marie Curie came first. — [Wikipedia: Tesla (microarchitecture)](https://en.wikipedia.org/wiki/Tesla_(microarchitecture)) — High
- **Fermi (2010).** Enrico Fermi, Italian physicist (first nuclear reactor). Retail release April 2010. — [Wikipedia: Fermi](https://en.wikipedia.org/wiki/Fermi_(microarchitecture)) — High
- **Kepler (2012): homenagem a um astrônomo!** Johannes Kepler, 17th-century German astronomer (laws of planetary motion). Retail April 2012. — [Wikipedia: Kepler](https://en.wikipedia.org/wiki/Kepler_(microarchitecture)) — High
- **Maxwell (2014).** James Clerk Maxwell, the equations of electromagnetism. First chips (GM107) on Feb 18, 2014. — [Wikipedia: Maxwell](https://en.wikipedia.org/wiki/Maxwell_(microarchitecture)) — High
- **Pascal (2016).** Blaise Pascal, 17th-century French mathematician and physicist (built the "Pascaline" mechanical calculator). — [Wikipedia: Pascal](https://en.wikipedia.org/wiki/Pascal_(microarchitecture)) — High (the Pascaline detail is general knowledge)
- **Volta (2017).** Alessandro Volta, Italian chemist and physicist (the electric battery). — [Wikipedia: Volta](https://en.wikipedia.org/wiki/Volta_(microarchitecture)) — High
- **Turing (2018).** Alan Turing, mathematician and computer scientist. — [Wikipedia: Turing](https://en.wikipedia.org/wiki/Turing_(microarchitecture)) — High
- **Ampere (2020).** André-Marie Ampère, French mathematician and physicist. Officially announced on May 14, 2020. The presenter's A30 is Ampere. — [Wikipedia: Ampere](https://en.wikipedia.org/wiki/Ampere_(microarchitecture)) — High
- **Hopper (2022).** Grace Hopper, computer scientist, US Navy rear admiral and "one of the first programmers of the Harvard Mark I". Announced at GTC in March 2022. The name leaked on Twitter in November 2019. — [Wikipedia: Hopper](https://en.wikipedia.org/wiki/Hopper_(microarchitecture)) — High
- **Ada Lovelace (2022).** Ada Lovelace (1815–1852) wrote what is considered the first published algorithm, for Babbage's Analytical Engine. This is the consumer RTX 40 line, CC 8.9. — [Wikipedia: Ada Lovelace (microarchitecture)](https://en.wikipedia.org/wiki/Ada_Lovelace_(microarchitecture)) — High (the bio line is general knowledge)
- **Blackwell (2024).** David Blackwell, statistician and mathematician (game theory, probability, information theory). He was the first African American inducted into the US National Academy of Sciences and the first African American tenured full professor at UC Berkeley. Announced at GTC on March 18, 2024. The presenter's RTX 5070 Laptop is Blackwell. — [Wikipedia: Blackwell (microarchitecture)](https://en.wikipedia.org/wiki/Blackwell_(microarchitecture)); [Wikipedia: David Blackwell](https://en.wikipedia.org/wiki/David_Blackwell) — High
- **Jensen Huang on the Blackwell name:** "This GPU is named after David Blackwell, an American mathematician and statistician whose work has had a lasting impact…" — [Wikipedia: David Blackwell](https://en.wikipedia.org/wiki/David_Blackwell) — High

Vera Rubin (the astronomy hook):
- **Rubin (2026): GPU "Rubin" e CPU "Vera", em homenagem à astrônoma Vera Rubin.** "In 2024, Nvidia announced that their next generation of data center accelerators would be named after her, with the CPU named Vera and GPU named Rubin." — [Wikipedia: Vera Rubin](https://en.wikipedia.org/wiki/Vera_Rubin); [Tom's Hardware: Rubin revealed at Computex 2024](https://www.tomshardware.com/pc-components/gpus/nvidia-rubin-revealed-as-blackwell-successor-powerful-vera-cpu-coming-too) — High
- **Where it was announced:** Jensen Huang, Computex 2024, Taipei. — [Wikipedia: Rubin (microarchitecture)](https://en.wikipedia.org/wiki/Rubin_(microarchitecture)); [Tom's Hardware](https://www.tomshardware.com/pc-components/gpus/nvidia-rubin-revealed-as-blackwell-successor-powerful-vera-cpu-coming-too) — High
- **Official launch at CES (January 5, 2026).** The Rubin platform has six separate chips designed to work together. — [TechCrunch, 2026-01-05](https://www.techcrunch.com/2026/01/05/nvidia-launches-powerful-new-rubin-chip-architecture/); [HPCwire, 2026-01-05](https://www.hpcwire.com/2026/01/05/nvidia-says-rubin-will-deliver-5x-ai-inference-boost-over-blackwell/) — High
- **Who she was (one slide line):** **Vera Rubin mediu curvas de rotação de galáxias: as estrelas da borda giram rápido demais. Foi a primeira evidência convincente de matéria escura.** The idea was proposed by Fritz Zwicky in the 1930s, and her results were "the first persuasive results supporting the theory of dark matter". She never won a Nobel Prize, which is often called a snub. — [Wikipedia: Vera Rubin](https://en.wikipedia.org/wiki/Vera_Rubin) — High
- **Hook for South American students:** **O Observatório Vera C. Rubin fica em Cerro Pachón, no Chile.** It is also named after her and studies dark matter and dark energy. Also named after her: Vera Rubin Ridge on Mars, asteroid 5726 Rubin, and the satellite ÑuSat 18 "Vera" (launched 2020-11-06). — [Wikipedia: Vera Rubin](https://en.wikipedia.org/wiki/Vera_Rubin) — High
- **Women in the line-up:** Rubin is the third architecture named after a woman, after Ada Lovelace and Grace Hopper. — [Quartz](https://qz.com/gateway/nvidia-ai-chips-women-scientists-rubin-hopper-ada-gpu-1851770154) — High
- **A friend of Rubin's said she would "find it fun" that a chip carries her name.** — [AOL/People](https://www.aol.com/friend-vera-rubins-says-she-182700485.html) — Medium (headline only; not read in full)
- **NVIDIA has never explained its naming convention.** NBC says scientist names go back to 1998. — [NBC, via NBC San Diego](https://www.nbcsandiego.com/news/business/money-report/nvidias-next-chips-are-named-after-vera-rubin-the-woman-scientist-who-discovered-dark-matter/3778054) — Medium (the "since 1998" claim is not verified independently)
- **What comes next:** Rubin Ultra was announced at GTC 2025 for 2027 and is described as two Rubin dies joined together. After that comes **Feynman**, after the physicist Richard Feynman. — [Wikipedia: Rubin](https://en.wikipedia.org/wiki/Rubin_(microarchitecture)); [Tom's Hardware: Rubin 2026, Rubin Ultra 2027, Feynman](https://www.tomshardware.com/pc-components/gpus/nvidia-announces-rubin-gpus-in-2026-rubin-ultra-in-2027-feynam-after) — High
- **Vera CPU: 88 custom NVIDIA "Olympus" cores (Arm-compatible).** One Vera is paired with two Rubin GPUs per superchip. The NVL72 rack holds 36 Vera CPUs (3,168 cores). — [NVIDIA Vera Rubin NVL72 spec page](https://www.nvidia.com/en-us/data-center/vera-rubin-nvl72/) — High (NVIDIA marks the data "preliminary")
- **Rubin status as of November 2026:** Wikipedia says full production began in May 2026. A Dell rack was deployed to CoreWeave in June 2026 and became operational in September. Nscale deployed the first NVL72 rack outside the US in November 2026. — [Wikipedia: Rubin](https://en.wikipedia.org/wiki/Rubin_(microarchitecture)) — Medium (secondary sources give conflicting dates, from August 2026 shipments to Q1 2027 volume; see [TechPowerUp](https://www.techpowerup.com/342049/nvidia-vera-rubin-nvl144-servers-set-for-2026-volume-production))
- **Naming note:** the rack first announced as "NVL144" (counting dies) is now sold as "Vera Rubin NVL72" (counting packages). "NVL144" now refers to the Kyber rack for Rubin Ultra. — secondary blogs from the search; [NVIDIA NVL72 page](https://www.nvidia.com/en-us/data-center/vera-rubin-nvl72/) — Medium

### Inferences
- For the slide, call Kepler and Rubin the two "astronomy" architectures. Kepler honours a 17th-century astronomer and Rubin a 20th-century one: dark matter computed on dark-matter-named hardware.
- The presenter's two machines map neatly onto two scientists: the A30 is Ampère (a physicist) and the RTX 5070 Laptop is Blackwell (a statistician).

### Gaps
- I did not find the exact day of the Computex 2024 keynote in the sources I read. The keynote was on June 2, 2024, but that date comes from memory and is unverified.
- I found no official NVIDIA statement explaining why each scientist was chosen.

## 2. Generation table (G80 2006 → Rubin 2026)

### Takeaway
In 20 years, transistor counts went from 0.68 billion (G80) to 336 billion (Rubin), about 500×. FP64 went from nonexistent (G80) to half rate (Fermi, Pascal, Volta, Ampere, Hopper). Consumer chips (Maxwell, Turing, Ada, GeForce Blackwell) run FP64 at only 1/32–1/64 of FP32. That difference is the key lesson for the presenter's two GPUs: the A30 does 5.2 TFLOPS FP64, while the RTX 5070 Laptop runs FP64 at roughly 1/64 rate.

### Table
| Year | Architecture (scientist) | Flagship chip / product | Transistors | FP32 (TFLOPS) | FP64 (TFLOPS) / ratio | Memory | Compute capability |
|---|---|---|---|---|---|---|---|
| 2006 | Tesla (G80) | GeForce 8800 GTX | 0.681 B [mem] | ~0.35 (MAD) [mem] | none | GDDR3 | 1.0 |
| 2008 | Tesla (GT200) | Tesla C1060 / GTX 280 | 1.4 B [mem] | ~0.9 [mem] | 1:8 [verified] | GDDR3 | 1.3 (first FP64) |
| 2010 | Fermi | GF100: Tesla C2050 | 3.0 B [verified] | ~1.03 [mem] | ~0.515, 1:2 [ratio verified] | GDDR5 + ECC | 2.0 |
| 2012 | Kepler | GK110: Tesla K20X | 7.1 B [mem] | ~3.95 [mem] | ~1.31, 1:3 [ratio verified] | GDDR5 | 3.5 |
| 2014–15 | Maxwell | GM200: GTX Titan X / M40 | 8.0 B [mem] | ~6–7 [mem] | 1:32 [mem] | GDDR5 | 5.0 / 5.2 [verified] |
| 2016 | Pascal | GP100: Tesla P100 SXM2 | 15.3 B [mem] | ~10.6 [mem] | ~5.3, 1:2 [mem] | HBM2 16 GB, 720 GB/s [verified] | 6.0 |
| 2017 | Volta | GV100: Tesla V100 SXM2 | 21.1 B [verified] | ~15.7 [mem] | ~7.8, 1:2 [mem] | HBM2, 900 GB/s [verified] | 7.0 (first Tensor Cores) |
| 2018 | Turing | TU102: RTX 2080 Ti | 18.6 B [verified] | ~13.4 [mem] | 1:32 [mem] | GDDR6 | 7.5 |
| 2020 | Ampere | GA100: A100 | 54.2 B [mem] | 19.5 [verified] | 9.7 (19.5 Tensor), 1:2 [mem] | HBM2 / HBM2e, 1.6–2 TB/s [verified] | 8.0 |
| 2021 | Ampere | **A30 (presenter's)** | (GA100) | 10.3 [verified] | 5.2 (10.3 Tensor), 1:2 [verified] | 24 GB HBM2, 933 GB/s, 165 W [verified] | 8.0 [verified] |
| 2022 | Ada Lovelace | AD102: RTX 4090 | 76.3 B [verified] | ~82.6 [mem] | 1:64 [mem] | GDDR6X | 8.9 |
| 2022 | Hopper | GH100: H100 SXM | 80 B [verified] | ~67 [mem] | ~34 (67 Tensor) [mem] | HBM3 80 GB, ~3 TB/s [verified] | 9.0 |
| 2024 | Blackwell (datacenter) | B200 (two dies) | 208 B (2 × 104 B) [verified] | ~80 [mem, low] | ~40 [mem, low] | HBM3e 192 GB, ~8 TB/s [mem] | 10.0 [verified] |
| 2025 | Blackwell (GeForce) | GB202: RTX 5090; **RTX 5070 Laptop (GB206, presenter's)** | 92.2 B (GB202) [mem] | — | 1:64 [mem] | GDDR7 | 12.0 [verified] |
| 2026 | Rubin | Rubin GPU (Vera Rubin NVL72) | 336 B [verified, NVIDIA blog] | 130 [verified] | 33 native (~1:4); 200 "DGEMM" via Tensor Core emulation [verified] | HBM4 288 GB, 22 TB/s [verified] | not published (gap) |

Table sources:
- Compute capability mapping (1.0 G80 … 8.0 A100/A30 … 12.0 GB202/RTX 50): [Wikipedia: CUDA](https://en.wikipedia.org/wiki/CUDA) — High
- FP64 ratios for Tesla (GT200 1/8, none on G8x/G9x), Fermi (1/2, GeForce capped at 1/8) and Kepler (GK110 1/3, consumer 1/24): [Wikipedia: Tesla](https://en.wikipedia.org/wiki/Tesla_(microarchitecture)), [Fermi](https://en.wikipedia.org/wiki/Fermi_(microarchitecture)), [Kepler](https://en.wikipedia.org/wiki/Kepler_(microarchitecture)) — High
- Transistors: Fermi 3.0 B, Volta 21.1 B, Turing 18.6 B, AD102 76.3 B, H100 80 B, Blackwell 104 B per die and 208 B per package: the Wikipedia architecture pages ([Volta](https://en.wikipedia.org/wiki/Volta_(microarchitecture)), [Turing](https://en.wikipedia.org/wiki/Turing_(microarchitecture)), [Ada](https://en.wikipedia.org/wiki/Ada_Lovelace_(microarchitecture)), [Hopper](https://en.wikipedia.org/wiki/Hopper_(microarchitecture)), [Blackwell](https://en.wikipedia.org/wiki/Blackwell_(microarchitecture))) — High
- A100: 19.5 TFLOPS FP32, 6,912 FP32 cores, 3,456 FP64 cores, 1.6 TB/s: [Wikipedia: Ampere](https://en.wikipedia.org/wiki/Ampere_(microarchitecture)) — High
- A30 numbers: [NVIDIA A30 product page](https://www.nvidia.com/en-us/data-center/products/a30-gpu/) — High
- Rubin numbers, all marked "Preliminary information. All values are up to and subject to change." DGEMM/SGEMM figures are footnoted "Peak performance using Tensor Core-based emulation algorithms." — [NVIDIA Vera Rubin NVL72 spec page](https://www.nvidia.com/en-us/data-center/vera-rubin-nvl72/). For 336 B transistors, 224 SMs and 896 Tensor Cores: [NVIDIA developer blog via search](https://developer.nvidia.com/blog/?p=120160) and [Guru3D](https://www.guru3d.com/story/nvidia-details-rubin-gpu-architecture-with-hbm4-nvlink-6-and-336-billion-transistors/) — High for the spec figures, Medium for "shipping" status
- Rubin FP4: 50 PFLOPS sparse/inference, vs. 20 PFLOPS for Blackwell: [Wikipedia: Rubin](https://en.wikipedia.org/wiki/Rubin_(microarchitecture)); [NVIDIA](https://www.nvidia.com/en-us/data-center/vera-rubin-nvl72/) — High
- Rows tagged [mem] are standard figures from NVIDIA's architecture whitepapers (Fermi, Kepler GK110, Pascal P100, Volta V100, Ampere A100, Hopper H100), recalled rather than re-fetched in this session. They should be cross-checked on TechPowerUp's GPU database before printing. — Medium

### Slide-ready facts
- **Em 20 anos: de 0,68 bilhão (G80, 2006) para 336 bilhões de transistores (Rubin, 2026), cerca de 500×.** — [Wikipedia: Blackwell](https://en.wikipedia.org/wiki/Blackwell_(microarchitecture)) / [NVIDIA](https://www.nvidia.com/en-us/data-center/vera-rubin-nvl72/) — High for Rubin; Medium for the G80 figure (from memory)
- **A primeira GPU CUDA (G80) não fazia contas em precisão dupla (FP64).** FP64 arrived with GT200 (CC 1.3, 2008) at 1/8 speed. — [Wikipedia: Tesla](https://en.wikipedia.org/wiki/Tesla_(microarchitecture)) — High
- **A30 vs. notebook: a A30 faz FP64 a 1/2 da velocidade de FP32; GPUs GeForce, apenas a 1/32–1/64.** This matters for astronomy codes such as N-body or orbit integration in double precision. — [NVIDIA A30](https://www.nvidia.com/en-us/data-center/products/a30-gpu/) — High for the A30; Medium for the 1/64 consumer ratio
- **Mesma arquitetura, números diferentes: B200 = CC 10.0, RTX 5070 = CC 12.0.** A higher CC does not mean a faster GPU. — [Wikipedia: CUDA](https://en.wikipedia.org/wiki/CUDA) — High
- **A30 = CC 8.0, a mesma da A100.** It is the same GA100 family. — [Wikipedia: CUDA](https://en.wikipedia.org/wiki/CUDA) — High
- **Volta (2017) trouxe os primeiros Tensor Cores, que multiplicam matrizes 4×4.** — [Wikipedia: Volta](https://en.wikipedia.org/wiki/Volta_(microarchitecture)) — High
- **Pascal P100 (2016): a primeira GPU NVIDIA com HBM2, 720 GB/s.** — [Wikipedia: Pascal](https://en.wikipedia.org/wiki/Pascal_(microarchitecture)) — High that it used HBM2; Medium for "first"
- **Blackwell B200: dois chips de 104 bilhões de transistores "colados", 208 bilhões no total.** — [Wikipedia: Blackwell](https://en.wikipedia.org/wiki/Blackwell_(microarchitecture)) — High
- **Rubin: 33 TFLOPS FP64 "de verdade" e 200 TFLOPS em FP64 emulado com Tensor Cores.** This is a good discussion point about what a "FLOP" means. — [NVIDIA](https://www.nvidia.com/en-us/data-center/vera-rubin-nvl72/) — High (preliminary spec)

### Inferences
- Native FP64 on Rubin (33 TFLOPS) is about the same as H100's FP64 vector figure (~34, from memory). FP64 has barely grown since 2022, while low-precision AI throughput has grown much faster. An HPCwire article dated 2026-11-16 is headlined "Nvidia recommits to FP64 with a new GPU, the Rubin HPC", which suggests NVIDIA is responding to HPC concerns; I could only see the headline.

### Gaps
- I could not open TechPowerUp or the NVIDIA whitepapers in this session, so all [mem] figures in the table are unverified.
- RTX 5070 Laptop specs (CUDA cores, FP32 TFLOPS, VRAM) are not verified here. From memory: GB206, 4,608 CUDA cores, 8 GB GDDR7, 128-bit bus; check before use. The 1/64 FP64 ratio for CC 12.0 should be checked against the throughput table in the CUDA Programming Guide.
- I found no published compute capability for Rubin.
- "Rubin HPC" (HPCwire, 2026-11-16) returned 403, so I have no details. Treat it as unverified.
- Exact B200 FP32 and FP64 values vary by SKU (HGX B200 vs. GB200) and are not verified here.

## 3. CUDA terminology lore (warp, kernel, SIMT, compute capability, PTX, release history)

### Takeaway
"Warp" comes from weaving: the 2008 IEEE Micro Tesla paper by Lindholm, Nickolls, Oberman and Montrym says "The term warp originates from weaving, the first parallel-thread technology". The same paper introduced the term SIMT. CUDA was announced in November 2006, the SDK went public in February 2007, and the version 1.0 guide is dated June 23, 2007. CUDA 13.0 (August 7, 2025) dropped offline compilation for Maxwell, Pascal and Volta.

### Cited Findings
- **"Warp" vem da tecelagem: o urdume (warp) são os fios paralelos do tear, "a primeira tecnologia de threads paralelas".** Exact wording quoted by secondary sources from Lindholm et al. 2008: "The term warp originates from weaving, the first parallel-thread technology." — [Cornell Virtual Workshop](https://cvw.cac.cornell.edu/gpu-architecture/gpu-characteristics/simt_warp); [Modal GPU Glossary](https://modal.com/gpu-glossary/device-software/warp) — High that the line is in the paper. The wording in the CUDA Programming Guide is unconfirmed: Cornell says NVIDIA "continues to use this quote in their CUDA C++ Programming Guide". I recall older guides (2.x–3.x, Hardware Implementation chapter) wording it as "The term warp originates from weaving, the first parallel thread technology", but I could not open an old guide PDF to confirm (Medium).
- **The weaving picture:** the warp is "the set of vertical threads through which the weaver's shuttle passes". — [Cornell Virtual Workshop](https://cvw.cac.cornell.edu/gpu-architecture/gpu-characteristics/simt_warp) — High
- **Um warp = 32 threads (lanes 0–31).** The size is technically machine-dependent but has been 32 on every NVIDIA GPU so far. — [NVIDIA CUDA Programming Guide: Programming Model](https://docs.nvidia.com/cuda/cuda-programming-guide/01-introduction/programming-model.html); [Modal](https://modal.com/gpu-glossary/device-software/warp) — High
- **The SIMT paper:** "NVIDIA Tesla: A Unified Graphics and Computing Architecture" by Erik Lindholm, John Nickolls, Stuart Oberman and John Montrym, IEEE Micro, March/April 2008. The Tesla architecture debuted in the GeForce 8800 in November 2006 and unified vertex and pixel processors. — [NVIDIA Research publication page](https://research.nvidia.com/publication/2008-04_nvidia-tesla-unified-graphics-and-computing-architecture) — High
- **SIMT ("Single Instruction, Multiple Threads") foi um termo criado pela NVIDIA no artigo da arquitetura Tesla.** Cornell calls it "the original paper by Lindholm et al. that introduced SIMT". — [Cornell](https://cvw.cac.cornell.edu/gpu-architecture/gpu-characteristics/simt_warp) — High
- **CUDA = "Compute Unified Device Architecture". Hoje a NVIDIA quase nunca expande a sigla.** "Nvidia later dropped the initial meaning of the acronym and now rarely expands it." — [Wikipedia: CUDA](https://en.wikipedia.org/wiki/CUDA) — High
- **CUDA foi anunciado em novembro de 2006 (SC06) e completou 20 anos na semana passada, no SC26.** NVIDIA's "CUDA at 20" blog, dated 2026-11-16, reports more than 11 million CUDA developers and 1,000+ CUDA-X libraries. — [NVIDIA Blog: CUDA at 20](https://blogs.nvidia.com/?p=99922) — High
- **Timeline:** created internally in 2004. The SDK "was made public on 15 February 2007" (the infobox says Feb 16, 2007). The "NVIDIA CUDA Programming Guide Version 1.0" is dated June 23, 2007, which matches the commonly cited "CUDA 1.0, June 2007". — [Wikipedia: CUDA](https://en.wikipedia.org/wiki/CUDA) — High for the February 2007 SDK; Medium for "1.0 = June 2007" (based on the guide's date)
- **Milestones:** unified virtual addressing from CUDA 4.0; Unified Memory from CUDA 6.0. — [Wikipedia: CUDA](https://en.wikipedia.org/wiki/CUDA) — High (CUDA 6's date, announced November 2013 and released 2014, is from memory: Medium)
- **CUDA 13.0 (August 7, 2025) removed offline compilation for GPUs older than CC 7.5 (Maxwell, Pascal, Volta).** Binaries built with older toolkits still run. — [CUDA 13.0 release notes](https://docs.nvidia.com/cuda/archive/13.0.0/pdf/CUDA_Toolkit_Release_Notes.pdf); [Tom's Hardware](https://www.tomshardware.com/pc-components/gpus/nvidia-to-drop-cuda-support-for-maxwell-pascal-and-volta-gpus-with-the-next-major-toolkit-release); [NVIDIA blog: What's new in CUDA 13.0](https://developer.nvidia.com/blog/whats-new-and-important-in-cuda-toolkit-13-0/) — High
- **Blackwell support arrived in CUDA 12.8.** CUDA 13.0 also renamed Thor's SM101 to SM110. — [CUDA Features Archive](https://docs.nvidia.com/cuda/cuda-features-archive/index.html); [Wikipedia: CUDA](https://en.wikipedia.org/wiki/CUDA) — High
- **Compute capability = "versão" do hardware: o número maior é a geração (8 = Ampere, 9 = Hopper, 10/12 = Blackwell) e o menor, a variante.** See the mapping table in section 2. — [Wikipedia: CUDA](https://en.wikipedia.org/wiki/CUDA) — High
- **PTX:** "Parallel Thread Execution", a virtual instruction set. nvcc emits PTX, and the driver JIT-compiles it to the GPU's real machine code (SASS). That is how old programs run on new GPUs. — [NVIDIA PTX ISA documentation](https://docs.nvidia.com/cuda/parallel-thread-execution/) — Medium (standard documentation; not re-read this session)
- **Python:** besides third-party PyCUDA and CuPy, NVIDIA promotes cuPyNumeric for Python users. — [Wikipedia: CUDA](https://en.wikipedia.org/wiki/CUDA) — High

### Inferences
- "Kernel" most likely comes from stream programming: Buck's Brook language ("Brook for GPUs", SIGGRAPH 2004) applied *kernels* (functions) to *streams* of data, and CUDA inherited the vocabulary. This is my inference; I did not fetch a source that states it.
- A fun class line: "threads", "warps" and the "shuttle" passing over them are all weaving words. The Jacquard loom, which was programmed with punched cards, inspired Babbage, and so Lovelace. That ties Ada Lovelace back to the warp. The Babbage/Jacquard link is well known but not sourced here.

### Gaps
- The exact Programming Guide wording and edition for the weaving sentence are not confirmed; the old Arizona-hosted guide PDF returned 404. To confirm, search the CUDA C Programming Guide v2.x/3.x, Chapter 4 "Hardware Implementation", for "weaving".
- No verified source for the official "native Python" CUDA announcement (memory: GTC 2025 and the `cuda-python` / `cuda.core` packages). Low.
- No verified source for the etymology of "kernel".

## 4. People

### Takeaway
CUDA came out of Ian Buck's Stanford Brook project. NVIDIA hired Buck in 2004 and paired him with John Nickolls, director of architecture for GPU computing, and together they turned Brook into CUDA. David Kirk was chief scientist from 1997 to 2009 and co-wrote the classic textbook. Bill Dally, former chair of Stanford CS, has been chief scientist since January 2009.

### Cited Findings
- **Ian Buck: no doutorado em Stanford criou a linguagem Brook para GPUs; a NVIDIA o contratou em 2004 e Brook virou CUDA.** — [Wikipedia: CUDA](https://en.wikipedia.org/wiki/CUDA); [Business Insider](https://www.businessinsider.nl/ian-buck-built-nvidias-secret-weapon-he-may-spend-the-rest-of-his-career-defending-it/) — High. His current role (VP of hyperscale and HPC) is from memory: Medium. He gave the kickoff remarks for CUDA's 20th anniversary at SC26 ([NVIDIA Blog](https://blogs.nvidia.com/?p=99922)). — Medium (seen only as a related-news headline)
- **John Nickolls: arquiteto do CUDA e diretor de arquitetura de computação em GPU. Morreu de câncer em 2011.** Jensen Huang has said Nickolls does not get the recognition he deserves. Nickolls co-authored the 2008 Tesla/SIMT paper. — [Business Insider](https://www.businessinsider.nl/ian-buck-built-nvidias-secret-weapon-he-may-spend-the-rest-of-his-career-defending-it/); [Computerworld](https://www.computerworld.com/article/4158040/nvidias-stephen-jones-on-the-toolkit-powering-gpus-a-wild-ride.html); [NVIDIA Research](https://research.nvidia.com/publication/2008-04_nvidia-tesla-unified-graphics-and-computing-architecture) — High for the role; Medium for the 2011 date (single source; I found no obituary)
- **David Kirk: cientista-chefe da NVIDIA de 1997 a 2009 e coautor do livro "Programming Massively Parallel Processors".** He co-wrote the book with Wen-mei Hwu (co-author from memory). Before NVIDIA he was chief scientist at Crystal Dynamics (1993–96). — [Wikipedia: David Kirk](https://en.wikipedia.org/wiki/David_Kirk_(scientist)) — High
- **Bill Dally: cientista-chefe da NVIDIA desde janeiro de 2009; antes, chefe do departamento de Ciência da Computação de Stanford (2005–2009).** He helped design the Bellmac 32, an early 32-bit microprocessor, at Bell Labs. He was also a professor at MIT. — [Wikipedia: Bill Dally](https://en.wikipedia.org/wiki/Bill_Dally) — High

### Inferences
- The story arc for the slide: a PhD student (Buck) plus a hardware architect (Nickolls) created CUDA, and twenty years later it has more than 11 million developers.

### Gaps
- I found no Computer History Museum oral history for Buck or Nickolls in this pass. The Ian Buck page on HPCwire returned 403.
- I found no primary obituary for Nickolls with an exact date.

## 5. Freely licensed images (Wikimedia Commons)

### Takeaway
Nine candidates, all checked through the Commons API in this session: three Vera Rubin photos (one public domain NASA image and two CC BY 4.0 NOIRLab images), Grace Hopper (public domain, US Navy), Ada Lovelace (public domain), David Blackwell (CC BY-SA 4.0), and three G80 images (die shot, die photo, card). Avoid the popular "Vera Rubin with antique globes" photo: it is credited to Mark Godfrey/AIP, Commons shows no license short name, and its category is "Attribution only license".

### Cited Findings
| # | Image | Commons file page | License | Author / credit |
|---|---|---|---|---|
| 1 | Vera Rubin at the Kitt Peak 36-inch telescope, 1970s (best for astronomers) | https://commons.wikimedia.org/wiki/File:Vera_Rubin_using_Kitt_Peak_National_Observatory%27s_36-inch_telescope.jpg | CC BY 4.0 | KPNO/NOIRLab/NSF/AURA |
| 2 | Vera Rubin measuring spectra, 1974, Carnegie DTM | https://commons.wikimedia.org/wiki/File:Vera_Rubin_measuring_spectra.jpg | CC BY 4.0 | NOIRLab/NSF/AURA |
| 3 | Vera Rubin portrait, 2009 (NASA Women in Astronomy conference) | https://commons.wikimedia.org/wiki/File:Vera_Rubin.jpg | Public domain (PD-NASA) | NASA |
| 4 | Commodore Grace M. Hopper, USN, 1984-01-20 | https://commons.wikimedia.org/wiki/File:Commodore_Grace_M._Hopper,_USN_(covered).jpg (cropped head-and-shoulders version: File:Commodore_Grace_M._Hopper,_USN_(covered)_head_and_shoulders_crop.jpg) | Public domain (US Navy, ID DN-SC-84-05971) | James S. Davis, US Navy |
| 5 | Ada Lovelace daguerreotype, c. 1843 | https://commons.wikimedia.org/wiki/File:Ada_Lovelace_daguerreotype_by_Antoine_Claudet_1843_-_cropped.png | Public domain | Antoine Claudet |
| 6 | David Blackwell, 1999 | https://commons.wikimedia.org/wiki/File:David_Blackwell_1999_(re-scanned,_cropped).jpg | CC BY-SA 4.0 | George Bergman (see also Oberwolfach photo collection) |
| 7 | NVIDIA G80 die shot, high-resolution stitched (the first CUDA GPU) | https://commons.wikimedia.org/wiki/File:Nvidia_G80_die_shot_-_high_resolution_(stitched).jpg | Public domain (Flickr PDM) | Martijn Boer |
| 8 | G80 die on a GeForce 8800 GTX (photo) | https://commons.wikimedia.org/wiki/File:NVIDIA_GeForce_8800GTX_G80_DSC05641_(23998787950).jpg | CC0 | Fritzchens Fritz |
| 9 | GeForce 8800 Ultra card | https://commons.wikimedia.org/wiki/File:NVIDIA_GeForce_8800_Ultra.png | Public domain | Hyins |

Also available: the NOIRLab image "Vera C. Rubin and Dark Matter", CC BY 4.0, Rubin Obs./NSF/AURA: https://commons.wikimedia.org/wiki/File:Vera_C_Rubin_and_Dark_Matter_(rubin-VeraRubin-Astronomer-and-Inspiration-2).jpg
- All license and author data above come from the Commons API (`prop=imageinfo&iiprop=extmetadata`), queried 2026-11-23. — [Wikimedia Commons](https://commons.wikimedia.org/) — High

### Inferences
- Suggested attribution format for CC BY images: "Foto: KPNO/NOIRLab/NSF/AURA, CC BY 4.0, via Wikimedia Commons". CC BY-SA (Blackwell) also requires naming the license. Public domain and CC0 need no attribution, but a credit line is courteous.
- Commons search turned up no CC die shots of modern chips (GA100, GH100, GB202), only pre-CUDA chips (NV43, G70, G71) and G80. The G80 die shot is the best "first CUDA chip" image.

### Gaps
- I found no free-licensed die shot of an Ampere or Blackwell chip. NVIDIA press images are not CC.
- The licenses of images 6, 7 and 8 come from the uploaders' Flickr/own-work claims as recorded on Commons. Open the file pages once more before the final deck.

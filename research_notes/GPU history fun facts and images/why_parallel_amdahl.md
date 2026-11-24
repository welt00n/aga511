# Why computing became parallel: Moore, Dennard, the power wall, Amdahl and Gustafson

Format of each finding: **Slide line** (one-liner) — detail — [Source](URL) — Confidence (High / Medium / Low).
"High" = checked against a primary source or two agreeing secondary sources in this session. "Medium" = one good secondary source, or primary not opened. "Low" = from memory or unverified; listed mainly in Gaps.

## Moore's law: the 1965 article, the 1975 revision, and transistor counts over time

### Takeaway
Moore's 1965 *Electronics* article predicted that the number of components per chip would double every year (65,000 by 1975), and in 1975 he slowed that to every two years. Transistor counts went from about 2,300 (Intel 4004, 1971) to 208 billion (NVIDIA Blackwell, 2024), roughly a 90-million-fold increase.

### Cited Findings
- **Slide: "1965: Moore extrapolated from 5 data points... and was right for 50 years."** The article "Cramming more components onto integrated circuits" ran in *Electronics* vol. 38 no. 8 on 19 April 1965. Moore adapted it from his 1964 internal Fairchild paper, extrapolated from five data points (1959–1964), and projected 65,000 components per chip by 1975, a doubling every 12 months. — [CHM Silicon Engine](https://www.computerhistory.org/siliconengine/moores-law-predicts-the-future-of-integrated-circuits/) — High
- **Slide: "1975: Moore revised it to doubling every 2 years."** At IEEE IEDM 1975 Moore, then at Intel, revised the rate to a doubling every two years. CHM says microprocessors, which are less dense than memories, were part of the reason. — [CHM](https://www.computerhistory.org/siliconengine/moores-law-predicts-the-future-of-integrated-circuits/) — High
- **Slide: "Moore didn't name it 'Moore's Law'. Carver Mead did."** — [CHM](https://www.computerhistory.org/siliconengine/moores-law-predicts-the-future-of-integrated-circuits/) — High (per CHM)
- **Slide: "A self-fulfilling prophecy."** CHM describes the prediction as one that pushed the industry to deliver the breakthroughs it needed each year. — [CHM](https://www.computerhistory.org/siliconengine/moores-law-predicts-the-future-of-integrated-circuits/) — High
- **Transistor-count data points (CPUs).** All from Wikipedia's "Transistor count" tables. — [Wikipedia: Transistor count](https://en.wikipedia.org/wiki/Transistor_count) — High for orders of magnitude
  - Intel 4004 (1971, 10 µm): 2,250. **Flag:** Intel and most popular sources say "2,300". Either is fine on a slide ("~2,300").
  - Intel 8086 (1978, 3 µm): 29,000
  - Intel 80386 (1985, 1.5 µm): 275,000
  - Intel Pentium (1993, 0.8 µm): 3,100,000
  - Pentium 4 Willamette (2000, 180 nm): 42,000,000. Prescott (2004, 90 nm): 112,000,000
  - Core 2 Duo Conroe (2006, 65 nm): 291,000,000
  - Largest chip listed: Cerebras Wafer Scale Engine 2 (2020, 7 nm): 2.6 trillion (a whole wafer)
- **Transistor-count data points (NVIDIA GPUs).** Same Wikipedia page. — [Wikipedia: Transistor count](https://en.wikipedia.org/wiki/Transistor_count) — High
  - G80 / GeForce 8800 (2006, 90 nm, the first CUDA GPU): 681 million
  - GF100 Fermi (2010, 40 nm): 3.2 billion
  - GK110 Kepler (2012, 28 nm): 7.08 billion
  - GV100 Volta (2017, 12 nm): 21.1 billion
  - GA100 Ampere / A100 (2020, 7 nm): 54.2 billion
  - GH100 Hopper / H100 (2022, 4 nm): 80 billion
  - Blackwell (2024, TSMC 4NP): 208 billion in a multi-chip module. Wikipedia lists this under "GB200 Grace Blackwell".
- **Slide: "Blackwell = two chips pretending to be one: 2 × 104 billion transistors, 10 TB/s between them."** NVIDIA says every Blackwell product uses two reticle-limited dies joined by a 10 TB/s chip-to-chip link (NV-HBI) and seen as a single GPU, with 208 billion transistors on custom TSMC 4NP. — [NVIDIA Blackwell architecture](https://www.nvidia.com/en-us/data-center/technologies/blackwell-architecture/); [IEEE Spectrum](https://spectrum.ieee.org/nvidia-blackwell) — High
- **Slide: "B200 memory: 192 GB HBM3e at 8 TB/s."** — [IEEE Spectrum](https://spectrum.ieee.org/nvidia-blackwell); [Tom's Hardware](https://www.tomshardware.com/pc-components/gpus/nvidias-next-gen-ai-gpu-revealed-blackwell-b200-gpu-delivers-up-to-20-petaflops-of-compute-and-massive-improvements-over-hopper-h100) — Medium (from search summaries, pages not opened)
- **Slide: "The first transistor: Bell Labs, 23 December 1947."** The Computer History Museum's replica is labelled as a replica of the first transistor, invented at Bell Labs on 23 December 1947. — [CHM catalog / Revolution exhibit](https://www.computerhistory.org/revolution/digital-logic/12/273) — High

### Inferences
- From 2,250 (4004) to 208 billion (Blackwell) is about a 9×10^7 increase in 53 years, or about 26.5 doublings. That is one doubling every ~2.0 years, which matches Moore's 1975 rate almost exactly. (Arithmetic on the data above.)
- From G80 (2006, the first CUDA GPU) to Blackwell (2024) is about 300× in 18 years, roughly one doubling every ~2.2 years.
- Since the end of Dennard scaling, the dies themselves have hit the reticle limit, so "more transistors" now also means "more chips per package" (Blackwell's two dies). This is parallelism at the packaging level.

### Gaps
- I did not open Moore's 1965 PDF myself. The facts come from CHM. Intel hosts a scan, but I did not verify its URL in this session.
- I could not get a GeForce 256 (1999) transistor count from the table excerpt I read.
- Our World in Data has a transistor-count dataset/grapher (ourworldindata.org/grapher/transistors-per-microprocessor). I did not open it this session. The Commons chart below is derived from it.

## Dennard scaling (1974), its end around 2005, the power wall, clocks stalling at 3–4 GHz, and "the free lunch is over"

### Takeaway
Dennard et al. (1974) showed that shrinking a MOSFET while lowering its voltage keeps power density constant, so every generation gave more, faster transistors "for free". Around 2004–2006 voltages and leakage stopped cooperating, chips hit the air-cooling power wall, clock rates froze, and the industry switched to multiple cores and, eventually, GPUs.

### Cited Findings
- **Slide: "1974, IBM: shrink the transistor and its power density stays the same."** Paper: R. H. Dennard, F. H. Gaensslen, H.-N. Yu, V. L. Rideout, E. Bassous and A. R. LeBlanc, "Design of ion-implanted MOSFET's with very small physical dimensions," *IEEE J. Solid-State Circuits* SC-9(5):256–268, Oct 1974. — [DOI 10.1109/JSSC.1974.1050511](https://doi.org/10.1109/JSSC.1974.1050511); [Wikipedia: Dennard scaling](https://en.wikipedia.org/wiki/Dennard_scaling) — High
- **Slide: "Each generation: ~30% smaller, 2× transistors, same power per area."** — [Wikipedia: Dennard scaling](https://en.wikipedia.org/wiki/Dennard_scaling) — High (standard textbook statement)
- **Slide: "It broke ~2005–2007: leakage and threshold voltage stopped shrinking."** Wikipedia dates the breakdown to around 2005–2007 and blames leakage current and threshold voltage that did not scale, so power density started rising. — [Wikipedia: Dennard scaling](https://en.wikipedia.org/wiki/Dennard_scaling) — High
- **Slide: "2004: Intel cancels its next Pentium 4 (Tejas) and Jayhawk, the power wall wins."** — [Wikipedia: Dennard scaling](https://en.wikipedia.org/wiki/Dennard_scaling) — Medium-High
- **Slide: "Power = C·V²·f, and in the 1990s we cheated on both V and f."** Horowitz (ISSCC 2014) says that in the 1990s voltage scaled down more slowly than constant-field scaling required (about the square root of feature-size scaling) and frequency scaled up faster (about the square). That is why power grew exponentially even before Dennard scaling formally broke. — [Horowitz, ISSCC 2014 PDF](https://www.gwern.net/doc/cs/hardware/2014-horowitz-2.pdf) (text extracted locally from the PDF) — High
- **Slide: "Early 2000s: processors hit the power wall for air cooling."** Horowitz: "rapid scaling of clock frequency stopped in the early 2000s." The first of his two reasons is hitting the power wall of a low-cost heatsink with air cooling. — [Horowitz ISSCC 2014](https://www.gwern.net/doc/cs/hardware/2014-horowitz-2.pdf) — High
- **Slide: "Clock speeds stopped climbing around 2005. Core counts took off instead."** Wikipedia: frequency has stagnated at about 4–6 GHz since about 2005, at about 100 W TDP per CPU, and manufacturers moved to multicore. "Dark silicon" names the part of a chip that cannot be powered at once. — [Wikipedia: Dennard scaling](https://en.wikipedia.org/wiki/Dennard_scaling); [Esmaeilzadeh et al., "Dark silicon and the end of multicore scaling", ISCA 2011](https://doi.org/10.1145/2000064.2000108) — High (that the trend exists); the exact "4–6 GHz" band is Wikipedia's wording. Mainstream CPUs mostly sat at 3–4 GHz base clocks, with today's turbo peaks just above 5 GHz.
- **Slide: "Herb Sutter, March 2005: 'The Free Lunch Is Over'."** Herb Sutter, "The Free Lunch Is Over: A Fundamental Turn Toward Concurrency in Software," *Dr. Dobb's Journal* 30(3), March 2005. Thesis: software would no longer get faster on its own as each new CPU arrived. Programmers would have to write concurrent code to use multicore chips. — [gotw.ca/publications/concurrency-ddj.htm](http://www.gotw.ca/publications/concurrency-ddj.htm) — Medium: title, venue and thesis are well known, but the page failed to load in this session (SSL error), so I could not check exact quotes or his clock-speed figures.
- **Slide: "Bob Dennard's paper also made your DRAM possible."** Not verified. See Gaps.

### Inferences
- The story for the class is simple. Moore's law, transistors keep getting cheaper, continued. Dennard scaling, transistors also getting faster and cooler, ended. So after ~2005 the extra transistors could only buy performance as more parallel units: multicore CPUs and, at the extreme, GPUs with dozens of SMs and thousands of lanes.
- The CC0 Commons chart "CPU clock speed and core count" shows this crossover in one picture (see the image list below).

### Gaps
- Exact top clock numbers (for example Pentium 4 at 3.8 GHz in 2004) were not verified this session.
- The famous "power density approaching a nuclear reactor / rocket nozzle / Sun's surface" comparison (usually credited to Fred Pollack, MICRO 1999, or Pat Gelsinger, ISSCC 2001) was not verified. Use it only with a "reportedly" caveat, or skip it.
- I did not verify that the same IBM team invented DRAM (Dennard's one-transistor DRAM cell patent, 1968) in this session.

## Gene Amdahl's 1967 AFIPS paper: what it actually says, and his career

### Takeaway
Amdahl's 3-page 1967 paper argued **against** the multiprocessor/array approach and **for** fast single processors. It contains **no equations**, only prose and one figure. The formula 1/(s + p/N) that carries his name was written down by others later (Gustafson's 1988 paper is a classic place where it appears).

### Cited Findings
- **Slide: "Amdahl 1967: a 3-page talk *against* parallel computers."** Title: "Validity of the single processor approach to achieving large scale computing capabilities," AFIPS Spring Joint Computer Conference, Atlantic City, 18–20 April 1967, AFIPS Conf. Proc. vol. 30, pp. 483–485. The abstract says it demonstrates "the continued validity of the single processor approach" and the weaknesses of the multiple-processor approach. — [IEEE SSCS News reprint, Summer 2007 (PDF, Stony Brook copy)](https://www3.cs.stonybrook.edu/~rezaul/Spring-2019/CSE613/reading/Amdahl-1967.pdf); [DOI 10.1145/1465482.1465560](https://doi.org/10.1145/1465482.1465560) — High (I read the full text)
- **Slide: "The famous formula isn't in the paper. There are no equations at all."** The reprint is pure prose plus one figure. The 2007 reprint was made because the figure in the original was illegible. — [SSCS reprint PDF](https://www3.cs.stonybrook.edu/~rezaul/Spring-2019/CSE613/reading/Amdahl-1967.pdf) (read in full); [search summary of the SSCS reprint note](https://jeewhanchoi.github.io/uocis531f23/Amdahl.pdf) — High
- **Slide: "His real number: 40% of instructions were 'housekeeping' → max speed-up 5–7×."** Amdahl wrote that data-management housekeeping had been nearly constant for ten years at 40% of executed instructions. It looked sequential, so overhead alone would cap throughput at "five to seven times" the sequential rate. That is Amdahl's law in words. — [SSCS reprint](https://www3.cs.stonybrook.edu/~rezaul/Spring-2019/CSE613/reading/Amdahl-1967.pdf) — High
- **Slide: "His conclusion: parallel speed is wasted unless sequential speed keeps up."** He wrote that effort spent on high parallel rates is wasted unless matched by nearly equal gains in sequential processing rates. — [SSCS reprint](https://www3.cs.stonybrook.edu/~rezaul/Spring-2019/CSE613/reading/Amdahl-1967.pdf) — High
- **Slide: "His figure compared a 32-lane SIMD machine with vector pipelines."** Machine A had 32 arithmetic units under one instruction stream, which is basically a "warp". Machines B and C were pipelined/vector designs. The probable operating point was 25% data-management overhead plus 10% forced-sequential operations. — [SSCS reprint](https://www3.cs.stonybrook.edu/~rezaul/Spring-2019/CSE613/reading/Amdahl-1967.pdf) — High
- **Slide: "Amdahl also complained about irregular boundaries and inhomogeneous interiors, which is very relevant to astronomy codes."** He listed real-problem complications (irregular boundaries, inhomogeneous interiors, state-dependent computation, different propagation rates) that hurt "geometrically related" parallel processors. He estimated the degradation at one-half to one order of magnitude versus idealized problems. — [SSCS reprint](https://www3.cs.stonybrook.edu/~rezaul/Spring-2019/CSE613/reading/Amdahl-1967.pdf) — High
- **Slide: "He even quoted 'Keep the faith, baby!' in a computer architecture paper."** He quoted Rev. Adam Clayton Powell about overcoming sequential bottlenecks. He also argued, via Grosch's law, that twice the hardware in one processor gives 4× the performance, while two processors sharing memory give only ~1.8×. — [SSCS reprint](https://www3.cs.stonybrook.edu/~rezaul/Spring-2019/CSE613/reading/Amdahl-1967.pdf) — High
- **Slide: "The formula 1/(s + p/N) appears explicitly in Gustafson (1988)."** Gustafson writes "Speedup = (s + p)/(s + p/N) = 1/(s + p/N)" and attributes the argument to Amdahl 1967. — [Gustafson 1988, CACM (Utah PDF)](https://users.cs.utah.edu/~hari/teaching/paralg/Gustafson88.pdf) — High
- **Misattribution note.** Wikipedia's Amdahl's law article presents the formula without saying it is absent from the paper, and the article carries accuracy-dispute tags. — [Wikipedia: Amdahl's law](https://en.wikipedia.org/wiki/Amdahl%27s_law) — High (that the tags exist)
- **Intel's 2007 caption on the reprint.** Justin Rattner (Intel) wrote that scaled problems make the sequential component negligible, already mixing in Gustafson's view. — [SSCS reprint](https://www3.cs.stonybrook.edu/~rezaul/Spring-2019/CSE613/reading/Amdahl-1967.pdf) — High
- **Career facts** — [Wikipedia: Gene Amdahl](https://en.wikipedia.org/wiki/Gene_Amdahl) — Medium-High
  - Born 16 Nov 1922, Flandreau, South Dakota. Died 10 Nov 2015, Palo Alto.
  - PhD in theoretical physics, University of Wisconsin–Madison (1952). As a grad student he designed the WISC computer (Wisconsin Integrally Synchronized Computer). Wikipedia is inconsistent on the thesis year (1951/1952/1953).
  - At IBM he worked on the 704, the 709 and Stretch (7030). He returned in 1960 and was chief architect of the System/360. Named IBM Fellow in 1965.
  - **Slide: "He left IBM in 1970 to build cheaper IBM-compatible mainframes, backed by Fujitsu."** Amdahl Corporation (Sunnyvale) shipped the 470V/6 in 1975, a plug-compatible mainframe.
  - **Slide: "He gave us the word 'FUD'."** Wikipedia's See-also credits him with coining "FUD" for IBM's sales tactics. — Medium (secondary; some sources credit others)
- **Irony for the slide.** The man who "proved" parallelism has limits made his name on single-processor mainframes, and his law is now the standard tool for measuring GPU parallelism. (Framing based on the findings above.)

### Inferences
- For the presenter's SM-scaling experiments: Amdahl's 1967 argument is about a **fixed workload** spread over more units. That is exactly what you measure by running the same kernel/problem on 1, 2, …, N SMs (strong scaling).

### Gaps
- Who first wrote the formula in algebraic form is not settled by my sources. It is in Gustafson 1988 and widely in 1970s–80s literature (Wikipedia cites Rodgers 1985 for "Amdahl's argument"), but I found no authoritative "first derivation" claim. Say "later authors", not a specific name.
- Eckert–Mauchly Award (Amdahl received it in 1987) and other honours were not checked this session.

## John Gustafson's 1988 "Reevaluating Amdahl's Law": scaled speedup, the 1024-processor hypercube, and the Karp challenge

### Takeaway
At Sandia, Gustafson, Montry and Benner got ~1,000× "scaled" speedups on a 1,024-processor nCUBE hypercube. Gustafson's one-and-a-half-page CACM note (May 1988) argued that real users grow the problem with the machine, so speedup should be measured with fixed **time**, not fixed size: scaled speedup = s + p·N. The work won the first Gordon Bell Prize and the Karp challenge.

### Cited Findings
- **Slide: "1988: 'Amdahl's law is misused' — John Gustafson, Sandia."** "Reevaluating Amdahl's Law," *Communications of the ACM* 31(5), May 1988, pp. 532–533. — [Gustafson 1988 PDF](https://users.cs.utah.edu/~hari/teaching/paralg/Gustafson88.pdf) (read in full); [DOI 10.1145/42411.42415](https://doi.org/10.1145/42411.42415) — High
- **Slide: "1024 processors, speedups of 1016–1021×."** On a 1024-processor hypercube, the three Sandia applications reached 1021 (beam stress analysis, conjugate gradients), 1020 (baffled surface-wave simulation, explicit finite differences) and 1016 (unstable fluid flow, flux-corrected transport), with serial fractions s = 0.4–0.8%. — [Gustafson 1988](https://users.cs.utah.edu/~hari/teaching/paralg/Gustafson88.pdf) — High
- **Slide: "Amdahl would predict ~167× at 0.5% serial, yet they got 1020×."** Gustafson's Figure 1 plots Amdahl speedup for N = 1024 and labels 1024× (s=0), 288×, 167×, 91×, 63×, 48×, 31×, 24× as s rises toward 4%. He calls it "unforgivingly steep" near s = 0. — [Gustafson 1988](https://users.cs.utah.edu/~hari/teaching/paralg/Gustafson88.pdf) — High
- **Slide: "Key insight: users don't keep problem size fixed, they keep run time fixed."** Gustafson argues that you only run a fixed-size problem on varying processor counts "when doing academic research". In practice the problem size scales with the number of processors (grid resolution, timesteps, …). — [Gustafson 1988](https://users.cs.utah.edu/~hari/teaching/paralg/Gustafson88.pdf) — High
- **Slide: "Scaled speedup = s + p·N = N − (N−1)·s, a straight line, not a cliff."** Gustafson credits the formula to **E. Barsis** at Sandia. This is an attribution nuance worth mentioning, since "Gustafson's law" was partly Barsis's. — [Gustafson 1988](https://users.cs.utah.edu/~hari/teaching/paralg/Gustafson88.pdf); [Wikipedia: Gustafson's law](https://en.wikipedia.org/wiki/Gustafson%27s_law) — High
- **Slide: "Gustafson wanted to break the 'mental block' against massive parallelism."** He says speedup should be measured by scaling the problem to the processor count. — [Gustafson 1988](https://users.cs.utah.edu/~hari/teaching/paralg/Gustafson88.pdf) — High
- **The underlying technical report.** Benner, Gustafson and Montry, "Development and analysis of scientific application programs on a 1024-processor hypercube," SAND 88-0317, Feb 1988. A journal version appeared in SIAM J. Sci. Stat. Comput. (July 1988). — [Gustafson 1988 references](https://users.cs.utah.edu/~hari/teaching/paralg/Gustafson88.pdf); [paper copy](https://corpora.tika.apache.org/base/docs/govdocs1/803/803231.pdf) — High / Medium
- **Slide: "The Karp challenge: show a 200× speedup on a real problem."** After a 1985 conference, Alan Karp challenged the community to show a speedup of at least 200 on a real scientific application on a general-purpose MIMD computer. — [Denning, RIACS 1988 report (NASA NTRS)](https://ntrs.nasa.gov/api/citations/19890016257/downloads/19890016257.pdf) (via search summary) — Medium
- **Slide: "Gordon Bell paid $1,000 of his own money: the first Gordon Bell Prize (1988) went to the Sandia team."** The prize was awarded at COMPCON, San Francisco, early March 1988. Sources give 1 or 2 March. — [NASA NTRS report](https://ntrs.nasa.gov/api/citations/19890016257/downloads/19890016257.pdf); [Bell et al. 30-year Gordon Bell Prize retrospective, IJHPCA 2018](https://thesalmons.org/john/pubs/gordon-bell-ijsa-2018.pdf) — Medium (from search summaries; amount and date not checked in the full text)
- **Hardware.** nCUBE hypercube, 1,024 nodes, 512 KB private memory per node. — [NASA NTRS report](https://ntrs.nasa.gov/api/citations/19890016257/downloads/19890016257.pdf) (via search summary) — Medium
- **CONFLICT / nuance to flag.** One search summary says the Bell-prize report cites speedups of "roughly 400 to 600" for the same three codes. Those are almost certainly the **fixed-size** speedups, while 1016–1021 are the **scaled** ones in the CACM note. Present both: "≈ 500× with fixed size (already beyond Karp's 200×), ≈ 1,020× scaled." — [NASA NTRS report](https://ntrs.nasa.gov/api/citations/19890016257/downloads/19890016257.pdf) vs [Gustafson 1988](https://users.cs.utah.edu/~hari/teaching/paralg/Gustafson88.pdf) — Medium (exact fixed-size figures not verified)
- **Sandia's claim.** Sandia's history page says this was the only Karp Challenge ever awarded. — [Sandia platforms page (UNT web archive)](https://webarchive.library.unt.edu/eot2008/20090117043612/http:/www.cs.sandia.gov/platforms/index.html) — Low-Medium (self-reported)

### Inferences
- In GPU terms: Amdahl = **strong scaling** (same problem, more SMs). Gustafson = **weak scaling** (problem grows with SMs: more particles, finer grid, more pixels). If the presenter's two projects measure speedup vs. number of SMs at fixed size, they are testing Amdahl. A weak-scaling run would show the Gustafson line.
- A nice astronomy hook: astronomers almost always use extra compute for bigger simulations (more N-body particles, higher resolution), which is Gustafson's point exactly.

### Gaps
- Exact fixed-size speedups from SAND 88-0317 / SIAM paper not verified.
- I did not verify Gustafson's later career (Ames Lab, Intel, AMD, unum/posit number formats) this session.

## Vivid fun facts: the energy of moving data vs computing (Horowitz, ISSCC 2014) and others

### Takeaway
Horowitz's ISSCC 2014 plenary shows that computing is cheap and moving data is expensive. A DRAM access costs ~1–2 nJ, two orders of magnitude more than an arithmetic operation or a cache access (~10 pJ), and a 32-bit add costs ~0.1 pJ. This is why GPUs care about shared memory, registers and coalescing.

### Cited Findings
- **Slide: "Fetching from DRAM costs ~100× more energy than computing."** Horowitz: a DRAM access (1 to 2 nJ) costs a couple of orders of magnitude more than an internal cache access or functional operation (10 pJ). — [Horowitz, "Computing's energy problem (and what we can do about it)", ISSCC 2014, paper 1.1, pp. 10–14 (PDF)](https://www.gwern.net/doc/cs/hardware/2014-horowitz-2.pdf); [DOI 10.1109/ISSCC.2014.6757323](https://doi.org/10.1109/ISSCC.2014.6757323) — High (text extracted from the PDF)
- **Slide: "Even with better I/O, DRAM is ~10 pJ/bit, or 0.6 nJ for 8 bytes."** DRAM I/O is "over 20pJ/bit" today. — [Horowitz 2014](https://www.gwern.net/doc/cs/hardware/2014-horowitz-2.pdf) — High
- **Slide: "One CPU instruction ≈ 70 pJ of overhead; the add itself is a few pJ."** Horowitz: "the programmable nature of a processor has high energy overhead, 70pJ/instruction, vs. a few pJ for an operation." A first-level cache fetch costs about 20 pJ. — [Horowitz 2014](https://www.gwern.net/doc/cs/hardware/2014-horowitz-2.pdf) — High. This is a great argument for SIMT/GPUs, which spread one instruction fetch over 32 threads.
- **Slide: "Best possible ≈ 1 pJ per operation (1000 MOPS/mW), needing short integers and extreme locality."** — [Horowitz 2014](https://www.gwern.net/doc/cs/hardware/2014-horowitz-2.pdf) — High
- **Commonly used 45 nm table (Horowitz 2014 figure):** 8-bit add 0.03 pJ; 32-bit add 0.1 pJ; 32-bit SRAM/cache read (8 KB) ~5–10 pJ; 32-bit DRAM read ~640 pJ. — [MIT 6.5930 lecture slides citing Horowitz](https://csg.csail.mit.edu/6.5930/lectures/L11-Advanced_Tech.pdf) (via search summary) — Medium. The figure in the PDF uses embedded fonts, so I could not extract its numbers. Cross-check the figure before quoting. Do not mix these with the 64-bit table in [arXiv 1602.04183](https://ar5iv.labs.arxiv.org/html/1602.04183), which uses different values.
- **Slide: "A 32-bit add is ~6,000× cheaper than a DRAM read."** 640 / 0.1 ≈ 6,400. — derived from the Medium-confidence table above — Medium
- **Slide: "The first transistor was a chunk of germanium, two gold foils and a paperclip-like spring."** Commons description of the Lucent 1997 replica: the point-contact effect happens in the germanium surface under a triangular tip, with two closely spaced gold foils as emitter and collector. — [Commons file page](https://commons.wikimedia.org/wiki/File:Replica-of-first-transistor.jpg) — High (the "paperclip" phrasing is common folklore, so say "spring" or omit)
- **Slide: "1947: 1 transistor. 2024: 208,000,000,000 on one GPU package."** — [CHM](https://www.computerhistory.org/revolution/digital-logic/12/273); [NVIDIA](https://www.nvidia.com/en-us/data-center/technologies/blackwell-architecture/) — High

### Inferences
- Horowitz's numbers also explain why Amdahl's "serial fraction" on a GPU is often really memory traffic and synchronization, not just serial code. Amdahl's own 1967 paper already counted "data management housekeeping" as the killer overhead.

### Gaps
- Heat-density comparisons (hot plate, nuclear reactor) were not verified. Avoid them or cite as folklore.
- I did not obtain the original Horowitz figure values directly.

---

## Images (all verified on Wikimedia Commons file pages this session)

| # | Image | Commons file page | License | Author / credit line |
|---|---|---|---|---|
| 1 | Moore's law transistor-count chart, 1970–2020 (log scale, every dot a chip) | https://commons.wikimedia.org/wiki/File:Moore%27s_Law_Transistor_Count_1970-2020.png | CC BY 4.0 | Max Roser & Hannah Ritchie, Our World in Data (2020). Source: ourworldindata.org/uploads/2020/11/Transistor-Count-over-time.png |
| 2 | Gene Amdahl speaking at a UW–Madison alumni event, Computer History Museum, 13 March 2008 | https://commons.wikimedia.org/wiki/File:Amdahl_march_13_2008.jpg | CC BY 3.0 | Perry Kivolowitz |
| 3 | Replica of the first (point-contact) transistor, made by Lucent in 1997 for the 50th anniversary | https://commons.wikimedia.org/wiki/File:Replica-of-first-transistor.jpg | Public domain (PD-USGov-POTUS, Executive Office of the President work) | Federal employee / White House Millennium Time Capsule page. Replica by Lucent Technologies |
| 4 | CPU clock speed and core count over time, log scale ("the power wall is visible") | https://commons.wikimedia.org/wiki/File:CPU_clock_speed_and_Core_count_Graph.png | CC0 1.0 | RenderingBlenders (2024); pre-2000 data from OWID's "Microprocessor clock speed" |

Alternate transistor image (not opened on Commons directly, only via a mirror): "Nachbau des ersten Transistors.jpg", a replica at Heinz Nixdorf MuseumsForum, reportedly CC BY-SA 3.0. Verify at https://commons.wikimedia.org/wiki/File:Nachbau_des_ersten_Transistors.jpg before use.
**Die photo: not found/verified this session (gap).** Try searching Commons for "Intel 4004 die" or a "GF100/GA100 die shot" and check each license individually.

## Data series for simple charts

**Series A: transistor counts (log-y chart).** Source: [Wikipedia: Transistor count](https://en.wikipedia.org/wiki/Transistor_count); Blackwell also from [NVIDIA](https://www.nvidia.com/en-us/data-center/technologies/blackwell-architecture/).

| Year | Chip | Transistors |
|---|---|---|
| 1971 | Intel 4004 | 2,250 (often quoted 2,300) |
| 1978 | Intel 8086 | 29,000 |
| 1985 | Intel 80386 | 275,000 |
| 1993 | Intel Pentium | 3,100,000 |
| 2000 | Pentium 4 (Willamette) | 42,000,000 |
| 2006 | NVIDIA G80 (first CUDA GPU) | 681,000,000 |
| 2010 | NVIDIA GF100 Fermi | 3,200,000,000 |
| 2017 | NVIDIA GV100 Volta | 21,100,000,000 |
| 2020 | NVIDIA GA100 (A100) | 54,200,000,000 |
| 2022 | NVIDIA GH100 (H100) | 80,000,000,000 |
| 2024 | NVIDIA Blackwell (2 dies) | 208,000,000,000 |

**Series B: Amdahl vs Gustafson for N = 1024 (Gustafson's own Figure 1 numbers).** Amdahl values are as labelled in [Gustafson 1988, Fig. 1](https://users.cs.utah.edu/~hari/teaching/paralg/Gustafson88.pdf). I recomputed them as 1/(s + (1−s)/1024) and they match to rounding: s = 0.25% → 288, 0.5% → 167, 1% → 91, 1.5% → 63, 2% → 48, 3% → 31, 4% → 24. The Gustafson column is computed with N − (N−1)·s.

| Serial fraction s | Amdahl speedup (fixed size) | Gustafson scaled speedup |
|---|---|---|
| 0% | 1024 | 1024 |
| 0.25% | 288 | 1021 |
| 0.5% | 167 | 1019 |
| 1% | 91 | 1014 |
| 1.5% | 63 | 1009 |
| 2% | 48 | 1004 |
| 3% | 31 | 993 |
| 4% | 24 | 983 |

(Sandia's measured 1016–1021 at s = 0.4–0.8% sits on the Gustafson line.) The presenter can overlay his own measured speedup-vs-SM-count curve on an Amdahl curve fitted to his serial fraction.

# Explaining GPUs and parallel computing: demos, analogies, pop culture and scale comparisons

Context: notes for a warm, engaging university class on GPU/CUDA programming (astronomy students, Brazil, class in Portuguese, 2026-11-24). Each item: one line, source, confidence (High / Medium / Low). Numbers that disagree across sources are flagged rather than silently picked.

## 1. The MythBusters CPU-vs-GPU paintball demo (NVISION 2008)

### Takeaway
At NVIDIA's NVISION 08 (San Jose, 25-28 Aug 2008), Adam Savage and Jamie Hyneman contrasted a small robot that painted a smiley face one shot at a time (the "CPU") with a massively parallel paintball rig that fired ~1,100 paintballs at once to paint a Mona Lisa in a fraction of a second (the "GPU"). The core story is solid. The exact barrel count and time vary by source, and "Leonardo 2" is only weakly sourced.

### Cited Findings
- Event: NVISION 08, 25-28 Aug 2008, San Jose Center for the Performing Arts. Adam and Jamie showed GPUs solving certain tasks faster in parallel than CPUs "by painting a Mona Lisa with a massively parallel paint gun". Confidence: High. [Wikipedia: Nvision](https://en.wikipedia.org/wiki/Nvision)
- The "CPU" robot drew a smiley face one stroke/shot at a time. Coverage calls it "Smiley". Confidence: Medium (the name comes from secondary coverage). [bit-tech](https://bit-tech.net/news/mythbusters-finish-nvision-in-style/1); [Laughing Squid](https://laughingsquid.com/mythbusters-paint-mona-lisa-with-1100-barrel-paint-ball-gun/)
- Barrel count conflict: "1100-barrel paintball gun" ([Gizmodo](https://gizmodo.com/mythbusters-build-a-1100-barrel-paintball-gun-to-paint-5043303); [Hackaday](https://hackaday.com/2008/08/29/1100-barrel-paintball-gun)); "1,100 paintballs" in the TechCrunch headline, but its URL slug says 2100 ([TechCrunch](https://techcrunch.com/2008/08/28/mythbusters-gpu-vs-cpu-demo-2100-paintballs-make-the-mona-lisa-in-275ms)); "1102-barrelled" ([Make](https://makezine.com/article/craft/mona-lisa-cannon)); "2100 massively parallel barrel processors" ([Tom's Hardware](https://www.tomshardware.com/news/GeForce-Nvision-Mona-Lisa-Mythbustrs,6291.html)). Use "about 1,100". Confidence: Medium.
- Time conflict: 275 ms per TechCrunch and Laughing Squid ([TechCrunch](https://techcrunch.com/2008/08/28/mythbusters-gpu-vs-cpu-demo-2100-paintballs-make-the-mona-lisa-in-275ms)); 80 ms per NVIDIA's own NVISION page and a Manufacturing.net headline ("The 80 millisecond Mona Lisa") ([NVIDIA NVISION 2008](https://www.nvidia.com/content/nvision2008); [Manufacturing.net](https://www.manufacturing.net/industry40/article/13215687/the-80-millisecond-mona-lisa), which returned 403 to me, so I saw only the title and snippet). Safe slide wording: "less than a third of a second". Confidence: Medium.
- Name "Leonardo 2.0": seen only in a Manufacturing.net search snippet ("built the Leonardo 2.0"). I could not open the page. Confidence: Low. Avoid the name on a slide, or say "the rig".
- Official/primary video links:
  - NVIDIA developer forum (2009) links the video titled "NVIDIA: Adam and Jamie explain parallel processing on GPU's": https://www.youtube.com/watch?v=ZrJeYFxpUyQ. Confidence: Medium (the link is confirmed in the forum, but I did not check whether it is still live). [NVIDIA Developer Forums](https://forums.developer.nvidia.com/t/mythbusters-explain-cpu-vs-gpu-processing-video-from-nvision-08/8259)
  - TechCrunch's Aug 2008 article embedded https://www.youtube.com/watch?v=fKK933KK6Gg. Confidence: Medium (not checked for liveness). [TechCrunch](https://techcrunch.com/2008/08/28/mythbusters-gpu-vs-cpu-demo-2100-paintballs-make-the-mona-lisa-in-275ms)
- Critical reception (a useful "flag the myth" moment): the Mona Lisa was "a very primitive version" ([Fudzilla](https://fudzilla.com/news/graphics/11699-nvidia-shoots-paint-in-intels-face)); Hackaday noted the presentation was produced by NVIDIA, with an obvious bias, and commenters asked whether the image was effectively pre-printed ([Hackaday](https://hackaday.com/2008/08/29/1100-barrel-paintball-gun)); CDM's analysis is titled "CPU vs GPU Mythbusters demo reveals a lot" ([CDM](https://cdm.link/cpu-vs-gpu-mythbusters-demo-reveals-a-lot/)).
- Free image: Mona Lisa (C2RMF retouched), **Public domain**, author Leonardo da Vinci. https://commons.wikimedia.org/wiki/File:Mona_Lisa,_by_Leonardo_da_Vinci,_from_C2RMF_retouched.jpg. Confidence: High (Commons API metadata). Pair it with a "pixel grid" overlay to show "one thread per pixel".

### Inferences
- Honest teaching use: the demo shows *data parallelism* well (every barrel does the same thing to a different pixel, all at once). It is misleading in three ways you can turn into a discussion: (a) the rig is a fixed-function "printer". Each barrel fires once, so there is no computation, branching or memory traffic. (b) The setup cost (loading 1,100 barrels, aiming) is the analogue of host-to-device copies and kernel launch overhead, which the demo hides. (c) A real CPU also has several cores and SIMD units, so "one shot at a time" is a caricature.
- Good class question: "Which part of a CUDA program corresponds to loading the paintballs?" (Answer: `cudaMemcpy` / data transfer.)

### Gaps
- I could not find a Discovery/MythBusters official clip page, or confirm a current official NVIDIA YouTube upload. A widely shared upload titled "Mythbusters Demo GPU versus CPU" (ID -P28LKWTzrI) exists from memory, but YouTube returned 403 to my fetch, so it is unverified. Test both IDs above before class.
- No primary source for air pressure, rig dimensions or the exact barrel count.

## 2. Analogies: which are accurate, which mislead, and the 2-3 best for throughput vs latency and SIMT

### Takeaway
The analogies that work best are **sports car vs bus** (latency vs throughput), **highway lanes** (Stanford CS149: throughput grows with lanes while a single trip does not get faster), and a **professor plus teams of students grading exams**, extended so that each team of 32 must follow one instruction read aloud (SIMT/warps, with divergence). Analogies like NVIDIA's "CPU is the brain, GPU the soul" are memorable but explain nothing.

### Cited Findings
- NVIDIA's own framing (2009 blog): CPU = "a few cores with lots of cache memory that can handle a few software threads at a time"; GPU = "hundreds of cores that can handle thousands of threads simultaneously". The headline analogy is "CPU... the brains of a PC. The GPU its soul." Confidence: High. [NVIDIA Blog, 2009](https://blogs.nvidia.com/blog/2009/12/16/whats-the-difference-between-a-cpu-and-a-gpu)
- Sports car vs bus: the car wins on per-trip latency, the bus wins on throughput (people moved per hour). Confidence: High that the analogy is used in course notes. [Course notes: pipelining](https://8b63a852.course-notes.pages.dev/content/pipeline); CPU = sports car, GPU = school bus ([GPU intro notes](https://junuxyz.notion.site/Part-I-Intro-to-GPUs-6bbb1679d85541468b64a04dfd498e91)).
- Highway analogy, Stanford CS149 (Fall 2021): adding lanes raises throughput without changing a car's trip time; driving faster lowers latency. [Stanford CS149 slide 26](https://gfxcourses.stanford.edu/cs149/fall21/lecture/progmodels/slide_26); [slide 37](https://gfxcourses.stanford.edu/cs149/fall21/lecture/progmodels/slide_37). Confidence: High.
- Race car vs cargo truck (CPU vs GPU), framed around moving data. [Hackaday car-analogy tag](https://hackaday.com/tag/car-analogy). Confidence: Medium.
- Water in a pipe (latency = travel time of a parcel, throughput = flow), from a KTH GPU lecture. [KTH Canvas](https://canvas.kth.se/courses/12406/modules/items/158600). Confidence: Medium (course page).
- "Few heavyweight high-clock cores vs many lightweight slower cores for simple repetitive tasks" (Stanford CS149 lecture discussion). [Stanford CS149 slide 56](https://gfxcourses.stanford.edu/cs149/fall21/lecture/whyparallelism/slide_56). Confidence: Medium (student comment on the slide page).
- "Divide a complex task into many smaller chunks and run them in parallel" (AWS explainer). [AWS](https://aws.amazon.com/compare/the-difference-between-gpus-and-cpus/). Confidence: High.
- Textbook-grade CPU vs GPU hardware chapter: [Dive into Deep Learning 13.4 Hardware](https://d2l.ai/chapter_computational-performance/hardware.html). Confidence: High as a resource.

### Inferences
- **Accurate and recommended (top 3):**
  1. *Carro esportivo vs ônibus* (sports car vs bus): perfect for **latency vs throughput**. Bonus SIMT twist: everyone on the bus goes to the same stop. Passengers who want different stops (divergent branches) force the bus to make multiple trips, serving each group while the others sit idle.
  2. *Rodovia com mais faixas* (more highway lanes, CS149): explains why more parallel units raise throughput without making one task faster, and links naturally to Amdahl's law (the single-lane toll booth = the serial part).
  3. *Professor e alunos corrigindo provas* (professor plus students grading exams), **refined for SIMT**: the professor (CPU/host) hands piles of exams to many students (threads). Students sit in rows of 32 (a warp), and a row leader reads one instruction aloud ("check question 3"). Everyone in the row executes it on their own exam in lockstep. If some exams need a different rubric (an `if` branch), the rest of the row waits. This captures warps, SIMT and divergence, which plain "many workers" does not.
- **Misleading or incomplete:**
  - "Many simple workers" alone: implies GPU threads are fully independent like separate people. On real GPUs, threads in a warp share an instruction stream, so the analogy hides divergence and memory coalescing.
  - "GPU has 16,384 cores vs CPU 16 cores": a "CUDA core" is closer to a SIMD lane than to a CPU core, so the ratio overstates the difference. (One source notes CUDA cores "are generally less powerful than individual CPU cores", but I saw that only as a search snippet.)
  - "Brain vs soul" (NVIDIA 2009): memorable, but conveys no mechanism.
  - MythBusters: see section 1 (fixed-function, no computation, hides transfer cost).

### Gaps
- I found no authoritative source for the "professor and students grading exams" analogy specifically (it is common in classrooms). The SIMT refinement above is my construction.
- I did not verify the specific analogy used in the NVIDIA CUDA C++ Programming Guide (it has the well-known "CPU devotes transistors to cache/control, GPU to data processing" figure). Check the guide's introduction if you want to cite it.

## 3. Free classroom demos and interactive visualizations (reduction, warps, Amdahl's law)

### Takeaway
The best free, showable resources are: Mark Harris's NVIDIA "Optimizing Parallel Reduction in CUDA" slides (classic step-by-step reduction), the browser-based CUDA Algorithm Lab (interactive reduction/warp idling), the MythBusters video, the Amdahl's law plot on Wikimedia Commons, and the Stanford CS149 lecture slides. Udacity CS344 (NVIDIA's free MOOC) has been retired.

### Cited Findings
- Mark Harris, "Optimizing Parallel Reduction in CUDA" (NVIDIA): the progression from interleaved addressing to unrolled warp-level reduction, the canonical reduction teaching deck. PDF: https://developer.download.nvidia.com/compute/cuda/1.1-Beta/x86_website/projects/reduction/doc/reduction.pdf. Confidence: High that the resource exists and is free (URL from search results; I did not open the PDF).
- CUDA Algorithm Lab: open-source, browser-based visualizations. The reduction section has 13 steps from a naive sum to warp shuffles. You can step forward and back, change input size and hover over threads, and it shows warp utilization falling as threads go idle. Hosted at https://ourarash.github.io/cuda-algorithm-lab. The author uses it in a USC course. Confidence: Medium. The details come from the author's article ([Level Up Coding](https://levelup.gitconnected.com/learn-cuda-algorithms-by-watching-them-run-c8dbb0d9f0e4)), which returned 403 to me, so I saw only snippets and did not open the live site.
- Mimir: a real-time interactive visualization library for CUDA programs (arXiv 2025), better suited to research than to lectures. [arXiv 2504.20937](https://arxiv.org/pdf/2504.20937). Confidence: Medium.
- ParaVis: a library for visualizing parallel programs (pthreads/OpenMP/CUDA) for teaching. [Swarthmore PDF](https://www.cs.swarthmore.edu/~kwebb/papers/ParaVis.pdf). Confidence: Medium.
- Klein (TU Wien 2015) thesis: interactive visual exploration of GPU kernels, with case studies on branch divergence, bank conflicts and reduction variants. [TU Wien](https://www.cg.tuwien.ac.at/research/publications/2015/Klein_Tobias_2015TIV/). Confidence: High (as a research reference).
- Stanford CS149 (Parallel Computing) public lecture slides, including the "Why parallelism?" and "Programming models" lectures. [CS149 Fall 2021](https://gfxcourses.stanford.edu/cs149/fall21/lecture/whyparallelism/slide_56). Confidence: High.
- Udacity CS344 "Intro to Parallel Programming" (NVIDIA + Udacity, launched Feb 2013) is no longer offered ("This MOOC is no longer offered", NVIDIA forum 2018), and its code repo is archived. [NVIDIA forum](https://forums.developer.nvidia.com/t/is-udacity-cs344-intro-parallel-programming-unavailable-now/56837.md); [Tom's Hardware 2013](https://www.tomshardware.com/news/udacity-nvidia-cuda-gpu,18624.html). Confidence: High. Unofficial re-uploads may exist on YouTube (not verified).
- NVIDIA's training page lists university courses and the "CUDAcasts" YouTube playlist. [NVIDIA CUDA Training](https://developer.nvidia.com/cuda-training). Confidence: High.
- Free image: **Amdahl's law plot**, CC BY-SA 3.0, author Daniels220 (English Wikipedia). A log-scale speedup vs processor count plot. With 95% parallel code the speedup caps at 20x. https://commons.wikimedia.org/wiki/File:AmdahlsLaw.svg. Confidence: High (Commons API metadata).

### Inferences
- Low-tech live demo (no software, from the analogies above): give each student a card with a number and do a tree reduction aloud. Pairs add, then pairs of pairs, and so on. Time it against one volunteer summing all the cards, then count the log2(N) rounds. This shows reduction and the "half the threads go idle each step" effect seen in the CUDA Algorithm Lab.
- Amdahl hook for astronomers: if 5% of a pipeline is serial (reading FITS files, say), even infinite GPUs give at most 20x (from the Commons plot).

### Gaps
- I did not find any course materials titled "CUDA by Practice" from NVIDIA. That name may be confused with the book *CUDA by Example* (Sanders & Kandrot) or with NVIDIA Deep Learning Institute (DLI) teaching kits, which I did not verify.
- I did not find a dedicated, well-known, free interactive Amdahl's law calculator that I could verify. The Commons plot is the safe choice.

## 4. Pop culture and computer-graphics milestones

### Takeaway
A strong storyline: Jurassic Park (1993, SGI workstations) and Toy Story (1995, a CPU render farm of ~117 Sun machines, 800,000 machine-hours) were rendered on CPUs. Avatar (2009) needed a 40,000-processor farm that ranked on the Top500. Gamers' demands (Quake, Crysis) drove consumer GPUs, real-time ray tracing reached games in 2018 (RTX), and today even Pixar's RenderMan has a hybrid CPU+GPU renderer (XPU) used for Toy Story 5 footage.

### Cited Findings
- **Jurassic Park (1993):** ILM created the fully CG dinosaurs on Silicon Graphics workstations (SGI press release, 1993). SGI supplied nearly $1 million in graphics workstations and support. Confidence: High. [SGI press release archive](https://archive.irixnet.org/sgistuff/funstuff/hollywood/jpark.html); [SIGGRAPH History Archive](https://history.siggraph.org/?p=88547)
  - Screen-time conflict: about 6 minutes of CGI vs 9 minutes of animatronics in one account, and "about four minutes" of computer dinosaurs in another ([Business Insider](https://www.businessinsider.in/how-4-minutes-of-cgi-dinosaurs-in-jurassic-park-took-a-year-to-make/articleshow/45289113.cms)). Use "only a few minutes of CGI". Confidence: Medium.
  - Myth to flag: most dinosaur shots were Stan Winston's practical animatronics, not CGI. [Smithsonian](https://www.smithsonianmag.com/innovation/how-jurassic-park-made-history-25-years-ago-propelling-computer-generated-animation-forward-180969285/). Confidence: High.
  - Fabien Sanglard has a deep-dive on the actual computers used. [fabiensanglard.net](https://fabiensanglard.net/jurrasic_park_computers/). Confidence: High as a resource.
- **Toy Story (1995):** "The film required 800,000 machine hours and 114,240 frames of animation in total". The Sun Microsystems "Render Farm" ran around the clock. Pixar could render "less than 30 seconds of the film per day". RenderMan was used for shading. 27 animators. Confidence: High. [Wikipedia: Toy Story](https://en.wikipedia.org/wiki/Toy_Story)
  - 117 SPARCstation 20 workstations (87 with 2 CPUs and 30 with 4 CPUs at 100 MHz hyperSPARC, plus a SPARCserver 1000). Confidence: Medium. This is Wikipedia-derived; Sun's 1995 release said "more than 100" SPARCstation 20s. [Wikipedia: SPARCstation 20](https://en.wikipedia.org/wiki/SPARCstation_20); [animatedviews](https://am.animatedviews.com/ToyStory.html); [computable.nl](https://www.computable.nl/?p=216165)
  - Per-frame time: "from 45 minutes to 30 hours", depending on complexity. Confidence: Medium (secondary sources). [TechRadar](https://techradar.com/news/25-years-of-magic-a-look-at-how-the-vfx-industry-has-evolved-since-toy-story-debuted)
  - Arithmetic: 800,000 machine-hours / 114,240 frames = **about 7.0 machine-hours per frame on average**, which fits the 45 min to 30 h range.
- **Avatar (2009), Weta Digital:** 34 racks of 32 machines each, about 40,000 processors and 104 TB of RAM, in HP servers. The farm occupied Top500 positions 193-197, and data flowed at 7-8 GB/s in the final month. Confidence: High for 40,000 and Top500. [Data Center Knowledge](https://www.datacenterknowledge.com/energy-power-supply/the-data-crunching-powerhouse-behind-avatar-)
  - Conflicts: HP/Computerworld gives 4,352 servers and 34,816 cores ([Computerworld](https://www.computerworld.com/article/1665342/how-do-they-do-it-avatar-s-special-effects.html)). Storage is "over 1 petabyte" via BBC ([TheNextWeb](https://thenextweb.com/news/avatar-takes-1-petabyte-storage-space-equivalent-32-year-long-mp3)) vs 3 PB in one German article. Use "~35,000-40,000 cores, more than 1 PB".
- **Modern film rendering on GPUs:** Pixar's RenderMan XPU is "a hybrid CPU + GPU renderer". Pixar showed "the opening 72 seconds of Toy Story 5, rendered entirely in XPU!" at SIGGRAPH 2025 (Vancouver; post dated 14 Aug 2025). Confidence: High (Pixar's own claim). [RenderMan Art & Science Fair 2025](https://renderman.pixar.com/news/renderman-art-and-science-fair-2025); RenderMan 27 introduces XPU as a final-frame renderer for feature animation and VFX ([RenderMan 27 release](https://renderman.pixar.com/news/pixar-animation-studios-releases-renderman-27)); technical paper [RenderMan XPU (Pixar)](https://graphics.pixar.com/library/RenderManXPU).
  - Nice bookend: Toy Story (1995) took 800,000 CPU machine-hours, and Toy Story 5 has footage rendered on hybrid CPU+GPU.
- **Crysis (2007) and "But can it run Crysis?":** Crytek's 2007 shooter became shorthand for a hardware-crushing game. The meme's first appearance is disputed: Dictionary.com says Twitter in summer 2008, Know Your Meme cites a 2009 bit-tech article, and PC Gamer frames it as ~10 years old in 2017. Confidence: High that the meme exists; Low on its origin date. [PC Gamer](https://www.pcgamer.com/but-can-it-run-crysis10-years-of-a-pc-gaming-meme); [Know Your Meme](https://knowyourmeme.com/memes/but-can-it-run-crysis); [Dictionary.com](https://www.dictionary.com/e/?p=109522)
- **Real-time ray tracing in games (2018):** NVIDIA unveiled the GeForce RTX 20 series (Turing) at Gamescom, Cologne, on 20 Aug 2018. It billed the series as "10 years in the making" and claimed up to 10 billion rays/s, 25x over Pascal without RT acceleration. Battlefield V was the showcase. RTX 2080 at $699 ($799 Founders Edition), on sale from 20 Sep 2018. Confidence: High (NVIDIA claims). [NVIDIA Newsroom](https://nvidianews.nvidia.com/news/10-years-in-the-making-nvidia-brings-real-time-ray-tracing-to-gamers-with-geforce-rtx); [AnandTech](https://www.anandtech.com/show/13249)
- Free image: **Utah teapot**, CC BY-SA 3.0, author Dhatfield. The iconic early 3D model created by Martin Newell, modified in 1975 by Jim Blinn. https://commons.wikimedia.org/wiki/File:Utah_teapot_simple_2.png. Confidence: High (Commons API). Fun fact for slides: the teapot appears as an Easter egg in Toy Story (not verified here, so check before using).

### Inferences
- Narrative arc for the slide sequence: "Movies taught us patience (hours per frame), games taught us impatience (60 frames per second), and the hardware built for games is now what astronomers use for N-body, imaging and ML."
- Quake was not covered by my searches. If you mention it, keep it general ("3D games of the mid-1990s like Quake helped create the 3D accelerator market") and do not cite numbers.

### Gaps
- Quake (1996) and the 3dfx Voodoo/GLQuake link: not researched, so no verified facts.
- Images from Toy Story, Jurassic Park, Avatar and Crysis are copyrighted. No free images exist on Commons for the films themselves. Use the Utah teapot or a Cray-1 photo instead.
- I did not find an official Computer History Museum page for the Toy Story render farm.
- I found no source confirming that any whole feature film was rendered entirely on GPUs (Elemental, Inside Out 2 and Elio were all unconfirmed).

## 5. Fun "scale" comparisons (verified numbers, explicit arithmetic)

### Takeaway
One RTX 4090 (~82.6 TFLOPS FP32 peak) equals the peak of about **516,000 Cray-1s**. To match **one second** of its work, all 8.3 billion people on Earth would each have to do one calculation per second for about **2 h 46 min**. A single person would need about **2.6 million years**.

### Cited Findings
- RTX 4090: 16,384 CUDA cores, 2.52 GHz boost clock, 24 GB memory. NVIDIA rounds to 83 TFLOPS; spec tables give 82.6 TFLOPS FP32 peak (non-tensor). 450 W, ~1,008 GB/s memory bandwidth. Confidence: High. [NVIDIA RTX 4090 page](https://www.nvidia.com/en-us/geforce/graphics-cards/40-series/rtx-4090.html); [Tom's Hardware review](https://tomshardware.com/reviews/nvidia-geforce-rtx-4090-review)
- Cray-1: 80 MHz, theoretical peak 160 MFLOPS. First installed at Los Alamos in 1976 and considered the world's fastest computer 1976-1982. Confidence: High. [Computer History Museum](https://www.computerhistory.org/revolution/supercomputers/10/7/16?position=0); [Wikipedia: Cray-1](https://en.wikipedia.org/wiki/Cray-1); [HPE Cray history](https://www.hpe.com/ae/en/about/history/cray.html)
- World population: "approximately 8.3 billion" (2026). The UN estimated it exceeded 8 billion on 15 Nov 2022. Confidence: High. [Wikipedia: World population](https://en.wikipedia.org/wiki/World_population)
- Free image: **Cray-1 at the Deutsches Museum**, CC BY 2.5, author Clemens PFEIFFER. https://commons.wikimedia.org/wiki/File:Cray-1-deutsches-museum.jpg. Confidence: High (Commons API). Alternatives exist on Commons, e.g. "Cray-1 (1976) - Computer History Museum (... by Carlo Nardone).jpg". Check the license on each file page.

### Arithmetic (show on slide)
- RTX 4090 peak check: 16,384 cores × 2 FLOP/cycle (fused multiply-add) × 2.52 × 10^9 cycles/s = **8.26 × 10^13 FLOP/s ≈ 82.6 TFLOPS**. This matches the spec table.
- Versus Cray-1: 8.26 × 10^13 / 1.6 × 10^8 = **≈ 516,000 Cray-1s**.
- Versus humanity: if 8.3 × 10^9 people each do 1 operation/s, humanity does 8.3 × 10^9 ops/s. Then 8.26 × 10^13 / 8.3 × 10^9 ≈ **9,950 s ≈ 2 h 46 min** to match **one second** of the GPU.
- Versus one person: 8.26 × 10^13 s / (3.156 × 10^7 s/year) ≈ **2.6 million years** for a single person at 1 op/s to match one GPU-second (longer than *Homo sapiens* has existed, about 300,000 years; that figure is not verified here, so drop it or check it).
- Toy Story average (from section 4): 800,000 machine-hours / 114,240 frames ≈ **7 machine-hours per frame**.

### Inferences
- Caveats to say aloud: these are **peak** FP32 numbers. Real codes reach a fraction of peak, often limited by memory bandwidth (1 TB/s here). The Cray-1's 160 MFLOPS was 64-bit, while the 4090 figure is 32-bit; its FP64 rate is much lower. So the "516,000 Cray-1s" figure compares different precisions. Say "about half a million Cray-1s (in single precision)" to be honest.
- An astronomy-flavored alternative: "one GPU-second ≈ 82 trillion additions, about 200 for every star in the Milky Way" requires a star count (100-400 billion), which I did not verify. Treat it as optional.

### Gaps
- RTX 4090 FP64 throughput was not verified, so I cannot quote the exact FP64-vs-Cray-1 ratio.
- I did not verify newer GPUs (e.g., RTX 50-series, H100/B200) here. If you use them, look up the spec-sheet numbers first.

# Floating-point arithmetic: history, famous stories and images (for the FP64/FP32/FP16 GPU class)

Confidence legend: **HIGH** = primary source or several reliable sources agree; **MED** = one reliable secondary source, or a small detail not checked against the primary; **LOW** = folklore or unverified, so do not put it on a slide as fact.
Numbers marked "(computed)" were checked by the researcher in Python 3 / NumPy (IEEE 754 doubles and float32) on 2026-11-23.

## IEEE 754 (1985), William Kahan, the chaos before it, and the 2008/2019 revisions

### Takeaway
Before 1985 every manufacturer did arithmetic its own way. On some machines x − y could be 0 even when x ≠ y, and multiplying by 1.0 could chop off bits. Intel's 8087 project (from 1976) and William Kahan's K-C-S draft became IEEE 754-1985. Kahan won the 1989 Turing Award. The 2008 revision added fused multiply-add (FMA), the operation that makes GPU and CPU results differ in the last bit today.

### Cited Findings
- **Kahan basics.** Born 5 June 1933 in Toronto, Canada. BSc, MSc and PhD in mathematics from the University of Toronto (1954/56/58). Emeritus professor at UC Berkeley. Called "The Father of Floating Point". Primary architect of IEEE 754-1985 and of IEEE 854, and contributed to IEEE 754-2008. **HIGH** — [Wikipedia: William Kahan](https://en.wikipedia.org/wiki/William_Kahan)
  - Slide: *"William Kahan (Toronto, 1933): o 'pai do ponto flutuante'."*
- **Turing Award 1989**, cited "for his fundamental contributions to numerical analysis". **HIGH** — [Wikipedia: William Kahan](https://en.wikipedia.org/wiki/William_Kahan). The official ACM page (https://amturing.acm.org/award_winners/kahan_1023746.cfm) returned 403 to the fetcher, so it was not read directly.
  - Slide: *"Prêmio Turing 1989, o 'Nobel da computação', por análise numérica."*
- **Other Kahan trivia.** He wrote "paranoia", a 1980s program that hunts for floating-point bugs. He coined the "Table-maker's dilemma". He helped HP improve the accuracy of the transcendental functions on the original HP-35 calculator. He developed Kahan (compensated) summation. **HIGH** — [Wikipedia: William Kahan](https://en.wikipedia.org/wiki/William_Kahan)
- **The chaos before the standard (Kahan's own words, 1998 interview).** "Most computers could get zero from X - Y although X and Y were different". Some numbers acted as nonzero in comparisons and addition but as zero in multiplication and division. "multiplying a number by 1.0 could lop off its last four bits". Programmers inserted tricks like `X = (X + X) - X` to defend their code. Crays had no practical way to detect underflow, and VAXes flushed underflow to zero. **HIGH** (primary, Kahan himself) — [Severance, "An Interview with the Old Man of Floating-Point" (1998), on Kahan's Berkeley site](https://people.eecs.berkeley.edu/~wkahan/ieee754status/754story.html)
  - Slide: *"Antes de 1985: em alguns computadores, x − y = 0 mesmo com x ≠ y, e 1.0 × x perdia bits."*
- **More chaos.** IBM used hexadecimal (base-16) floating point. CDC and Cray used ones' complement, which has both +0 and −0. Divide-by-zero behaved differently on every machine, and moving data or programs between systems was hard. **HIGH** — [Wikipedia: IEEE 754](https://en.wikipedia.org/wiki/IEEE_754)
- **Intel 8087 origin.** In 1976 Intel began designing a floating-point coprocessor for the 8086/8088. John Palmer persuaded Intel it needed a real arithmetic standard and recruited Kahan. Kahan's quotes: "Intel had decided they wanted really good arithmetic" and "We wanted to put ALL of it on one chip but we had only 40,000 transistors." **HIGH** — [Kahan interview](https://people.eecs.berkeley.edu/~wkahan/ieee754status/754story.html)
  - Slide: *"Intel 8087 (1980): toda a aritmética IEEE em ~40 mil transistores. Uma GPU moderna tem dezenas de bilhões."* (The 1980 date and the GPU transistor count are general knowledge, not from this source. **MED**)
- **The K-C-S draft and the fight with DEC.** Kahan, his student Jerome Coonen and visiting professor Harold Stone wrote the "K-C-S" draft. The IEEE p754 committee started meeting in 1977. DEC (Mary Payne) pushed for VAX-style flush-to-zero against K-C-S's *gradual underflow* (subnormal numbers). DEC hired G.W. (Pete) Stewart to assess gradual underflow, and in 1981 he reported that it "was the right thing to do". Kahan wrote that the standard "had become a de facto standard, the best kind" a year before its formal adoption. **HIGH** — [Kahan interview](https://people.eecs.berkeley.edu/~wkahan/ieee754status/754story.html)
  - Quotable (under 15 words): *"IEEE 754 is one -- where sleaze did not triumph."* — Kahan, same interview.
- **IEEE 754-1985** covered only binary floating point. **IEEE 754-2008** (August 2008, after a seven-year revision) replaced 754-1985 and 854-1987 and added binary128, decimal64 and decimal128. **IEEE 754-2019** (July 2019) was "a minor revision": clarifications, new recommended operations such as augmentedAddition, and new minimum/maximum operations replacing minNum/maxNum (removed because they are not associative). **HIGH** — [Wikipedia: IEEE 754](https://en.wikipedia.org/wiki/IEEE_754)
- **FMA added in 2008.** NVIDIA's own document says: "the IEEE 754 standard was revised to include the fused multiply-add operation". The FMA "computes rn(X × Y + Z) with only one rounding step". NVIDIA GPUs have had hardware FMA since compute capability 2.0 (Fermi). **HIGH** — [NVIDIA, "Floating Point and IEEE 754 Compliance for NVIDIA GPUs"](https://docs.nvidia.com/cuda/floating-point/index.html)
  - Slide: *"2008: o padrão ganha o FMA (a×b+c com um único arredondamento). As GPUs o usam por padrão."*

### Inferences
- Story arc for the slides: the 1970s "Babel" of formats, then Intel plus Kahan, then IEEE 754-1985, then FMA in 2008. The 2008 change is why the class's CPU-vs-GPU last-bit difference exists at all.
- Many sources say the 2008 revision also added binary16 (half precision, the FP16 the class uses) as an interchange format. The Wikipedia text fetched here did not state the date. **MED**

### Gaps
- The official ACM Turing Award page could not be fetched (HTTP 403), so the citation wording comes from Wikipedia.
- No primary source was found for the year of the 8087's release (1980 is common knowledge).

## Famous failures: Patriot, Ariane 5, Pentium FDIV, Vancouver Stock Exchange, USS Yorktown

### Takeaway
All five stories are real, but popular retellings simplify them. Only the Patriot (0.1 in binary) and the Pentium (division hardware) are true "floating-point arithmetic" errors. Ariane 5 failed on a float-to-integer conversion. Vancouver was decimal truncation. Yorktown was a divide-by-zero in a database program. For an honest class, label each one accordingly.

### Cited Findings

#### Patriot missile, Dhahran (25 Feb 1991)
- A Scud hit a US Army barracks in Dhahran, Saudi Arabia, and killed **28 US soldiers**. The Patriot battery's clock counted **tenths of a second** as an integer and converted to seconds by multiplying by 0.1 held in a **24-bit** register. The base-2 expansion of 0.1 never ends, so the stored value was 0.1 × (1 − 2⁻²⁰). After **100 hours** of operation the time error was about **0.3433 s**, and a Scud travels "more than half a kilometer" in that time. **HIGH** — [R. Skeel, "Roundoff Error and the Patriot Missile", SIAM News 25(4), July 1992](https://w3.ual.es/~plopez/docencia/itis/patriot.htm) (PDF mirror: [UMN](https://www-users.cse.umn.edu/~arnold/disasters/Patriot-dharan-skeel-siam.pdf)); official report: [GAO/IMTEC-92-26, "Patriot Missile Defense: Software Problem Led to System Failure at Dhahran, Saudi Arabia" (Feb 1992)](https://www.gao.gov/products/imtec-92-26)
  - (computed) 0.1 chopped to 23 fractional bits = 0.099999904632…, an error of 9.54×10⁻⁸ s per tick. 3.6 million ticks in 100 h gives **0.34332 s**. This matches the GAO/Skeel figure exactly.
  - Slide: *"0,1 não cabe em binário. Depois de 100 h ligado, o relógio do Patriot estava 0,34 s atrasado. 28 mortos."*
- **Disputed or simplified detail (flag it).** Skeel argues that a constant clock error alone would not matter, because tracking uses the *difference* between two times. The real bug was that a more accurate conversion routine, added when the 20-year-old assembly code was adapted for fast ballistic missiles, was **not called everywhere**. As a result, a truncated time was subtracted from an accurate one. **HIGH** — [Skeel, SIAM News 1992](https://w3.ual.es/~plopez/docencia/itis/patriot.htm)
  - Slide (nice twist for GPU students): *"O bug real: duas versões da mesma conversão misturadas no código. Inconsistência mata mais que imprecisão."*
- The date of 25 February 1991 is confirmed by secondary teaching pages. **HIGH** — [U. Toronto "Two disasters caused by computer arithmetic errors"](https://www.cs.toronto.edu/~krj/courses/2307/disasters/disasters.html)
- The widely quoted "range gate shifted **687 m**" and "software fix arrived in Dhahran the **next day** (26 Feb)" come from the GAO report's table and text. The GAO PDF online is a scanned image and could not be text-extracted, so these were **not verified**. **MED**. (Computed: 0.3433 s × ~1,676 m/s Scud speed ≈ 575 m. The 687 m GAO figure is the shift of the radar's predicted range gate, not simply speed × time, so do not "derive" it on a slide.)

#### Ariane 5 Flight 501 (4 June 1996)
- Maiden Ariane 5 flight, 4 June 1996, 12:34:06 UTC, from Kourou (French Guiana). It broke up about **37 s** after liftoff. Cause: in the inertial reference system (SRI), a **64-bit floating-point** value for horizontal bias (**BH**) was converted to a **16-bit signed integer** and overflowed. That raised an exception, and the SRI then sent diagnostic data that the flight computer read as flight data. The software was **reused from Ariane 4**, and its alignment function kept running about 40 s after liftoff, which served **no purpose** on Ariane 5. The inquiry board was chaired by **Jacques-Louis Lions**. The payload was the four **Cluster** ESA science satellites (magnetosphere physics), which is a nice hook for astronomy students. **HIGH** — [Wikipedia: Ariane flight V88](https://en.wikipedia.org/wiki/Ariane_flight_V88); primary: [ESA Inquiry Board report (Lions report)](https://esamultimedia.esa.int/docs/esa-x-1819eng.pdf). The UMN mirror of the report was unreachable (TLS error); the ESA PDF itself was not fetched.
  - Slide: *"Ariane 5 (1996): um número de 64 bits enfiado em 16 bits. 37 segundos de voo, foguete e 4 satélites científicos perdidos."*
- **Cost.** "More than US$370 million" per Wikipedia. Other popular accounts give $500 million or more. Treat any figure as an estimate. **MED** — [Wikipedia](https://en.wikipedia.org/wiki/Ariane_flight_V88)
- **Flag.** This was **not** a rounding error. It was a float-to-integer overflow in code nobody re-checked for Ariane 5's faster trajectory. Some web pages say "15-bit". The correct description is a 16-bit *signed* integer.

#### Pentium FDIV bug (1994)
- Discovered by **Thomas R. Nicely**, mathematics professor at Lynchburg College (Virginia), while enumerating primes, **twin primes**, and prime triplets and quadruplets. He noticed inconsistencies on 13 June 1994, ruled out other causes by 19 October, and reported to Intel on 24 October 1994. It reached the press on 7 November and CNN on 22 November. **HIGH** — [Wikipedia: Pentium FDIV bug](https://en.wikipedia.org/wiki/Pentium_FDIV_bug); Nicely's own pages: [faculty.lynchburg.edu/~nicely](https://faculty.lynchburg.edu/~nicely/#PENT), [archived FAQ](https://web.archive.org/web/20190618044444/http://www.trnicely.net/pentbug/pentbug.html)
  - The common detail that he was summing **reciprocals of twin primes** (Brun's constant) is consistent with Nicely's research and widely reported, but the fetched text said only "enumerating twin primes". **MED**
- **Cause.** The SRT division algorithm uses a lookup table, a PLA with 1,066 entries that should hold values from −2 to +2. **Five** entries that should have been +2 were zero. Classic test: 4195835 / 3145727 = 1.333820449… correct, but a flawed Pentium returned 1.333739068… (wrong from the 4th significant digit). **HIGH** — [Wikipedia: Pentium FDIV bug](https://en.wikipedia.org/wiki/Pentium_FDIV_bug); die-level analysis: [Ken Shirriff, "Intel's $475 million error" (2024)](https://www.righto.com/2024/12/this-die-photo-of-pentium-shows.html)
  - Slide: *"4195835 ÷ 3145727: o Pentium errava na 4ª casa. Cinco células vazias numa tabela de 1066."*
- **Intel's charge.** On 17 January 1995 Intel announced a **$475 million pretax charge** "to cover replacement and write-off of these microprocessors". **HIGH** — [Intel 1994 Annual Report](https://www.intel.com/content/www/us/en/history/history-1994-annual-report.html) (as quoted by Wikipedia)
- **"27,000 years" vs "24 days".** Intel estimated that an average spreadsheet user would hit the error once in about **27,000 years**. IBM's study of 12 Dec 1994 assumed heavier use and said **every 24 days**, and IBM halted shipments of Pentium PCs. Intel then offered no-questions-asked replacement. **HIGH** for the two figures; some sources attribute "27,000 years" to CEO Andy Grove personally (**MED**) — [IBM study text (righto.com mirror)](https://righto.com/files/IBM_study.txt); [Cleve Moler, MathWorks blog "The Pentium Papers"](https://blogs.mathworks.com/cleve/2016/09/05/the-pentium-papers-my-first-matlab-central-contribution/); [Willamette U. "The Pentium Problem"](https://people.willamette.edu/~mjaneba/pentprob.html)
  - Slide: *"Intel: 'um erro a cada 27 mil anos'. IBM: 'a cada 24 dias'. Custo: US$ 475 milhões."*
- **Joke flag.** The famous jokes (e.g. "At Intel, quality is job 0.999999998") are internet folklore of the period. No source was checked. **LOW**: present them as a joke of the era, not as a fact.

#### Vancouver Stock Exchange index (Jan 1982 – Nov 1983)
- A new index started at **1000.000** in January 1982 and was recalculated after every trade, **truncated** (not rounded) to three decimals each time. After about 22 months it read **524.811**. When it was recomputed correctly over the weekend of late November 1983, it became **1098.892**: the true market had gone *up* while the index showed it halved. **HIGH** for the numbers (consistently reported), **MED** for the exact correction weekend dates — [Wikipedia: Vancouver Stock Exchange](https://en.wikipedia.org/wiki/Vancouver_Stock_Exchange); also [Software Horror Picture Show, Saarland U.](https://depend.cs.uni-saarland.de/index.php?id=302)
  - Slide: *"Bolsa de Vancouver: truncar em vez de arredondar, milhares de vezes por dia. Índice 524 quando o certo era 1099."*
- **Flag.** This is a decimal truncation (rounding-mode) story, not a binary floating-point bug. It is great for showing that systematic bias accumulates, the same reason IEEE 754 defaults to round-to-nearest-even. The original press reports (Wall Street Journal and Toronto Star, Nov 1983) were not consulted directly.

#### USS Yorktown "Smart Ship" (21 Sept 1997)
- Off Cape Charles, Virginia, a crew member entered a **zero** into a data field of the Remote Data Base Manager. The program divided by zero and the failure cascaded over the ship's Windows NT 4.0 LAN, knocking out propulsion. Fleet officials said the cruiser was **dead in the water about 2 h 45 min** and **was not towed**. An engineer (Anthony DiGiorgio) claimed it was towed to Norfolk, which the Navy denied. Key quote: "Instead of one computer knocking off on the Yorktown, they all did." **HIGH** for the event, **disputed** for the towing — [Government Computer News, 13 Jul 1998 (now Route Fifty)](https://route-fifty.com/digital-government/1998/07/software-glitches-leave-navy-smart-ship-dead-in-the-water/290995); date: [Wikipedia: USS Yorktown (CG-48)](https://en.wikipedia.org/wiki/USS_Yorktown_(CG-48)); later Navy finding: [GCN Nov 1998 "Navy: Calibration flaw crashed Yorktown LAN"](https://www.route-fifty.com/digital-government/1998/11/navy-calibration-flaw-crashed-yorktown-lan/291783/)
  - Slide: *"USS Yorktown (1997): um zero digitado, uma divisão por zero, um cruzador parado no mar por ~3 h."*
- **Flag.** This is not really floating point. In IEEE 754, 1/0 = +Inf, not a crash, and that is a nice contrast to make: the standard was designed so that exceptions do not stop the program. Duration is reported as "2 h 45 min" by the Navy and "nearly 3 h" elsewhere. Do not say "towed".

### Inferences
- A suggested order for a 2-hour class: Patriot (0.1 in binary, directly relevant to FP32's ~7 digits), then Vancouver (rounding bias), then Pentium (hardware bug, a mathematician finds it), then Ariane (conversion), then Yorktown (division by zero vs IEEE's Inf/NaN).
- The Patriot twist (inconsistent conversions) maps well onto CPU-vs-GPU differences: the same formula computed two slightly different ways gives different answers.

### Gaps
- The GAO report PDF is a scanned image. The 687 m range-gate figure and the 26 Feb 1991 software-fix date could not be verified from the primary text.
- The ESA Lions report PDF was not read directly. The facts come from Wikipedia, which cites it.
- The Intel jokes are unverified.

## Precision going down in AI (FP16, bfloat16, TF32, FP8, FP4) vs FP64 in science

### Takeaway
Neural networks care far more about the exponent (range) than the mantissa (digits). So AI moved from FP32 to FP16, bfloat16 and TF32, then FP8 (2022) and FP4 (Blackwell, 2024). Each step down roughly doubles throughput and halves memory. Science still needs FP64. Consumer GPUs run FP64 at only 1/64 of the FP32 rate, and NVIDIA's newest chips (Rubin, 2026) have *less* hardware FP64 than the H100 and lean on software emulation, which is a live controversy in HPC.

### Cited Findings
- **bfloat16** ("Brain Floating Point") was created at **Google Brain**: 1 sign bit, **8 exponent** bits and **7 mantissa** bits. That gives the same range as FP32 but only about 2–3 decimal digits. It is used in Cloud TPU v2/v3 matrix units, which multiply in bfloat16 and accumulate in FP32. Quotes: "neural networks are far more sensitive to the size of the exponent than that of the mantissa"; "it isn't essential to compute, say, the 18th digit of each number". IEEE FP16 was "not designed with deep learning applications in mind". **HIGH** — [Google Cloud blog, "BFloat16: The secret to high performance on Cloud TPUs" (2019)](https://cloud.google.com/blog/products/ai-machine-learning/bfloat16-the-secret-to-high-performance-on-cloud-tpus)
  - Slide: *"bfloat16 (Google Brain): o alcance do FP32 com só ~3 dígitos. Para a IA, o expoente importa mais que a mantissa."*
- **TF32** (TensorFloat-32) was introduced with **Ampere** (A100, 2020) Tensor Cores, alongside BF16. **MED** (the fetched NVIDIA blog only listed it as an Ampere capability; the bit layout of 1+8+10 = 19 bits is common knowledge, not verified here) — [NVIDIA technical blog, Blackwell Ultra](https://developer.nvidia.com/blog/inside-nvidia-blackwell-ultra-the-chip-powering-the-ai-factory-era)
- **FP8.** "FP8 Formats for Deep Learning", Micikevicius et al., arXiv **12 Sept 2022**. Two encodings: **E4M3** (4 exponent and 3 mantissa bits, max about ±448, used in forward passes) and **E5M2** (5+2, max ±57,344, used for gradients). It "effectively match[es] the result quality achieved by 16-bit training", tested up to 175B-parameter language models. It shipped in Hopper (H100) via the Transformer Engine. **HIGH** — [arXiv:2209.05433](https://arxiv.org/abs/2209.05433); ranges: [NVIDIA NVFP4 blog](https://developer.nvidia.com/blog/introducing-nvfp4-for-efficient-and-accurate-low-precision-inference). The joint NVIDIA/Arm/Intel authorship is widely reported but was not shown on the arXiv abstract page (**MED**).
  - Slide: *"2022: NVIDIA, Arm e Intel propõem FP8, 8 bits que treinam redes de 175 bilhões de parâmetros."*
- **FP4 / NVFP4 (Blackwell).** A 4-bit value (E2M1) with a shared FP8 (E4M3) scale per small block, plus a per-tensor FP32 scale. Memory footprint is about 3.5× smaller than FP16 and about 1.8× smaller than FP8. Blackwell delivers 10 PFLOPS of NVFP4, and Blackwell Ultra 15 PFLOPS. **HIGH** for the format and figures (NVIDIA's own claims; the E2M1 layout is common knowledge, not fetched) — [NVIDIA, "Introducing NVFP4…"](https://developer.nvidia.com/blog/introducing-nvfp4-for-efficient-and-accurate-low-precision-inference); [Blackwell Ultra blog](https://developer.nvidia.com/blog/inside-nvidia-blackwell-ultra-the-chip-powering-the-ai-factory-era)
  - Slide: *"FP4 tem só 16 valores possíveis, e mesmo assim roda IA."* (computed fact: 4 bits give 2⁴ = 16 bit patterns)
- **FP64 debate.** NVIDIA's **Rubin** (unveiled at CES, Jan 2026) has about **33 TFLOPS** of hardware FP64, about 1 TFLOPS *less* than the four-year-old H100. With software emulation (the Ozaki scheme, which splits FP64 matrix products into INT8 operations; revived by Tokyo researchers in 2024) it reaches up to 200 TFLOPS of FP64 matrix throughput. Dense FP4 is about 35 PFLOPS, more than 1,000× the FP64 rate. AMD's Nicholas Malaya says emulation is "not quite ready for prime time", is not fully IEEE-compliant, uses about 2× the memory, and does not help the 60–70% of HPC codes that rely on vector FMA rather than matrix multiplication. **HIGH** (reported, with on-record quotes) — [The Register, 18 Jan 2026](https://www.theregister.com/2026/01/18/nvidia_fp64_emulation/); see also [TechPowerUp, Dec 2025: "NVIDIA reaffirms support for FP64"](https://www.techpowerup.com/343989/nvidia-reaffirms-support-for-fp64-next-gen-gpu-to-bring-hpc-improvements)
  - Slide: *"2026: a GPU mais nova da NVIDIA faz FP4 mil vezes mais rápido que FP64. A ciência reclama."*
- **Consumer GPUs: FP64 at 1:64.** RTX 4090: about 82.6 TFLOPS FP32 vs about 1.29 TFLOPS FP64. **MED** (third-party spec aggregators and NVIDIA developer-forum posts, not an NVIDIA datasheet) — [NVIDIA dev forum](https://forums.developer.nvidia.com/t/weekend-project-fp64-emulation-on-consumer-grade-gpus/291205); [Puget Systems RTX 4090 HPC tests](https://www.pugetsystems.com/labs/hpc/nvidia-rtx4090-ml-ai-and-scientific-computing-performance-preliminary-2382/). The authoritative per-architecture throughput table is in the CUDA C++ Programming Guide ("Arithmetic Instructions"), which was not extracted here.
  - Slide: *"Na GeForce, o FP64 é 64× mais lento que o FP32. Na nossa GPU de aula, 16×."* (The class's own 16× measurement is the instructor's.)
- **Machine epsilon (computed, NumPy).** float64 = 2.2×10⁻¹⁶ (~16 digits). float32 = 1.19×10⁻⁷ (~7 digits). float16 = 9.77×10⁻⁴ (~3 digits). Also, float16 has a maximum value of **65504**.

### Inferences
- FP32's ~7 significant digits explains why the class's Monte Carlo π stops improving at about 6 decimals. Once the running sum or count is around 10⁷, adding 1 is lost: in float32, 16,777,216 + 1 = 16,777,216 (computed). In float16, 2048 + 1 = 2048 (computed).
- The AI-vs-science split: AI tolerates noise (and may even benefit from it as regularization, per Google). Physics simulations and long integrations (orbits, N-body) accumulate error, so they want FP64. This is a good discussion question for astronomy students.

### Gaps
- No official NVIDIA datasheet was fetched for the RTX 4090 1:64 ratio (the CUDA guide fetch returned only its landing page).
- The TF32 bit layout and the 2020 introduction date were not verified against an NVIDIA primary page.

## Floating-point reproducibility: non-associativity, parallel sums, Kahan summation, CPU vs GPU

### Takeaway
Floating-point addition is not associative, so (a+b)+c can differ from a+(b+c). A GPU reduction adds in a different order than a CPU loop, and the order can change with block size or thread scheduling, so results differ in the last bits. FMA (single rounding) adds another legitimate source of CPU/GPU difference. Kahan summation recovers most of the lost accuracy cheaply.

### Cited Findings
- **0.1 + 0.2 = 0.30000000000000004 ≠ 0.3** in IEEE double. (computed, Python 3) **HIGH**
  - Slide: *"0.1 + 0.2 == 0.3 → False."*
- **Non-associativity.** With a = 10²⁰, b = −10²⁰, c = 3.14: (a+b)+c = 3.14, but a+(b+c) = **0.0**. Also (10¹⁶ + 1) − 10¹⁶ = **0.0** in double. (computed) **HIGH**
  - Slide: *"(a+b)+c ≠ a+(b+c): mudar a ordem da soma muda a resposta. Uma GPU soma em outra ordem."*
- **Kahan summation demo (computed, NumPy float32).** Adding 0.1 one million times naively in float32 gives **100958.34** (about 1% wrong). Kahan compensated summation in the same float32 gives **100000.0**. **HIGH** (computed)
  - Slide: *"Somar 0,1 um milhão de vezes em FP32: 100958. Com o truque de Kahan: 100000."*
- **NVIDIA on reduction order.** A parallel dot product computes ((a1×b1)+(a2×b2)) + ((a3×b3)+(a4×b4)), so "results computed by an implementation of the serial algorithm may differ". "Changing the number of threads per block reorganizes the reduction". "minor details such as organization of parentheses or thread counts can affect the final result." **HIGH** — [NVIDIA, Floating Point and IEEE 754 Compliance for NVIDIA GPUs](https://docs.nvidia.com/cuda/floating-point/index.html)
- **NVIDIA on FMA vs CPU.** NVIDIA's example computes A×A + B. With separate rounding (as on a CPU using SSE without FMA) the result is **0**, while the GPU's FMA keeps the bits. NVIDIA's advice: "Use the fused multiply-add operator" and "Compare results carefully". Fast-math modes flush denormals to zero; the `-ftz`, `-prec-div` and `-prec-sqrt` nvcc flags control this. **HIGH** — [NVIDIA floating-point whitepaper](https://docs.nvidia.com/cuda/floating-point/index.html). The document's claim that no x86 CPUs had hardware FMA is outdated: it was written around 2011, and modern x86 has FMA3 since about 2013 (**MED**, general knowledge).
  - Slide: *"CPU e GPU discordam no último bit, e os dois estão 'certos': a GPU usa FMA (um arredondamento só)."*
- **Goldberg 1991.** "What Every Computer Scientist Should Know About Floating-Point Arithmetic", ACM Computing Surveys, 1991. This is a standard reference; the page itself was not fetched in this session. **MED**

### Inferences
- For the class demo, `nvcc -fmad=false` should make GPU results closer to the CPU. The flag name is from the CUDA docs and general knowledge; the fetched whitepaper only said FMA merging can be disabled "via a compiler flag". **MED**
- Run-to-run differences on a GPU usually come from atomics or non-deterministic reduction order, not from the hardware being "wrong". This is the key message for reproducibility.

### Gaps
- No single primary source was fetched for "atomicAdd makes GPU sums non-deterministic run to run". It is widely known (e.g., PyTorch's determinism docs) but was not verified here.
- Goldberg's paper was not fetched.

## Images (Wikimedia Commons, free licenses), verified via the Commons API on 2026-11-23

1. **William Kahan, 2008.** [File:William_Kahan_2008.jpg](https://commons.wikimedia.org/wiki/File:William_Kahan_2008.jpg). License **CC BY-SA 4.0** (also GFDL). Author **George Bergman**. "William Kahan at Berkeley, California in 2008". Credit line: "Foto: George Bergman, CC BY-SA 4.0, via Wikimedia Commons".
2. **Pentium with the FDIV bug (66 MHz, A80501).** [File:KL_Intel_Pentium_A80501.jpg](https://commons.wikimedia.org/wiki/File:KL_Intel_Pentium_A80501.jpg). License **CC BY-SA 3.0**. Author **Konstantin Lanzet**. The description explicitly says "with FDIV bug", which makes it the best choice. Alternative: [File:Cpu_Pentium100.jpg](https://commons.wikimedia.org/wiki/File:Cpu_Pentium100.jpg), CC BY-SA 4.0, Hundehalter (a later 100 MHz part, which may not be affected).
3. **Ariane 5, carrying the James Webb Space Telescope (great for astronomers).** [File:Ariane_5_with_James_Webb_Space_Telescope_Prelaunch._(NHQ202112230013).jpg](https://commons.wikimedia.org/wiki/File:Ariane_5_with_James_Webb_Space_Telescope_Prelaunch._(NHQ202112230013).jpg). **Public domain** (NASA). Author **Bill Ingalls** (NASA/Bill Ingalls). Rollout alternative: [File:Ariane_5_Rollout_with_James_Webb_Space_Telescope_(NHQ202112230023).jpg](https://commons.wikimedia.org/wiki/File:Ariane_5_Rollout_with_James_Webb_Space_Telescope_(NHQ202112230023).jpg) (PD, Bill Ingalls). Slide hook: *"O mesmo foguete que explodiu em 1996 lançou o JWST em 2021."*
4. **Patriot launcher.** [File:Patriot_launch_unit.jpg](https://commons.wikimedia.org/wiki/File:Patriot_launch_unit.jpg). Listed as **Public domain**, but the Commons metadata gives **no author or description**. Check the file page before use (probably a US DoD photo). **MED**

# Presentation Expansion Plan — SOC Simulation (16 → 20 slides)

**File audited:** `docs/07-presentation.pptx`
**Audit date:** 7 December 2026
**Auditor:** subagent audit (PPTX read with the project venv `python-pptx`; numbers cross-checked against `docs/04-experiment-results-summary.md` and `docs/05-completion-report.md`)
**Rule for this file:** this is a PLAN only. The PPTX itself was NOT edited.

---

## 1. Verified audit of the existing 16 slides

**File facts (verified by inspection):**

- Slide count: **16** (confirmed).
- Slide size: 16:9 (12192000 × 6858000 EMU).
- Layout: all slides use the **Blank** layout; content is text boxes / auto-shapes / tables / pictures.
- Pictures: slide 11 has 2 pictures, slide 12 has 1, slide 13 has 1 (experiment charts).
- **Transitions: NONE on any slide.** No `<p:transition>` element exists in any of the 16 slide XML parts, and there is **no per-object timing XML** (`<p:timing>`) anywhere. The deck is currently transition-free, which is safe but plain (see §6).
- Slide 8 contains a real 11-row × 3-column parameter table (not just text).
- Slides 9 and 16 contain **placeholder text** that is still unfinished (see §1.3).

### 1.1 Slide-by-slide audit

| # | Title (as on slide) | What it covers | Assessment |
|---|---|---|---|
| 1 | SOC Alert Handling and Resource Optimization — Using Discrete-Event Simulation • Python + SimPy + Streamlit | Title; author Youssef Osama, Level 2 CS & AI, Group D, 2026–2027; baseline 2 analysts / FIFO / 9 alerts/hour / 30 replications; synthetic-data warning | Good. Keep as new slide 1. |
| 2 | Why this matters | Motivation: random arrivals, FP workload, Critical SLA risk, 2.5× surge, staffing/queue order as testable decisions | Good. Covers master slide 2 (Background). Keep. |
| 3 | Problem & objectives | Problem statement + 6 numbered objectives (model, simulate, measure, compare staffing/policies, test surge/FP/correlation, cheapest feasible staffing) | Good content, but it **merges master slides 3 (Problem) and 4 (Objectives)** into one slide. Keep the content; split into two slides in the 20-slide version. |
| 4 | System overview | Workflow (sources → queue → analysts → completion/escalation); sources SIEM 40% / Firewall 25% / IDS/IPS 20% / EDR 15%; severity 8/22/35/35%; TP/FP verdict; lifecycle; "no alert silently discarded" | Good. Covers master slide 5 (Workflow). Keep. |
| 5 | Architecture — modular, not one file | 5 layers (Streamlit dashboard, experiments/optimisation, SimPy engine, Pandas event log, YAML config); module list | Good. Covers master slide 6 (Architecture). Keep. |
| 6 | Mathematical model — the key equations | Poisson arrivals, lognormal service (σ = 0.6, m = ln τ − σ²/2), utilisation ρ ≈ 0.75, Little's Law, SLA 15/60/240/480 min, cost formula | Good, but dense: it is the **only** maths slide and it compresses arrivals + service + queueing + SLA + cost into one slide. It does not give arrivals/service their own slide. Keep as the core maths slide; add a dedicated arrivals/service slide (new slide 8). |
| 7 | Simulation workflow — reproducible by design | 6 steps: Poisson generation with thinning + seed 1000+m, classification, correlation (10 min, +2 min/child), FIFO/Priority non-preemptive queue, lognormal service + 240-min drain, metrics from event log, 30 replications with 95% t-CI | Good. Covers master slide 11 (Simulation Implementation) in workflow form. Keep. |
| 8 | Baseline parameters — approved, synthetic | 11-row table: λ = 9/h, H = 8 h, 2 analysts / FIFO, lognormal σ = 0.6, severity 8/22/35/35%, FP service = ½ TP (12.5/9/6/3.5 min), surge 2.5× 120–180 min, correlation 10 min +2 min/child, SLA 15/60/240/480, cost $30/h + $200/violation | Good, verified table. Keep. Note: the FP row lists the **FP means** (12.5/9/6/3.5); the TP means (25/18/12/7) are not shown on the slide — the new arrivals/service slide should show both. |
| 9 | Scenario A — Baseline: 2 analysts, FIFO | KPI cards: waiting 8.07 min, Critical 7.78 min, utilisation 0.71, SLA 1.72%; bullets: Critical p95 18.56, response 18.14, throughput 8.77/h, queue length 1.16 / max 6.83, SLA violations 1.23/shift, pending 0, FP busy share 25.4%, realised service 10.08 min (theory 10.02) | Good, all numbers verified. **Contains an unfinished placeholder:** "Dashboard screenshot — insert live screenshot from localhost:8501 (Overview tab, FIFO, 2 analysts)". |
| 10 | Scenario B — Cyberattack surge | KPI cards: waiting 42.33, Critical 42.79, utilisation 0.85, SLA 14.32%; bullets: waiting ×5.2 vs baseline, Critical p95 79.55, max queue 17.33, SLA violations 12.43/shift, escalations 30.83; FIFO hits Critical as hard as any severity | Good, all numbers verified. Keep. |
| 11 | Scenarios C & E — staffing and arrival rate | C: 1 analyst 98.07 → 2: 8.07 → 3: 1.39 → 5: 0.01 min. E: 6/h 3.33 → 9/h 8.07 → 12/h 26.78 → 15/h 71.96 min. "Waiting grows non-linearly near ρ = 1." 2 chart pictures. | Good, all numbers verified. Keep (becomes part of master slide 15, Results). |
| 12 | Scenarios D & F — policy and false positives | D: Priority cuts Critical 7.78 → 2.42 min, SLA violations 1.23 → 0.17, overall waiting rises 8.07 → 11.15 min. F: FP scale 0.5 → 16.15 min; 1.0 → 8.07; 1.5 → 6.10 min; mean service 11.53 vs 8.96 min. 1 chart picture. | Good, all numbers verified. Keep. |
| 13 | Scenarios G & H — correlation and optimisation | G: correlation on — queue waiting 7.03 vs 8.07, response 27.28 vs 18.14, ratio 0.90. H: cheapest feasible 2 analysts PRIORITY $513; 2 FIFO $727 also feasible; 1 analyst infeasible ($3,087 / $3,167). "Not a global optimum — only 10 configs tested." 1 chart picture. | Good, all numbers verified. Keep as results content; the optimisation part should also get its own slide (new slide 17). |
| 14 | Discussion — three trade-offs | Priority protects Critical at the cost of Low/overall waiting; cutting FPs does not cut waiting; correlation saves queue time but costs delay; cheapest feasible (2 Priority) is not the baseline (2 FIFO) | Good. Keep. |
| 15 | Limitations & future work | Synthetic parameters only; M/M/c validation wide band (5 replications); t-CI negative lower bound near zero (bootstrap supplement); escalation is a flag only; FP busy share for correlated groups uses root verdict. Future: shift scheduling, preemptive priority, real anonymised logs, Low-waiting penalty in cost model | Good, but it **merges master slides 18 (Limitations) and 20 (Future Work)**. Keep the content; split into two slides in the 20-slide version. |
| 16 | Conclusion & live demo | Baseline feasible (8.07 / 7.78 / 1.72%); cheapest feasible 2 PRIORITY $513; trade-offs measured not assumed; Windows commands; pytest 66 passed; `streamlit run dashboard/app.py` → localhost:8501 | Good. **Contains an unfinished placeholder:** "Dashboard screenshot — insert live screenshot from localhost:8501 (Overview tab, then Experiments & Optimization tab)". Also merges master slides 19 (Conclusion) and 20 (Future Work) content with the demo. |

### 1.2 What is missing vs the 20-slide master list

| Master slide | Status in current deck |
|---|---|
| 1 Title | ✅ Slide 1 |
| 2 Background | ✅ Slide 2 |
| 3 Problem | ⚠️ Merged into slide 3 (with Objectives) |
| 4 Objectives | ⚠️ Merged into slide 3 (with Problem) |
| 5 Workflow | ✅ Slide 4 |
| 6 Architecture | ✅ Slide 5 |
| 7 Mathematical Model | ✅ Slide 6 |
| 8 Arrival and Service Distributions | ❌ **Missing as a dedicated slide** — only one line on slide 6 and the parameter table on slide 8 |
| 9 Queueing Policies | ❌ **Missing as a dedicated slide** — FIFO/Priority is mentioned on slides 7 and 12, but there is no slide explaining FIFO vs non-preemptive priority, starvation, and tie-breaking |
| 10 Correlation and Escalation | ❌ **Missing as a dedicated slide** — mentioned on slides 4, 7, 13, but never explained as its own mechanism (root/child, 10-min window, +2 min/child, correlation delay vs queue waiting, escalation as flag only) |
| 11 Simulation Implementation | ✅ Slide 7 (workflow form) |
| 12 Dashboard | ❌ **Missing as a dedicated slide** — only two unfinished screenshot placeholders (slides 9 and 16) and one line on slide 5 |
| 13 Validation | ❌ **Missing as a dedicated slide** — validation is only one line on slide 6 ("Little's Law verified exactly") and one bullet on slide 15 (M/M/c wide band) |
| 14 Experimental Scenarios | ⚠️ Partial — there is no overview slide listing scenarios A–H with research questions; scenarios appear directly as results (slides 9–13) |
| 15 Results | ✅ Slides 9–13 (scenario results) |
| 16 Statistical Analysis | ❌ **Missing as a dedicated slide** — 30 replications / 95% t-CI is mentioned on slide 7, but no slide explains CIs, shows CI ranges, or explains the negative-lower-bound limitation |
| 17 Optimization | ⚠️ Partial — optimisation is half of slide 13; no dedicated slide showing all 10 configurations, feasibility table, or cost breakdown |
| 18 Limitations | ⚠️ Merged into slide 15 (with Future Work) |
| 19 Conclusion | ⚠️ Merged into slide 16 (with demo) |
| 20 Future Work | ⚠️ Merged into slide 15 (with Limitations) |

**Summary of gaps:** 6 slides are fully missing (8, 9, 10, 12, 13, 16 in the master list) and 4 more are merged pairs that the master list wants separate (3/4, 14, 17, 18/20). That accounts exactly for 16 → 20.

### 1.3 Number cross-check — discrepancies found

Every number on the slides was checked against `docs/04-experiment-results-summary.md` and `docs/05-completion-report.md`.

**No wrong numbers were found.** All slide figures match the verified summary:

- Slide 6: ρ ≈ 0.75 (theory, c = 2) — matches the model doc (§12, ρ = 0.75 for c = 2); realised utilisation 0.710 is a different quantity and is correctly shown separately on slide 9. Not an error, but a presenter must not confuse the two.
- Slide 8 table: FP means 12.5 / 9 / 6 / 3.5 min match `config/base.yaml` and the model doc (TP means 25 / 18 / 12 / 7 min); severity 8/22/35/35%, surge 2.5× 120–180 min, SLA 15/60/240/480, $30/h + $200/violation — all verified.
- Slide 9: 8.07 / 7.78 / 0.71 / 1.72%, p95 18.56, response 18.14, throughput 8.77/h, queue 1.16 / max 6.83, SLA violations 1.23, pending 0, FP busy share 25.4%, service 10.08 vs theory 10.02 — all verified.
- Slide 10: 42.33 / 42.79 / 0.85 (0.848 rounded) / 14.32%, ×5.2 (42.33 ÷ 8.07 = 5.24), p95 79.55, max queue 17.33, violations 12.43, escalations 30.83 — all verified.
- Slide 11: C 98.07 / 8.07 / 1.39 / 0.01; E 3.33 / 8.07 / 26.78 / 71.96 — all verified.
- Slide 12: D 7.78 → 2.42, 1.23 → 0.17, 8.07 → 11.15; F 16.15 / 8.07 / 6.10, mean service 11.53 vs 8.96 — all verified.
- Slide 13: G 7.03 vs 8.07, 27.28 vs 18.14, ratio 0.90; H $513 / $727 / $3,087 / $3,167 — all verified.
- Slide 16: 66 tests passed — verified (`pytest -q`: 66 passed).

**Flags (not number errors — unfinished or ambiguous items, do NOT silently fix):**

1. **Slide 9 placeholder:** "Dashboard screenshot — insert live screenshot from localhost:8501 (Overview tab, FIFO, 2 analysts)" — the screenshot was never inserted. Either insert a real screenshot when building the 20-slide deck, or delete the placeholder text.
2. **Slide 16 placeholder:** "Dashboard screenshot — insert live screenshot from localhost:8501 (Overview tab, then Experiments & Optimization tab)" — same issue.
3. **Slide 6 vs slide 9 — two different utilisation figures:** slide 6 says ρ ≈ 0.75 (theoretical utilisation), slide 9 says 0.71 (realised utilisation). Both are correct, but nothing on either slide labels which is which. When rebuilding, label slide 6 as "theory ρ ≈ 0.75" and slide 9 as "realised U = 0.710".
4. **Slide 8 FP row is ambiguous:** it shows only the FP means (12.5 / 9 / 6 / 3.5). A reader could mistake them for the TP means. When rebuilding, show TP and FP side by side (as in new slide 8, §3).
5. **Slide 15 limitation wording:** "M/M/c validation uses a wide band (5 replications)" — verified in the validation report (band 0.5–8.0 min around theory 3.33 min, 5 replications). Correct, keep.

---

## 2. Proposed 20-slide outline (old → new mapping)

Keep all existing good content; split the merged slides and insert the 6 new slides.

| New # | Title | Source | Action |
|---|---|---|---|
| 1 | Title | Old 1 | Keep as is |
| 2 | Background — why this matters | Old 2 | Keep as is |
| 3 | Problem statement | Old 3 (first half) | **Split** old 3: problem sentence + staffing/policy decision question here |
| 4 | Objectives | Old 3 (second half) | **Split** old 3: the 6 numbered objectives here |
| 5 | SOC system workflow | Old 4 | Keep as is |
| 6 | System architecture | Old 5 | Keep as is |
| 7 | Mathematical model — the key equations | Old 6 | Keep; add the label "theory ρ ≈ 0.75" (flag 3) |
| 8 | **Arrival and service distributions — NEW** | New | See §3.1 |
| 9 | **Queueing policies: FIFO vs severity priority — NEW** | New | See §3.2 |
| 10 | **Correlation and escalation — NEW** | New | See §3.3 |
| 11 | Simulation implementation — reproducible by design | Old 7 | Keep as is |
| 12 | **Dashboard — NEW** | New | See §3.4; also resolves the placeholders on old slides 9 and 16 |
| 13 | **Validation — NEW** | New | See §3.5 |
| 14 | Experimental scenarios A–H | New overview slide | One-line research question per scenario (A baseline, B surge, C staffing, D policy, E arrival rate, F false positives, G correlation, H optimisation); 30 replications, base seed 1000, paired seeds for D |
| 15 | Results — scenarios A–E (baseline, surge, staffing, policy, arrival rate) | Old 9, 10, 11, 12 (part) | Keep the four existing results slides as a block (or keep as separate slides 15a–15d if the 20-slide count allows — see note below) |
| 16 | **Statistical analysis — NEW** | New | See §3.6 |
| 17 | Optimisation — cheapest feasible configuration | Old 13 (H half) | **Split** old 13: G stays in results; H becomes its own slide with the 10-configuration feasibility table |
| 18 | Discussion — three trade-offs | Old 14 | Keep as is |
| 19 | Limitations | Old 15 (first half) | **Split** old 15: limitations here |
| 20 | Conclusion & future work | Old 16 + old 15 (second half) | **Split/merge:** conclusion + demo from old 16, future work bullets from old 15; keep the live-demo closing |

**Counting note:** the table above is 20 numbered items only if the four results slides (old 9–12) are counted as one block (item 15) in the outline. In the actual deck this means the results block will occupy 4 slides and the deck will in practice be **23 slides** if every item above is one slide — OR the builder must compress: keep results as 3 slides (A+B, C+E, D+F+G) and optimisation as its own slide, giving exactly 20. **Decision needed from the parent agent / Youssef:** either (a) accept 23 slides with the full results block, or (b) compress results to 3 slides to hit exactly 20. Recommended: (a) — the results are the core of the project and should not be compressed; a 23-slide deck with the master 20-slide structure is defensible. This plan drafts the 6 new slides so either option works.

---

## 3. Draft text for the 6 NEW slides

All numbers below come ONLY from `docs/04-experiment-results-summary.md` and `docs/03-validation-report.md` (via the completion report). No new numbers invented.

### 3.1 New slide 8 — Arrival and service distributions

**Title:** Arrival and service distributions

**Bullets:**

- **Arrivals are Poisson:** λ = 9 alerts/hour, gaps ~ Exponential(λ), mean gap 6.67 min.
- **Severity mix:** Critical 8% • High 22% • Medium 35% • Low 35% — drawn per alert.
- **Service is lognormal, σ = 0.6:** TP means 25 / 18 / 12 / 7 min (Critical / High / Medium / Low).
- **False positives are faster:** FP mean is exactly half the TP mean — 12.5 / 9 / 6 / 3.5 min; overall FP rate ≈ 48%.
- **Check:** realised mean service 10.08 min vs theory 10.02 min — the generator matches the model.

**Key number / takeaway:** Mean service 10.08 min realised vs 10.02 min theory — the distributions are implemented correctly.

### 3.2 New slide 9 — Queueing policies: FIFO vs severity priority

**Title:** Queueing policies — FIFO vs severity priority

**Bullets:**

- **FIFO:** first come, first served — simple and fair, but a Critical alert waits behind Low alerts.
- **Priority:** Critical first, then High, Medium, Low; FIFO tie-break inside the same severity.
- **Non-preemptive:** a Critical alert never interrupts an analyst already working — it waits for the next free analyst.
- **Measured trade-off:** Priority cuts Critical waiting 7.78 → 2.42 min, but overall waiting rises 8.07 → 11.15 min.
- **SLA effect:** Priority cuts SLA violations 1.23 → 0.17 per shift (paired seeds, 2 analysts).

**Key number / takeaway:** Critical waiting 2.42 min under Priority vs 7.78 min under FIFO — Priority protects Critical, it does not improve everything.

### 3.3 New slide 10 — Correlation and escalation

**Title:** Correlation and escalation

**Bullets:**

- **Correlation:** same source + same severity within a 10-minute window → one incident; first alert is the root, the rest are children.
- **Cost of grouping:** incident service = root service + 2 min per child; the group waits up to 10 min before entering the queue.
- **Measured trade-off:** queue waiting falls 8.07 → 7.03 min, but response time rises 18.14 → 27.28 min.
- **Escalation is a flag only:** Critical TP alerts, and any alert waiting over 60 min, are flagged — escalation never changes priority or interrupts work.
- **No alert is lost:** merged alerts are counted as children; pending alerts are reported as pending, never as completed.

**Key number / takeaway:** Correlation ratio 0.90 (≈10% of alerts merged) — queue time saved, 9 min of response time lost; a trade-off, not a free win.

### 3.4 New slide 12 — Dashboard

**Title:** Dashboard — the SOC monitoring interface

**Bullets:**

- **7 tabs:** Overview • System Configuration • Queue Performance • Severity Analysis • Surge Analysis • Correlation Analysis • Experiments & Optimization.
- **Interactive:** change arrival rate, analysts, policy, surge, correlation, FP rate, SLA thresholds and seed — then re-run live.
- **Real data only:** every chart comes from actual simulation runs; nothing is hardcoded.
- **Exports:** CSV download on the Overview and Experiments tabs.
- **Verified:** launched on localhost:8501, HTTP 200, no errors; ρ ≥ 1 warning shown when unstable.

**Key number / takeaway:** 7 tabs, 1 live engine — the dashboard is the same SimPy code as the experiments, not a separate demo.

### 3.5 New slide 13 — Validation

**Title:** Validation — do we trust the simulation?

**Bullets:**

- **66 automated tests pass** (`pytest -q`: 66 passed) — config, arrivals, severity, TP/FP, lognormal mean, FIFO/priority order, non-preemption, correlation, drain, SLA, optimisation.
- **Little's Law holds exactly:** Lq = λ·Wq verified to a relative difference < 1e-6 (queue integral uses the time-weighted formula, not a sample average).
- **Erlang-C check:** C(2, 1) = 1/3, error < 1e-9; M/M/c expected waiting 3.33 min, error < 1e-4.
- **Honest limit:** the M/M/c simulation-vs-theory check uses a wide band (0.5–8.0 min) and only 5 replications — a tighter check needs longer runs.
- **Verification ≠ validation:** tests prove the code runs as designed; the M/M/c comparison checks the engine against queueing theory.

**Key number / takeaway:** 66 tests passed, Little's Law < 1e-6, Erlang-C 1/3 — the engine is verified; the wide M/M/c band is stated as a limitation, not hidden.

### 3.6 New slide 16 — Statistical analysis

**Title:** Statistical analysis — 30 replications, not one run

**Bullets:**

- **Method:** 30 replications per scenario, base seed 1000, mean ± SD ± 95% t-CI (mean ± t₀.₉₇₅,₂₉ × SD/√30).
- **Baseline:** mean waiting 8.07 min, 95% CI [6.26, 9.87]; SLA rate 1.72%, CI [0.98%, 2.46%].
- **Paired seeds:** policy comparisons (Scenario D) use the same seeds, so the FIFO-vs-Priority difference is not seed noise.
- **Bootstrap supplement:** percentile bootstrap (2,000 resamples) is reported alongside the t-CI.
- **Known limit:** a symmetric t-CI can go negative for a near-zero metric — e.g. Critical waiting at 5 analysts, t-CI [−0.02, 0.06]; the bootstrap CI [0.00, 0.06] is the correct reading.

**Key number / takeaway:** Baseline waiting 8.07 min [6.26, 9.87] — one run would be a guess; 30 runs give a range we can defend.

---

## 4. Speaker notes in Egyptian Arabic — all 20 slides

Plain spoken Egyptian Arabic, 2–4 sentences each. These are notes for Youssef to say out loud, not slide text.

1. **Title:** "أهلاً بيكم، أنا يوسف أسامة، وده مشروعي عن محاكاة مركز عمليات الأمن السيبراني. الفكرة ببساطة إننا بنجرّب قرارات التوظيف والترتيب في المحاكاة قبل ما نطبّقها في الحقيقة. كل الأرقام اللي هتشوفوها افتراضية لأغراض الدراسة، مش بيانات حقيقية."
2. **Background:** "ليه الموضوع ده مهم؟ لأن التنبيهات بتيجي في أي وقت، وكتير منها إنذارات كاذبة بتضيّع وقت المحللين. لو تنبيه حرج اتأخر ورا تنبيهات بسيطة ممكن يفوّت الـ SLA بتاعه. والمحاكاة بتخلّينا نجرّب الحلول من غير ما نخاطر."
3. **Problem statement:** "المشكلة واضحة: عندنا عدد محدود من المحللين ولازم نختار عددهم وطريقة ترتيب التنبيهات. لو العدد قليل التنبيهات هتتأخر، ولو كتير هنضيّع فلوس. السؤال هو: إيه أرخص تشكيل يلتزم بالـ SLA؟"
4. **Objectives:** "أهداف المشروع ستة: نمذجة الوصول والخدمة بتوزيعات مبررة، ومحاكاة محللين بعدة سياسات، وقياس الانتظار والاستجابة والـ SLA، ومقارنة التوظيف من واحد لخمسة محللين، واختبار الهجمات والإنذارات الكاذبة والارتباط، وأخيراً إيجاد أرخص تشكيل ممكن."
5. **Workflow:** "دي دورة حياة التنبيه: بييجي من مصدر زي الـ SIEM أو الجدار الناري، بيتصنّف حسب الخطورة، وبيتحدد حقيقي ولا كاذب، وبعدين يستنى في الطابور لحد ما محلل يفحصه. مفيش تنبيه بيضيع: يا بيكمل يا بيتسجّل معلّق."
6. **Architecture:** "النظام متقسّم طبقات: الواجهة بـ Streamlit، والتجارب والتحسين، ومحرك المحاكاة بـ SimPy، وسجل الأحداث هو مصدر الحقيقة الوحيد لكل المقاييس. الإعدادات في ملفات YAML، فمفيش أرقام سحرية جوه الكود."
7. **Mathematical model:** "دي المعادلات الأساسية: الوصول بواسون، والخدمة لوغ-نورمال بسيجما 0.6، والاستخدام النظري حوالي 0.75 يعني النظام مستقر. وقانون ليتل بيربط طول الطابور بزمن الانتظار، ومعادلة التكلفة بتجمع المرتبات وغرامات الـ SLA."
8. **Arrival and service distributions:** "التنبيهات بتيجي بمعدل 9 في الساعة، والفجوة بينها أسّية بمتوسط 6.67 دقيقة. زمن الفحص لوغ-نورمال، والتنبيه الحقيقي الحرج بياخد 25 دقيقة والكاذب نصه 12.5 دقيقة. واتأكدنا إن المتوسط الفعلي 10.08 دقيقة قريب جداً من النظري 10.02."
9. **Queueing policies:** "عندنا سياستين: FIFO يعني اللي ييجي الأول يتخدم الأول، وسياسة الأولوية يعني الحرج الأول. المهم إن الأولوية مش بتقطع شغل المحلل، التنبيه الحرج بيستنى أول محلل يفضى. النتيجة: الحرج بيتحسّن من 7.78 لـ 2.42 دقيقة، بس الانتظار العام بيزيد."
10. **Correlation and escalation:** "الارتباط بيجمع التنبيهات المتشابهة اللي بتيجي خلال 10 دقايق في حادثة واحدة، وده بيوفّر شوية وقت في الطابور بس بيأخّر الاستجابة حوالي 9 دقايق. والتصعيد مجرد علامة مسجّلة، مش بيغيّر الأولوية ولا بيقطع الشغل."
11. **Simulation implementation:** "التنفيذ ماشي في 6 خطوات قابلة لإعادة الإنتاج: توليد الوصول بالبذرة، والتصنيف، والارتباط، والطابور، والخدمة مع تفريغ 240 دقيقة، والمقاييس من سجل الأحداث بس. كل تجربة 30 تكرار عشان النتائج تكون موثوقة."
12. **Dashboard:** "دي واجهة المشروع: 7 تبويبات بتغطي كل حاجة من نظرة عامة لحد التجارب والتحسين. تقدر تغيّر أي إعداد وتشغّل من جديد، وكل الرسوم من نتائج حقيقية مش أرقام مكتوبة بإيدي. والواجهة اتجرّبت واشتغلت على localhost:8501."
13. **Validation:** "إزاي نثق في المحاكاة؟ عندنا 66 اختبار آلي ناجح، وقانون ليتل متحقق بدقة أقل من واحد في المليون، واختبار إرلانج-سي مطابق للنظرية. وبنقول بصراحة إن اختبار M/M/c بنطاق واسع و5 تكرارات بس، وده من حدود المشروع."
14. **Experimental scenarios:** "صممنا 8 سيناريوهات: الأساسي، والهجمة، والتوظيف، والسياسات، ومعدل الوصول، والإنذارات الكاذبة، والارتباط، والتحسين. كل سيناريو ليه سؤال بحثي ومتغير واحد بيتغيّر والباقي ثابت، وكل واحد 30 تكرار."
15. **Results:** "دي النتائج: الأساسي مستقر بانتظار 8.07 دقيقة، والهجمة بتضاعف الانتظار أكتر من 5 مرات، ومحلّل واحد غير مستقر، و3 محللين كفاية تقريباً. والأولوية والإنذارات الكاذبة والارتباط كلها مفاضلات مش حلول سحرية."
16. **Statistical analysis:** "ليه 30 تكرار؟ لأن تشغيلة واحدة ممكن تكون حظ. بنحسب المتوسط والانحراف المعياري وفترة ثقة 95%. مثلاً انتظار الأساسي 8.07 دقيقة والفترة من 6.26 لـ 9.87. ولو الفترة طلعت سالبة عند قيم قريبة من الصفر بنستخدم الـ bootstrap بدلها."
17. **Optimisation:** "جرّبنا 10 تشكيلات: 5 أعداد محللين في سياستين. التكلفة هي المرتبات زائد 200 دولار عن كل مخالفة SLA. أرخص تشكيل ممكن هو محللان بأولوية بـ 513 دولار، ومحلّل واحد مرفوض في السياستين. وده أفضل تشكيل من اللي جرّبناه، مش الحل الأمثل رياضياً."
18. **Discussion:** "الخلاصة من المناقشة: الأولوية بتحمي الحرج على حساب البسيط، وتقليل الإنذارات الكاذبة مش بيقلل الانتظار لأنه بيطوّل زمن الخدمة، والارتباط بيوفّر في الطابور ويخسر في الاستجابة. وأرخص حل مش هو الأساسي اللي بدأنا بيه."
19. **Limitations:** "لازم نكون صرحاء عن الحدود: كل البارامترات افتراضية ومفيش بيانات حقيقية، والتحقق من M/M/c بنطاق واسع، والتصعيد مجرد علامة، وحصة وقت الإنذارات الكاذبة للمجموعات المترابطة تقريبية. دي حدود معلنة مش عيوب مخفية."
20. **Conclusion & future work:** "في النهاية: محللان بـ FIFO مستقرين ومناسبين، وأرخص تشكيل ممكن هو محللان بأولوية بـ 513 دولار. والمستقبل ممكن يضيف جدولة ورديات وأولوية قاطعة وبيانات حقيقية مجهّلة. شكراً ليكم، ودلوقتي أعرض الديمو الحي من الواجهة."

---

## 5. Slide 14 (Experimental scenarios overview) — draft text

Not requested as a full draft, but included since it is also a new slide:

**Title:** Experimental scenarios A–H

**Bullets:**

- **A Baseline:** 2 analysts, FIFO — the reference everything is compared to.
- **B Surge:** 2.5× arrivals, 120–180 min — what does an attack do to the queue?
- **C Staffing:** 1–5 analysts — where does adding analysts stop helping?
- **D Policy:** FIFO vs Priority, paired seeds — who benefits and who pays?
- **E Arrival rate:** 6 / 9 / 12 / 15 per hour — how fast does waiting explode near ρ = 1?
- **F False positives:** FP scale 0.5 / 1.0 / 1.5 — does cutting FPs cut waiting?
- **G Correlation:** on vs off — does grouping alerts help or hurt?
- **H Optimisation:** all 10 staffing/policy combinations — cheapest feasible?

**Key number / takeaway:** 8 scenarios × 30 replications, base seed 1000 — every claim in the results has a confidence interval behind it.

---

## 6. Animation / transition note — READ BEFORE BUILDING

**Use ONLY a standard Push slide transition on all slides. No custom per-object timing XML.**

Reason (from project history): in a previous project for this same user (the Fire Alarm presentation), Microsoft PowerPoint **rejected copies containing custom timing-animation XML**, and the deck had to be rebuilt with a standard Push transition on all slides and no per-object timing animation. The same failure must not be repeated here.

Concrete rules for whoever builds the 20-slide deck:

1. Apply the **Push** transition (PowerPoint's built-in slide transition) uniformly to every slide.
2. Do **not** add `<p:timing>` elements or any per-object entrance/exit animation XML to any slide.
3. Do **not** add per-object animation via python-pptx (it has no safe API for this, and hand-written timing XML is what PowerPoint rejected before).
4. The current 16-slide file already complies: it has **no transition and no timing XML on any slide** (verified in §1). Adding Push uniformly is safe; adding anything else is not.
5. After building, verify by unzipping the PPTX and confirming: every slide has a `<p:transition>` with Push, and **no** slide contains `<p:timing>`. Open the file in PowerPoint (not just LibreOffice) before calling it done.

---

## 7. Things that could not be verified

1. **Whether the 2 chart pictures on slide 11 and the 1 picture each on slides 12–13 show the correct/current experiment data.** The pictures exist (verified by shape type), but their image content was not rendered or inspected — only the slide text was read. They should be visually checked against `experiments/results/` before the deck is presented.
2. **Whether the dashboard screenshots mentioned in the placeholders on slides 9 and 16 were ever taken.** No screenshot file was found in `docs/` (only `docs/report_figures/` exists, which was not inspected for this task). The placeholders are treated as unfinished.
3. **The exact 20-slide count.** As noted in §2, keeping all four existing results slides plus the 6 new slides and the splits gives 23 slides in practice, not 20. The parent agent / Youssef needs to choose between a 23-slide deck or compressing the results block to 3 slides.
4. **Slide 14 (Experimental scenarios overview) content.** No existing slide lists scenarios A–H with research questions; the draft in §5 is new text written from the scenario definitions in the master brief and the results summary, not copied from an existing slide.
5. **Visual design of the existing deck** (colours, fonts, readability, KPI-card layout). Only text, tables, shapes and XML structure were inspected; the slides were not rendered to images, so contrast, overlap or font problems could not be checked.

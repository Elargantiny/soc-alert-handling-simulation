# Viva / Discussion Preparation — SOC Alert Handling and Resource Optimization Using Discrete-Event Simulation

**Student:** Youssef Osama — Level 2, Computer Science & Artificial Intelligence, Group D
**Academic year:** 2026–2027
**Project:** SOC Alert Handling and Resource Optimization Using Discrete-Event Simulation
**Stack:** Python + SimPy + Streamlit (dashboard), NumPy, Pandas, SciPy, PyYAML, Pytest, Plotly
**Date:** 7 December 2026

**Sources used — and nothing else:** `docs/02-mathematical-model.md` (notation and equations), `docs/03-validation-report.md`, `docs/04-experiment-results-summary.md` (final 30-replication results, base seed 1000), and `docs/05-completion-report.md`. All numbers in this document come from those sources. No real SOC data was used anywhere in the project, and no citation or result has been invented.

**How to use this document.** Read one group at a time. For each question, first understand the **Strong answer** (what the examiner needs to hear), then the **Egyptian Arabic** explanation (how you would explain it in your own words), then memorise the **Short oral version** — that is the sentence to actually say aloud if you are nervous or short on time. The cheat sheet at the end is the only thing to revise on the morning of the viva.

**One honest sentence to keep in mind throughout:** every parameter in this project is a synthetic academic assumption, and every result is a statement about the model under those assumptions — not a fact about a real SOC.

---

## Approved baseline — the numbers every answer rests on

| Parameter | Value |
|---|---:|
| Arrival rate $\lambda_0$ | 9 alerts/hour |
| Arrival horizon $H$ | 8 hours (480 min) |
| Baseline analysts $c$ | 2 |
| Baseline queue policy | FIFO (Scenario A) |
| Alternative policy | Severity Priority (Scenario D) |
| Service distribution | Lognormal, $\sigma = 0.6$ |
| Mean service time (theory) | 10.02 min; realised 10.08 min |
| Surge | 2.5×, 120–180 min |
| Correlation window $W^{corr}$ | 10 min; +2 min per child alert |
| SLA thresholds (C / H / M / L) | 15 / 60 / 240 / 480 min |
| Escalation threshold $\theta^{esc}$ | 60 min queue waiting |
| Replications $M^{rep}$ | 30, base seed 1000 (replication $m$ uses seed $1000+m$) |
| Drain timeout $D^{drain}$ | 240 min |
| Analyst cost $w$ | $30/hour/analyst |
| SLA penalty $p^{pen}$ | $200/violation |
| Utilisation ceiling (F3) | 0.85 |

Severity mix: Critical 8%, High 22%, Medium 35%, Low 35%. Sources: SIEM 40%, Firewall 25%, IDS 20%, EDR 15%. FP probability by severity: Critical 15%, High 30%, Medium 50%, Low 65% — overall FP rate ≈ 48% (48.1% realised). Service means (TP / FP, minutes): Critical 25 / 12.5, High 18 / 9, Medium 12 / 6, Low 7 / 3.5. FP mean service is exactly half the TP mean for the same severity.

Notation used below: $W^q$ = analyst-queue waiting time, $W^{tot}$ = total waiting including correlation delay, $R$ = response time (arrival to completion), $S$ = service time, $Q(t)$ = queue length, $L^q$ = mean queue length, $U$ = utilisation, $\rho$ = theoretical utilisation $\lambda/(c\mu)$, $\kappa = N^{inc}/N^{raw}$ = correlation compression ratio, $V$ = SLA violation count, $r^{SLA}$ = SLA violation rate.

---

# Group 1 — Project & SOC Motivation

## Q1.1 — Why did you choose a Security Operations Center (SOC) as the subject of this project?

**Strong answer:** A SOC is a natural queueing system, which makes it a good fit for discrete-event simulation: alerts arrive unpredictably, wait in a queue, and are investigated one at a time by a limited team of analysts. The performance questions a SOC manager actually asks — how long do Critical alerts wait, how many miss their SLA, and how many analysts are enough — are exactly the questions a simulation can answer. The project therefore studies a realistic workflow (arrival, classification, queueing, investigation, escalation) while keeping the model small enough for one student to build, test, and defend.

**شرح بالمصري:** اخترت الـ SOC لأنه في الحقيقة طابور شغل: تنبيهات بتيجي في أي وقت، بتستنى، ومحللين محدودين بيحققوا فيها واحد واحد. فالأسئلة اللي مدير الـ SOC بيسألها — الحرج بيستنى قد إيه؟ كام تنبيه بيعدّي الـ SLA؟ محتاجين كام محلل؟ — هي نفس الأسئلة اللي المحاكاة بتعرف تجاوب عليها. وفي نفس الوقت النظام صغير كفاية إن طالب واحد يقدر يبنيه ويختبره ويدافع عنه.

**Short oral version:** A SOC is a real queueing system — unpredictable arrivals, a queue, and a limited team — so it is an ideal case for discrete-event simulation, and its key questions are waiting time, SLA violations, and staffing.

## Q1.2 — What problem does this project actually solve?

**Strong answer:** The project answers a staffing and scheduling question, not a security question: given about 72 alerts per 8-hour shift, how many analysts are needed, and should Critical alerts jump the queue? It does not detect attacks or classify real alerts. It measures, under stated assumptions, how waiting time, SLA violations, utilisation, and cost change when staffing, policy, arrival rate, FP rate, surge, and correlation change — and it finds the cheapest feasible configuration among the ten tested.

**شرح بالمصري:** المشروع مش بيكتشف هجمات ولا بيصنّف تنبيهات حقيقية، هو بيجاوب على سؤال تشغيل: مع حوالي 72 تنبيه في الوردية، محتاج كام محلل، وهل الحرج يتقدّم في الطابور ولا لأ؟ وبعدين بيقيس الانتظار ومخالفات الـ SLA والاستغلال والتكلفة لما نغيّر عدد المحللين أو السياسة أو معدل الوصول أو الـ Surge أو الدمج، وفي الآخر بيطلع أرخص تشكيلة ممكنة من اللي جرّبناهم.

**Short oral version:** It solves a staffing and scheduling problem — how many analysts, and FIFO or priority — by measuring waiting, SLA, and cost under controlled experiments, not by detecting real attacks.

## Q1.3 — What are the objectives of the project?

**Strong answer:** The objectives are to build a genuine SimPy discrete-event model of a SOC, validate it against queueing theory, and run controlled experiments A–H with 30 replications each. Concretely: measure baseline performance with 2 analysts under FIFO; quantify the surge, staffing, policy, arrival-rate, FP-rate, and correlation effects; and find the cheapest feasible staffing/policy combination under the stated constraints. A further objective is reproducibility — fixed seeds, 30 replications, confidence intervals, and CSV exports — so any result can be re-run and checked.

**شرح بالمصري:** الهدف إننا نبني نموذج محاكاة حقيقي بـ SimPy، ونتأكد إنه صح بالمقارنة مع نظرية الطوابير، وبعدين نعمل تجارب A لـ H وكل واحدة 30 تكرار. هنقيس الأداء الأساسي بمحللين و FIFO، ونشوف أثر الـ Surge وعدد المحللين والسياسة ومعدل الوصول ونسبة الكاذب والدمج، وفي الآخر نطلع أرخص تشكيلة تحقق الشروط. وهدف تاني مهم هو إن كل نتيجة تتكرر وتتفحص: بذور ثابتة و30 تكرار وفترات ثقة وملفات CSV.

**Short oral version:** Build a real SimPy SOC model, validate it against theory, run experiments A–H with 30 replications each, and find the cheapest feasible staffing and policy — all reproducibly.

## Q1.4 — Why is this a solo project, and how is the scope sized for one student?

**Strong answer:** The scope is deliberately narrow: one shift, one SOC, one analyst pool with identical analysts, four severities, four sources, and a fixed set of ten optimisation configurations. Things a real SOC would need — analyst skill levels, shift changes, breaks, a senior escalation tier, real alert content, and machine-learning classification — are explicitly outside the boundary and listed as limitations. That narrow boundary is what makes it possible for one student to implement, test with 66 passing tests, validate, and run 30-replication experiments without the model becoming untestable.

**شرح بالمصري:** النطاق مقصود يكون ضيق: وردية واحدة، ومجموعة محللين واحدة وكلهم بنفس السرعة، و4 درجات خطورة و4 مصادر و10 تشكيلات بس في التحسين. حاجات الـ SOC الحقيقي زي اختلاف مهارة المحللين والورديات والراحات وطبقة كبار المحللين ومحتوى التنبيه نفسه والتصنيف بالذكاء الاصطناعي — كل ده بره حدود النموذج ومكتوب في القيود. والضيق ده هو اللي خلّى طالب واحد يقدر يبني ويختبر بـ 66 اختبار ويتحقق ويعمل 30 تكرار لكل سيناريو.

**Short oral version:** The scope is deliberately narrow — one shift, one identical analyst pool, ten optimisation configurations — and everything bigger is explicitly listed as a limitation, so one student can build, test, and defend it.

## Q1.5 — What is the single most important result of the whole project?

**Strong answer:** The single most important result is that 2 analysts with severity-priority is the cheapest feasible configuration among the ten tested, at a mean total cost of $513 per shift, while 1 analyst is infeasible under either policy and 2 analysts under FIFO costs $727. The supporting headline is the baseline itself: with 2 analysts under FIFO, mean queue waiting is 8.07 minutes, Critical waiting is 7.78 minutes, utilisation is 0.710, and the SLA violation rate is 1.72%, with zero pending alerts. Together these say the system is stable at 2 analysts, fragile at 1, and that priority buys a large Critical improvement for no extra salary.

**شرح بالمصري:** أهم نتيجة إن محللين مع سياسة الأولوية هما أرخص تشكيلة ممكنة من العشر تشكيلات اللي جرّبناهم، بتكلفة متوسطة 513 دولار في الوردية، بينما محلل واحد مش ممكن خالص بأي سياسة، ومحللين مع FIFO بتكلف 727 دولار. والنتيجة الأساسية اللي وراها: في الوضع الأساسي بمحللين و FIFO، متوسط الانتظار 8.07 دقيقة، والحرج 7.78 دقيقة، والاستغلال 0.710، ومخالفات الـ SLA نسبتها 1.72%، ومفيش تنبيهات معلّقة. يعني النظام مستقر بمحللين، وهشّ بمحلل واحد، والأولوية بتحسّن الحرج كتير من غير أجر زيادة.

**Short oral version:** Two analysts with priority is the cheapest feasible configuration at $513 per shift; one analyst is infeasible under either policy, and the FIFO baseline waits 8.07 minutes with a 1.72% SLA violation rate.

---

# Group 2 — Discrete-Event Simulation & SimPy

## Q2.1 — Why discrete-event simulation, rather than a spreadsheet or a formula?

**Strong answer:** A spreadsheet or a single formula can give an average, but it cannot show how a queue builds during a one-hour surge and then drains, how Critical waiting differs from Low waiting under priority, or how often a shift goes badly by chance. Discrete-event simulation steps from event to event — arrival, service start, service end — so it captures randomness, time-varying rates, priority ordering, and correlation delays exactly as they interact. The analytical M/M/c formulas are still used in this project, but only as a validation check in a simplified special case, not as the model itself.

**شرح بالمصري:** جدول أو معادلة واحدة ممكن تطلع متوسط، بس مش هتوريك الطابور بيكبر إزاي وقت الـ Surge وبعدين بيفضى، ولا الفرق بين انتظار الحرج والمنخفض تحت الأولوية، ولا إن وردية ممكن تطلع وحشة بالصدفة. المحاكاة بالأحداث المتقطعة بتمشي من حدث لحدث — وصول، بداية خدمة، نهاية خدمة — فبتلقط العشوائية وتغيّر المعدل مع الوقت وترتيب الأولوية وتأخير الدمج وهم بيتفاعلوا مع بعض. والمعادلات النظرية زي M/M/c موجودة عندنا بس كفحص تحقق في حالة مبسطة، مش كنموذج أساسي.

**Short oral version:** A formula gives one average; discrete-event simulation shows how the queue builds in a surge, how priority redistributes waiting, and how much results vary from shift to shift.

## Q2.2 — Why SimPy, and why not MATLAB or Arena?

**Strong answer:** SimPy is a Python discrete-event library built around generator processes and resources, which maps directly onto this model: alerts are processes, analysts are a limited resource, and priority is a `PriorityResource`. Because it is Python, the same code base can use NumPy, Pandas, SciPy, Pytest, and Streamlit, and the engine runs without importing Streamlit at all. MATLAB and Arena were excluded by the project brief, and Arena in particular would have hidden the queueing logic inside a graphical tool instead of making it explicit, testable Python code.

**شرح بالمصري:** SimPy مكتبة بايثون للمحاكاة بالأحداث المتقطعة، والتنبيهات فيها عمليات والمحللين مورد محدود والأولوية ليها `PriorityResource`، فالنموذج بيتكتب فيها بشكل مباشر. ولأنها بايثون، نفس المشروع بيستخدم NumPy و Pandas و SciPy و Pytest و Streamlit، والمحرك بيشتغل من غير ما يستورد Streamlit أصلًا. و MATLAB و Arena مستبعدين حسب المطلوب، و Arena بالذات كانت هتخفي منطق الطابور جوه أداة رسومية بدل ما يبقى كود بايثون واضح وقابل للاختبار.

**Short oral version:** SimPy maps the model directly — alerts as processes, analysts as a limited resource, priority as a `PriorityResource` — and it keeps everything in testable Python alongside NumPy, Pandas, and Streamlit.

## Q2.3 — What is an "event" in your simulation, and what is the simulation clock?

**Strong answer:** An event is an instantaneous change of state at a clock time: an alert arrives, an incident is submitted to the queue, a service starts, a service ends, a correlation group closes, or the drain timeout expires. Between events nothing changes, so the clock jumps from one event time to the next instead of ticking minute by minute. The clock is in minutes, the arrival horizon is 480 minutes, and the run ends at $T^{end}$, which is when the last incident finishes or when the 240-minute drain timeout expires, whichever comes first.

**شرح بالمصري:** الحدث هو تغيير فوري في الحالة في لحظة معينة: تنبيه وصل، حادث دخل الطابور، خدمة بدأت، خدمة خلصت، مجموعة دمج اتقفلت، أو مهلة التصفية خلصت. وبين الأحداث مفيش حاجة بتتغير، فالساعة بتنط من حدث للتاني بدل ما تعد دقيقة دقيقة. الساعة بالدقائق، مدة التوليد 480 دقيقة، والتشغيلة بتخلص عند $T^{end}$، يعني لما آخر حادث يخلص أو لما مهلة التصفية 240 دقيقة تخلص، أيهما الأول.

**Short oral version:** An event is an arrival, a queue submission, a service start or end, or a group closing; the clock jumps from event to event in minutes, for 480 minutes of arrivals plus up to 240 minutes of drain.

## Q2.4 — How is the simulation structured, and why is the engine separate from the dashboard?

**Strong answer:** The code is modular: `config.py` and `models.py` hold parameters and data classes, `distributions.py` holds the random distributions, `generator.py` creates arrivals, `scheduling.py` and `engine.py` run the SimPy queue, `correlation.py` groups alerts, `metrics.py` computes results, `validation.py` checks theory, `experiments.py` and `optimization.py` run scenarios, and `export.py` writes CSVs. The dashboard in `dashboard/app.py` only calls those functions and plots their output. Separation matters because it lets the engine be tested with Pytest and run from the command line without Streamlit, and it guarantees the dashboard shows real simulation results rather than hard-coded numbers.

**شرح بالمصري:** الكود متقسم وحدات: الإعدادات والنماذج، والتوزيعات العشوائية، ومولّد الوصول، والجدولة والمحرك، والدمج، والمقاييس، والتحقق، والتجارب والتحسين، والتصدير. والداشبورد بس بيستدعي الدوال دي ويرسم نتائجها. والفصل ده مهم عشان المحرك يتختبر بـ Pytest ويتشغّل من سطر الأوامر من غير Streamlit، وعشان نضمن إن الداشبورد بيعرض نتائج محاكاة حقيقية مش أرقام مكتوبة بالإيد.

**Short oral version:** Each module has one job — generation, queueing, correlation, metrics, validation, experiments — and the dashboard only plots what the engine actually computed, so the engine can be tested without Streamlit.

## Q2.5 — What does "verification" mean here, and how did you verify the code itself?

**Strong answer:** Verification means checking that the code implements the intended model correctly, as opposed to validation, which checks the model against theory or reality. I verified the code with 66 automated Pytest tests that all passed, covering configuration validation, arrival and severity distributions, the lognormal mean, reproducibility, FIFO and priority ordering, non-preemption, correlation grouping and accounting, surge boundaries, the queue-length integral, utilisation, SLA flags, drain timeout, and pending alerts. Two real bugs were found and fixed this way, including a queue-integral bug where sorting same-time events by queue value inflated the mean queue length.

**شرح بالمصري:** التحقق من الكود يعني نتأكد إن الكود بينفذ النموذج اللي قصدناه صح، وده غير التحقق من النموذج نفسه مقابل النظرية أو الواقع. أنا اتأكدت من الكود بـ 66 اختبار آلي كلهم نجحوا، بيغطوا الإعدادات والتوزيعات واللوغ-نورمال وقابلية التكرار وترتيب FIFO والأولوية وعدم المقاطعة والدمج وحدود الـ Surge وتكامل طول الطابور والاستغلال وأعلام الـ SLA ومهلة التصفية والتنبيهات المعلّقة. والاختبارات دي لقت وصلّحت أخطاء حقيقية، منها خطأ في تكامل الطابور كان بيكبّر متوسط طول الطابور لما أحداث تحصل في نفس اللحظة.

**Short oral version:** Verification means the code does what the model says; I checked it with 66 passing Pytest tests, which caught and fixed real bugs, including a queue-integral error.

---

# Group 3 — Arrivals & Poisson / Exponential

## Q3.1 — Why Poisson arrivals? What does that assumption actually say?

**Strong answer:** A Poisson process is the standard baseline for arrivals from many independent sources — here SIEM, Firewall, IDS, and EDR — when no source coordinates with another. It says the count in any fixed interval has mean and variance both equal to $\lambda t$, counts in disjoint intervals are independent, and two arrivals never happen at exactly the same instant. With $\lambda_0 = 9$ per hour over 8 hours, the expected count is $9 \times 8 = 72$ alerts, with a standard deviation of $\sqrt{72} \approx 8.5$ alerts, so a shift with 60 alerts and one with 84 are both ordinary variation, not evidence that the rate changed.

**شرح بالمصري:** عملية بواسون هي الأساس القياسي للوصول من مصادر كتير مستقلة عن بعض — عندنا SIEM والجدار الناري و IDS و EDR — ومحدش بينسّق مع التاني. هي بتقول إن عدد التنبيهات في أي فترة ثابتة متوسطه وتباينه يساووا $\lambda t$، وإن الفترات المنفصلة مستقلة، وإن تنبيهين مش بييجوا في نفس اللحظة بالظبط. ومع معدل 9 في الساعة لمدة 8 ساعات، المتوقع 72 تنبيه والانحراف المعياري حوالي 8.5، فوردية فيها 60 ووردية فيها 84 الاتنين طبيعيين ومش دليل إن المعدل اتغير.

**Short oral version:** Poisson is the standard model for uncoordinated arrivals from many independent tools; at 9 per hour for 8 hours we expect 72 alerts, and 60 or 84 in a shift is ordinary variation.

## Q3.2 — Why exponential inter-arrival times, and what is the mean gap?

**Strong answer:** Exponential gaps are not a separate choice — they are the same Poisson assumption seen from the other side: if counts are Poisson with rate $\lambda$, the gaps between consecutive arrivals are exponential with mean $1/\lambda$. At 9 alerts per hour the mean gap is $60/9 = 6.67$ minutes, and the distribution is memoryless, meaning a long silence does not make the next alert more likely in the next minute. About 10.5% of gaps exceed 15 minutes, since $\Pr\{A > 0.25\text{ h}\} = e^{-2.25} \approx 0.105$. The generator draws these gaps directly, converting hours to minutes once, in the generator only.

**شرح بالمصري:** الفجوات الأسية مش اختيار منفصل، هي نفس افتراض بواسون من الناحية التانية: لو العدد بواسون بمعدل $\lambda$، فالفجوة بين تنبيهين بتبقى أسية بمتوسط $1/\lambda$. وعند 9 في الساعة، متوسط الفجوة 6.67 دقيقة، والتوزيع بلا ذاكرة، يعني السكوت الطويل مش بيخلي التنبيه الجاي أقرب. وحوالي 10.5% من الفجوات بتعدّي 15 دقيقة. والمولّد بيسحب الفجوات دي مباشرة، وبيحوّل من ساعات لدقائق مرة واحدة في المولّد بس.

**Short oral version:** Exponential gaps are the same Poisson assumption: at 9 per hour the mean gap is 6.67 minutes, the process is memoryless, and about 10.5% of gaps exceed 15 minutes.

## Q3.3 — How is the surge implemented, and why must it be a piecewise rate change?

**Strong answer:** The surge is implemented as a piecewise-constant rate $\lambda(t)$: 9 alerts per hour normally, and $9 \times 2.5 = 22.5$ per hour from minute 120 to minute 180, then back to 9. The generator checks the current clock at each arrival and draws the next exponential gap using the rate in force at that moment, so surge boundaries are mathematically correct. Simply multiplying all arrivals after generation would be wrong, because it would keep the same arrival times and only relabel them, instead of generating more arrivals during the surge hour. The expected count rises from 72 to 85.5 alerts, and the surge also switches the severity mix to Critical 20%, High 30%, Medium 30%, Low 20%.

**شرح بالمصري:** الـ Surge متنفذ كمعدل متغير على قطع: 9 تنبيه في الساعة عادي، و22.5 في الساعة من الدقيقة 120 للدقيقة 180، وبعدين يرجع 9. والمولّد بيشوف الساعة الحالية عند كل وصول ويسحب الفجوة الأسية التالية بالمعدل اللي شغال في اللحظة دي، فحدود الـ Surge مظبوطة رياضيًا. ولو كنا ضربنا كل الوصولات بعد توليدها كنا هنغلط، لأن أوقات الوصول كانت هتفضل زي ما هي. والعدد المتوقع بيزيد من 72 لـ 85.5 تنبيه، والـ Surge كمان بيغيّر توزيع الخطورة لـ 20% حرج و30% عالي و30% متوسط و20% منخفض.

**Short oral version:** The surge is a piecewise rate — 22.5 per hour from minute 120 to 180, otherwise 9 — applied when each gap is drawn, so more alerts are genuinely generated in that hour; expected count rises from 72 to 85.5.

## Q3.4 — Why does the queue keep growing after the surge ends?

**Strong answer:** During the surge the offered load is $\rho^{surge} \approx 1.88$ for 2 analysts, so arrivals outrun service and a backlog builds; when the rate returns to 9 per hour, the system is stable again but must first work through the backlog with only its normal spare capacity. That is why Scenario B's mean waiting is 42.33 minutes and its maximum queue length is 17.33 incidents, even though the surge itself lasts only 60 minutes, and why the SLA violation rate jumps to 14.32% from 1.72% at baseline. Recovery takes longer than the surge because the backlog drains slowly.

**شرح بالمصري:** وقت الـ Surge الحمل $\rho$ بيوصل حوالي 1.88 مع محللين، يعني الوصول أسرع من الخدمة والطابور بيكبر. ولما المعدل يرجع 9 في الساعة، النظام بيرجع مستقر بس لازم يخلّص الأول الشغل المتراكم بالقدرة الفاضية العادية بس. وعشان كده متوسط الانتظار في السيناريو B وصل 42.33 دقيقة وأقصى طابور 17.33 حادث، رغم إن الـ Surge نفسه ساعة واحدة بس، ونسبة مخالفات الـ SLA نطّت من 1.72% لـ 14.32%. والتعافي بياخد وقت أطول من الـ Surge لأن تصريف المتراكم بطيء.

**Short oral version:** In the surge $\rho \approx 1.88$, so a backlog builds; after the surge the system must drain it with only normal spare capacity, so waiting averages 42.33 minutes and recovery outlasts the surge.

## Q3.5 — Are arrivals really independent in a real SOC? What is the limitation?

**Strong answer:** Probably not fully: a real attack produces bursts of related alerts, and alert rates vary by time of day, so the Poisson independence and constant-rate assumptions are simplifications. The project states this openly as Assumption A9, keeps the surge and correlation mechanisms as the way bursts are represented instead, and notes that a non-homogeneous Poisson process with hourly rates would be a natural future improvement. The Poisson model is kept because it is testable, it allows the M/M/c validation, and it is the honest baseline to compare the surge against.

**شرح بالمصري:** في الواقع غالبًا لأ: هجوم حقيقي بيعمل دفعات تنبيهات مرتبطة ببعض، والمعدل بيتغير حسب وقت اليوم، فافتراض الاستقلال والمعدل الثابت تبسيط. والمشروع بيقول ده بصراحة كافتراض A9، وبيستخدم الـ Surge والدمج هما اللي يمثلوا الدفعات بدل كده، وبيقترح عملية بواسون غير متجانسة بمعدلات لكل ساعة كتحسين مستقبلي. وبنحتفظ ببواسون لأنها قابلة للاختبار وبتسمح بالتحقق بـ M/M/c، وهي الأساس الصادق اللي نقارن الـ Surge بيه.

**Short oral version:** Not fully — real attacks burst and rates vary by time of day — so Poisson is a stated simplification, with the surge and correlation as the burst mechanisms and hourly rates as future work.

---

# Group 4 — Service & Lognormal

## Q4.1 — Why lognormal service time instead of exponential?

**Strong answer:** Investigation work is not memoryless: an analyst who has already spent 10 minutes on an alert is not as likely to finish in the next minute as one who just started, and most investigations take a typical few minutes while a few take much longer. The lognormal distribution gives exactly that shape — positive, right-skewed, with a mode above zero and a long tail — and lets the mean and the spread be set separately through $\tau_{s,v}$ and $\sigma$. The exponential is kept only for the M/M/c validation case, because it is the only service distribution with a closed-form queueing result.

**شرح بالمصري:** شغل التحقيق مش بلا ذاكرة: اللي بقاله 10 دقائق بيحقق مش فرصته في الخلاص زي اللي لسه بادئ، ومعظم التحقيقات بتاخد وقت قريب من المتوسط وقليل منها بيطوّل أوي. توزيع اللوغ-نورمال بيدّي الشكل ده بالظبط — موجب ومايل لليمين وله قمة فوق الصفر وذيل طويل — وبيخلي المتوسط والتشتت يتظبطوا منفصلين. والأسي موجود بس في حالة التحقق بـ M/M/c، لأنه التوزيع الوحيد اللي ليه حل نظري مغلق.

**Short oral version:** Investigation is not memoryless and has a long tail of difficult cases; lognormal gives that right-skewed shape, while exponential is kept only for the M/M/c validation.

## Q4.2 — How do you parameterise the lognormal so the mean comes out right?

**Strong answer:** If $S \sim \text{LogN}(m, \sigma^2)$, then $E[S] = \exp(m + \sigma^2/2)$, so to achieve a chosen arithmetic mean $\tau$ with $\sigma = 0.6$ I set $m = \ln(\tau) - \sigma^2/2$. For $\tau = 10$ minutes, $m = \ln(10) - 0.18 = 2.1226$, the median is $\exp(m) = 8.35$ minutes, and the coefficient of variation is $\sqrt{\exp(0.36)-1} = 0.658$. The common mistake is to set $m = \ln(\tau)$, which would make the mean $\tau \exp(\sigma^2/2)$ — about 20% too high at $\sigma = 0.6$ — so the $-\sigma^2/2$ correction is essential, and the test suite checks the realised mean against 10 minutes within 0.5 minutes over 5,000 draws.

**شرح بالمصري:** لو $S$ لوغ-نورمال، متوسطها $\exp(m + \sigma^2/2)$، فعشان نحقق متوسط مطلوب $\tau$ مع $\sigma = 0.6$ بنحط $m = \ln(\tau) - \sigma^2/2$. ولمتوسط 10 دقائق، $m = 2.1226$ والوسيط 8.35 دقيقة ومعامل التغير 0.658. والغلط الشائع إننا نحط $m = \ln(\tau)$، وده هيخلي المتوسط أعلى بحوالي 20%، فالتصحيح $-\sigma^2/2$ ضروري، والاختبارات بتتأكد إن المتوسط المتحقق قريب من 10 دقائق في حدود 0.5 دقيقة على 5000 سحبة.

**Short oral version:** I set $m = \ln(\tau) - \sigma^2/2$, so the arithmetic mean is exactly $\tau$; forgetting the correction would inflate the mean by about 20% at $\sigma = 0.6$.

## Q4.3 — What are the service-time means, and why does severity matter?

**Strong answer:** Mean service times in minutes are Critical 25 (TP) and 12.5 (FP), High 18 and 9, Medium 12 and 6, and Low 7 and 3.5. Severity matters because a Critical case needs deep checks while a Low case is usually quick triage, so the weighted overall mean is 10.02 minutes and the per-analyst service rate is $\bar{\mu} = 60/10.02 \approx 5.99$ alerts per hour. The realised mean service time in the baseline run was 10.08 minutes, very close to the 10.02-minute theory, which is a basic sanity check that the lognormal parameterisation is correct.

**شرح بالمصري:** متوسطات وقت التحقيق بالدقائق: الحرج 25 للحقيقي و12.5 للكاذب، والعالي 18 و9، والمتوسط 12 و6، والمنخفض 7 و3.5. والخطورة مهمة لأن الحرج محتاج فحص عميق والمنخفض غالبًا فرز سريع، فالمتوسط الكلي الموزون 10.02 دقيقة ومعدل الخدمة حوالي 5.99 تنبيه في الساعة لكل محلل. والمتوسط المتحقق فعلًا في الوضع الأساسي كان 10.08 دقيقة، قريب جدًا من النظرية، وده فحص سلامة أساسي إن البرمجة صح.

**Short oral version:** Critical takes 25 minutes if true and 12.5 if false, Low takes 7 and 3.5; the weighted mean is 10.02 minutes, and the simulation realised 10.08, confirming the parameterisation.

## Q4.4 — Is the FP probability half the TP probability? Clarify the FP rule.

**Strong answer:** No — that is a common misunderstanding, and the project states the correction explicitly. The rule is about service time, not probability: the FP mean service time is exactly half the corresponding TP mean service time for the same severity (for example 12.5 versus 25 minutes for Critical). The FP probabilities are separate numbers by severity — Critical 15%, High 30%, Medium 50%, Low 65% — and together with the severity mix they give an overall FP rate of about 48% (48.1% realised). Halving a probability and halving a service time are different operations with different effects, and the test suite checks the FP-half service rule for all four severities.

**شرح بالمصري:** لأ، وده سوء فهم شائع والمشروع بيوضحه صراحة. القاعدة عن وقت الخدمة مش عن الاحتمال: متوسط وقت التحقيق للتنبيه الكاذب هو نص متوسط وقت الحقيقي لنفس الخطورة بالظبط (مثلًا 12.5 مقابل 25 دقيقة للحرج). أما احتمالات الكاذب فهي أرقام منفصلة حسب الخطورة — 15% للحرج و30% للعالي و50% للمتوسط و65% للمنخفض — ومع توزيع الخطورة بتدّي نسبة كاذب كلية حوالي 48%. وتصغير احتمال وتصغير وقت خدمة عمليتين مختلفتين بأثر مختلف، والاختبارات بتتأكد من قاعدة النص دي لكل الدرجات الأربعة.

**Short oral version:** No — FP service time is half the TP service time for the same severity; FP probabilities are separate (15%, 30%, 50%, 65% by severity) and give about 48% overall.

## Q4.5 — What would happen if sigma were larger, say 0.8 instead of 0.6?

**Strong answer:** A larger $\sigma$ means more spread at the same mean: more very short services and more very long ones, and the long tail dominates queueing, so waiting time and SLA violations would rise even though the mean service time is unchanged. With $\sigma = 0.6$ the coefficient of variation is 0.658; at $\sigma = 0.8$ it would be $\sqrt{\exp(0.64)-1} \approx 0.95$. The project fixes $\sigma = 0.6$ for all classes as a synthetic assumption and lists fitting $\sigma$ per severity from real data as future work, because the value is assumed, not measured.

**شرح بالمصري:** لو $\sigma$ كبرت، التشتت بيزيد بنفس المتوسط: خدمات قصيرة أوي وخدمات طويلة أوي أكتر، والذيل الطويل هو اللي بيحكم الطابور، فالانتظار ومخالفات الـ SLA هيزيدوا حتى لو متوسط الخدمة زي ما هو. ومع $\sigma = 0.6$ معامل التغير 0.658، ولو بقت 0.8 هيبقى حوالي 0.95. والمشروع مثبّت $\sigma = 0.6$ لكل الفئات كافتراض اصطناعي، وبيقترح تقديرها لكل خطورة من بيانات حقيقية كشغل مستقبلي، لأن القيمة مفترضة مش مقاسة.

**Short oral version:** A larger $\sigma$ keeps the same mean but lengthens the tail, so waiting and SLA violations rise; $\sigma = 0.6$ is an assumed value, not a measured one.

---

# Group 5 — Queueing, FIFO vs Priority, Non-Preemption, Starvation, Utilisation

## Q5.1 — What is the difference between FIFO and severity-priority in your model?

**Strong answer:** Under FIFO every incident has the same priority and the order is by submission time, so whoever arrives first is served first. Under severity-priority, when an analyst becomes free the waiting incident with the smallest priority number is chosen — Critical 0, High 1, Medium 2, Low 3 — with FIFO tie-breaking inside the same severity. The baseline Scenario A is FIFO; priority is the alternative tested in Scenario D with paired seeds, so the two policies face the same arrival patterns.

**شرح بالمصري:** في FIFO كل الحوادث ليها نفس الأولوية والترتيب حسب وقت الدخول للطابور، فاللي ييجي الأول يتخدم الأول. وفي الأولوية حسب الخطورة، لما محلل يفضى بياخد الحادث اللي رقمه أصغر — الحرج 0 والعالي 1 والمتوسط 2 والمنخفض 3 — وداخل نفس الدرجة اللي ييجي الأول يتخدم الأول. والوضع الأساسي A هو FIFO، والأولوية هي البديل اللي اتختبر في السيناريو D بنفس البذور، عشان السياستين يواجهوا نفس أنماط الوصول.

**Short oral version:** FIFO serves in arrival order; priority serves Critical first, then High, Medium, Low, with FIFO inside each severity — and the baseline is FIFO, priority is the tested alternative.

## Q5.2 — What does non-preemptive mean, and why does it matter for Critical alerts?

**Strong answer:** Non-preemptive means a Critical alert can jump ahead of waiting alerts but can never interrupt an investigation already in progress; the analyst finishes the current incident first. It matters because priority does not make Critical waiting zero: if both analysts are busy with long Low investigations, a new Critical alert must wait for the first one to finish. The test suite checks this directly — a Low job in service runs its full 10 minutes uninterrupted when a Critical alert arrives at minute 1 — and it explains why Priority Critical waiting is 2.42 minutes rather than zero.

**شرح بالمصري:** غير المقاطِع يعني التنبيه الحرج ممكن يتقدّم على اللي مستنيين، بس مستحيل يقطع تحقيق شغال؛ المحلل بيخلّص الحادث اللي في إيده الأول. وده مهم لأن الأولوية مش بتخلي انتظار الحرج صفر: لو المحللين الاتنين مشغولين بتحقيقات منخفضة طويلة، الحرج الجديد لازم يستنى لحد ما أول واحد يفضى. والاختبارات بتتأكد من ده مباشرة — تحقيق منخفض شغال بيكمل 10 دقائق كاملة لما حرج يوصل في الدقيقة 1 — وده بيفسّر ليه انتظار الحرج مع الأولوية 2.42 دقيقة مش صفر.

**Short oral version:** Non-preemptive means priority decides who is next, never who is interrupted — so a Critical alert still waits for a busy analyst to finish, which is why its waiting is 2.42 minutes, not zero.

## Q5.3 — What did Scenario D actually find: FIFO versus Priority?

**Strong answer:** With 2 analysts and paired seeds, Priority cuts Critical mean waiting from 7.78 to 2.42 minutes and Critical p95 from 18.56 to 6.46 minutes, and cuts SLA violations from 1.23 to 0.17 per shift, with the SLA rate falling from 1.72% to 0.25%. It pays for that by delaying Low alerts: overall mean waiting rises from 8.07 to 11.15 minutes and mean response from 18.14 to 21.06 minutes. Priority does not improve everything; it redistributes waiting from Critical to Low, which is the intended finding and the reason the optimisation can favour Priority.

**شرح بالمصري:** بمحللين وبنفس البذور، الأولوية قلّلت متوسط انتظار الحرج من 7.78 لـ 2.42 دقيقة، والـ p95 من 18.56 لـ 6.46 دقيقة، وقلّلت مخالفات الـ SLA من 1.23 لـ 0.17 في الوردية، والنسبة من 1.72% لـ 0.25%. والتمن كان تأخير المنخفض: متوسط الانتظار الكلي زاد من 8.07 لـ 11.15 دقيقة، ومتوسط الاستجابة من 18.14 لـ 21.06 دقيقة. فالأولوية مش بتحسّن كل حاجة، هي بتوزّع الانتظار من الحرج للمنخفض، وده هو الاكتشاف المقصود والسبب اللي خلى التحسين يفضّل الأولوية.

**Short oral version:** Priority cuts Critical waiting from 7.78 to 2.42 minutes and SLA violations from 1.23 to 0.17 per shift, but overall waiting rises from 8.07 to 11.15 minutes — it redistributes waiting, it does not eliminate it.

## Q5.4 — What is starvation, and does it happen in your model?

**Strong answer:** Starvation is when Low-severity alerts wait indefinitely under priority because higher-severity alerts keep arriving ahead of them. In this model it is measured, not prevented: Low waiting time and Low SLA violations are reported separately by severity, so a policy that helps Critical but harms Low is visible rather than hidden behind an overall average. At baseline load the system is stable overall, so Low alerts wait longer under Priority than under FIFO but are still served; starvation becomes severe in the surge and with 1 analyst, which is exactly where the experiments are designed to show it.

**شرح بالمصري:** التجويع يعني التنبيهات المنخفضة تستنى للأبد تحت الأولوية لأن تنبيهات أعلى خطورة بتفضل تيجي قدامها. وفي النموذج ده إحنا بنقيسه مش بنمنعه: انتظار المنخفض ومخالفاته بتتعرض لوحدها حسب الخطورة، فالسياسة اللي بتساعد الحرج وبتضر المنخفض بتبان بدل ما تتخبى ورا متوسط كلي. وفي الحمل الأساسي النظام مستقر إجمالًا، فالمنخفض بيستنى أكتر مع الأولوية بس بيتخدم في الآخر، والتجويع بيبقى شديد في الـ Surge ومع محلل واحد، وده بالظبط المكان اللي التجارب مصممة تورّيه.

**Short oral version:** Starvation is Low alerts waiting indefinitely because higher severities keep jumping ahead; I measure it by reporting Low waiting separately, and it is worst in the surge and with one analyst.

## Q5.5 — What is utilisation, what is rho, and why are they different numbers?

**Strong answer:** Theoretical utilisation is $\rho = \lambda/(c\mu)$: at baseline $\lambda = 9$, $\mu \approx 5.99$, $c = 2$, so $\rho \approx 0.75$. Empirical utilisation $U$ is measured busy time divided by available analyst time over $[0, T^{end}]$; in the baseline it is 0.710, close to but not equal to $\rho$. They differ because $\rho$ is a single-class, constant-rate, exponential-service approximation, while $U$ measures what actually happened with four severities, lognormal service, and a finite horizon. The gap is diagnostic: with 1 analyst, $\rho \approx 1.50$ and realised $U = 0.970$ with 4.1 pending alerts per shift, which is the signature of saturation.

**شرح بالمصري:** الاستغلال النظري $\rho = \lambda/(c\mu)$: في الأساس $\lambda = 9$ و $\mu \approx 5.99$ و $c = 2$، فـ $\rho \approx 0.75$. أما الاستغلال المقاس $U$ فهو وقت الانشغال الفعلي مقسوم على وقت المحللين المتاح، وفي الأساس 0.710، قريب من $\rho$ بس مش مساويه. والفرق لأن $\rho$ تقريب لفئة واحدة ومعدل ثابت وخدمة أسية، بينما $U$ بيقيس اللي حصل فعلًا مع 4 درجات خطورة وخدمة لوغ-نورمال وأفق محدود. والفرق نفسه تشخيصي: مع محلل واحد $\rho \approx 1.50$ و $U = 0.970$ ومعلّقين 4.1 في الوردية، وده توقيع التشبع.

**Short oral version:** $\rho \approx 0.75$ is the theoretical load from $\lambda/(c\mu)$; $U = 0.710$ is the measured busy fraction — close, but $U$ reflects the real four-severity, lognormal run.

## Q5.6 — What happens when rho is 1 or more?

**Strong answer:** When $\rho \ge 1$, arrivals exceed service capacity on average, no steady state exists, and the queue grows without bound in the long run. In a finite simulation this appears as very long waiting and a large pending count, not as an infinite run, because the 240-minute drain timeout stops the run. With 1 analyst $\rho \approx 1.50$, mean waiting is 98.07 minutes, utilisation is 0.970, and 4.1 raw alerts per shift are still pending at the end. At 12 alerts per hour with 2 analysts $\rho \approx 1.00$ and waiting is already 26.78 minutes; at 15 per hour $\rho \approx 1.25$, waiting is 71.96 minutes, and 0.6 alerts per shift are pending. The dashboard therefore warns when estimated $\rho \ge 1$ before a run.

**شرح بالمصري:** لما $\rho$ يبقى 1 أو أكتر، الوصول بيعدّي قدرة الخدمة في المتوسط، ومفيش حالة مستقرة، والطابور بيكبر من غير حد على المدى الطويل. وفي محاكاة محدودة ده بيظهر كانتظار طويل جدًا وعدد معلّقين كبير، مش كتشغيل للأبد، لأن مهلة التصفية 240 دقيقة بتوقف التشغيلة. مع محلل واحد $\rho \approx 1.50$ ومتوسط الانتظار 98.07 دقيقة والاستغلال 0.970 و4.1 تنبيه معلّق في الوردية. ومع 12 تنبيه في الساعة ومحللين $\rho \approx 1.00$ والانتظار 26.78 دقيقة، ومع 15 في الساعة $\rho \approx 1.25$ والانتظار 71.96 دقيقة و0.6 معلّق. وعشان كده الداشبورد بيحذّر لما $\rho$ التقديري يبقى 1 أو أكتر قبل التشغيل.

**Short oral version:** At $\rho \ge 1$ the queue has no steady state — with one analyst $\rho \approx 1.50$, waiting is 98.07 minutes and 4.1 alerts per shift are left pending; the drain timeout is what stops the run.

---

# Group 6 — Correlation, Escalation, TP / FP

## Q6.1 — What is correlation in this project, and how does grouping work?

**Strong answer:** Correlation groups raw alerts that probably describe the same underlying event so the analyst investigates once instead of many times. Two alerts can join the same group only if they share the same source and the same severity — the key $(u, s)$ — and arrive within a 10-minute window after the group's root alert. The first alert is the root, later matching alerts are children, the group closes at root time plus 10 minutes, and it is then submitted to the analyst queue as one incident. Its service time is the root's service time plus 2 minutes per child alert.

**شرح بالمصري:** الدمج بيجمع التنبيهات اللي غالبًا بتوصف نفس الحدث عشان المحلل يحقق مرة واحدة بدل مرات كتير. تنبيهين ممكن يبقوا في نفس المجموعة بس لو من نفس المصدر ونفس الخطورة — المفتاح $(u, s)$ — ووصلوا خلال 10 دقائق بعد التنبيه الأصلي. أول تنبيه هو الأصل، واللي بعده ولاد، والمجموعة بتتقفل بعد 10 دقائق من الأصل وبعدين تدخل الطابور كحادث واحد. ووقت خدمتها هو وقت خدمة الأصل زائد دقيقتين لكل تنبيه زيادة.

**Short oral version:** Alerts from the same source and severity within 10 minutes of the first one form one incident; the first is the root, the rest are children, and service is the root's time plus 2 minutes per child.

## Q6.2 — What did Scenario G find? Does correlation help or hurt?

**Strong answer:** Correlation is a trade-off, not a free win, at this load. It merges about 10% of raw alerts, so the compression ratio is $\kappa = 0.90$, queue waiting falls slightly from 8.07 to 7.03 minutes, and utilisation falls slightly from 0.710 to 0.677. But every group pays a correlation delay of up to 10 minutes, so total waiting rises from 8.07 to 16.52 minutes and mean response rises from 18.14 to 27.28 minutes, while the SLA rate is essentially unchanged at 1.73% versus 1.72%. At higher load or with a larger compression ratio the queue saving could outweigh the delay, but that is a sensitivity to test, not a conclusion from this run.

**شرح بالمصري:** الدمج مقايضة مش مكسب مجاني في الحمل ده. هو بيدمج حوالي 10% من التنبيهات، فمعامل الضغط $\kappa = 0.90$، وانتظار الطابور بينزل شوية من 8.07 لـ 7.03 دقيقة، والاستغلال من 0.710 لـ 0.677. بس كل مجموعة بتدفع تأخير دمج لحد 10 دقائق، فالانتظار الكلي بيزيد من 8.07 لـ 16.52 دقيقة، ومتوسط الاستجابة من 18.14 لـ 27.28 دقيقة، ونسبة الـ SLA زي ما هي تقريبًا 1.73% مقابل 1.72%. وفي حمل أعلى أو نسبة دمج أكبر، توفير الطابور ممكن يغلّب التأخير، بس ده حساسية لازم تتختبر، مش نتيجة من التشغيلة دي.

**Short oral version:** Correlation merges 10% of alerts and cuts queue waiting from 8.07 to 7.03 minutes, but the 10-minute grouping delay pushes total waiting to 16.52 and response to 27.28 minutes — a trade-off, not a free win.

## Q6.3 — Are merged alerts lost? How do you prove they are not?

**Strong answer:** No alert is ever lost: every raw alert belongs to exactly one incident, and the accounting identity $N^{raw} = N^{completed, raw} + N^{pending, raw}$ must hold in every replication. A merged child is completed at the same time as its incident, with its own response time measured from its own arrival. The test suite checks grouping, the window, group service time, delay, and accounting, and the validation report records that accounting passed on the baseline, correlation, and surge runs for seeds 1000, 1005, and 1010. If the identity failed, the run would be invalid and the test would fail.

**شرح بالمصري:** مفيش تنبيه بيضيع أبدًا: كل تنبيه خام بينتمي لحادث واحد بالظبط، ومعادلة المحاسبة $N^{raw} = N^{completed, raw} + N^{pending, raw}$ لازم تظبط في كل تكرار. والتنبيه المدموج بيخلص في نفس وقت الحادث بتاعه، وزمن استجابته بيتقاس من وصوله هو. والاختبارات بتتأكد من التجميع والنافذة ووقت خدمة المجموعة والتأخير والمحاسبة، وتقرير التحقق مسجّل إن المحاسبة نجحت في الوضع الأساسي والدمج والـ Surge للبذور 1000 و1005 و1010. ولو المعادلة فشلت، التشغيلة بتبقى باطلة والاختبار بيفشل.

**Short oral version:** No — every raw alert belongs to exactly one incident, merged children complete with their incident, and the identity generated = completed + pending is checked in every test run.

## Q6.4 — What is the difference between queue waiting, correlation delay, and response time?

**Strong answer:** Correlation delay $D^{corr}$ is the time an alert spends in the correlation buffer before reaching the analyst queue — up to 10 minutes, and the full 10 for the root. Queue waiting $W^q$ is the time from submission to the queue until service starts. Response time $R$ is the whole journey from arrival to completion: $R = D^{corr} + W^q + S$. They must be kept separate because the SLA in this project is measured on queue waiting only, so mixing correlation delay into it would blame analysts for a delay caused by the correlation buffer. That is why Scenario G reports queue waiting 7.03 minutes but total waiting 16.52 minutes.

**شرح بالمصري:** تأخير الدمج $D^{corr}$ هو الوقت اللي التنبيه بيقضيه في مخزن الدمج قبل ما يوصل لطابور المحللين — لحد 10 دقائق، و10 كاملة للأصل. وانتظار الطابور $W^q$ هو من دخول الطابور لحد بداية الخدمة. وزمن الاستجابة $R$ هو الرحلة كلها من الوصول للانتهاء: $R = D^{corr} + W^q + S$. ولازم يتفصلوا لأن الـ SLA هنا بتتقاس على انتظار الطابور بس، فلو خلطنا تأخير الدمج فيها هنلوم المحللين على تأخير سببه مخزن الدمج. وعشان كده السيناريو G بيقول انتظار الطابور 7.03 دقيقة بس الانتظار الكلي 16.52 دقيقة.

**Short oral version:** Correlation delay is buffer time before the queue, queue waiting is time in the queue, and response is arrival to completion — $R = D^{corr} + W^q + S$ — and the SLA uses queue waiting only.

## Q6.5 — What is escalation, and why does it not change priority?

**Strong answer:** Escalation is a logged flag only, defined by two rules: a Critical True Positive is always escalated, and any incident whose queue waiting exceeds 60 minutes is escalated. In the baseline there are on average 5.27 escalations per shift, and in the surge 30.83. It deliberately does not change queue priority, interrupt an investigation, or reroute the alert, because the project has one analyst pool and no senior tier; if escalation changed priority silently, the experiment could not tell whether a result came from the scheduling policy or from escalation. Priority is a scheduling decision made at submission from severity alone; escalation is a label recorded from the outcome.

**شرح بالمصري:** التصعيد مجرد علامة بتتسجل، بقاعدتين: أي حرج حقيقي بيتصعّد على طول، وأي حادث يستنى في الطابور أكتر من 60 دقيقة بيتصعّد. وفي الوضع الأساسي فيه في المتوسط 5.27 تصعيد في الوردية، وفي الـ Surge فيه 30.83. وهو عمدًا مش بيغيّر الأولوية ولا بيقطع تحقيق ولا بيحوّل التنبيه، لأن المشروع فيه مجموعة محللين واحدة ومفيش طبقة كبار؛ ولو التصعيد غيّر الأولوية في السر، التجربة مش هتعرف النتيجة جت من سياسة الجدولة ولا من التصعيد. فالأولوية قرار جدولة عند الدخول حسب الخطورة بس، والتصعيد مجرد علامة على النتيجة.

**Short oral version:** Escalation is only a flag — Critical TP, or waiting over 60 minutes, with 5.27 per baseline shift — and it never changes priority, because there is no senior tier and the policy effect must stay measurable.

## Q6.6 — What is a False Positive, and how much analyst time does it waste? (extra in this group)

**Strong answer:** A False Positive is an alert that fires on benign activity: the analyst must still investigate it, but there is no real incident behind it. In the baseline about 48% of alerts are FP (48.1% realised), yet FP alerts take only 25.4% of analyst busy time, because FP service is half TP service. That distinction is the key to Scenario F: FP alerts do waste time — at FP scale 1.5 they consume 43.0% of busy time — but removing them does not automatically make the system faster, because the alerts that replace them are TP alerts with longer service times.

**شرح بالمصري:** التنبيه الكاذب هو تنبيه بيشتغل على نشاط سليم: المحلل لازم يحقق فيه برضه، بس مفيش حادث حقيقي وراه. وفي الوضع الأساسي حوالي 48% من التنبيهات كاذبة، بس بتاخد 25.4% بس من وقت انشغال المحللين، لأن خدمة الكاذب نص خدمة الحقيقي. والفرق ده هو مفتاح السيناريو F: الكاذب بيضيّع وقت فعلًا — ومعامل 1.5 بياخد 43.0% من وقت الانشغال — بس إزالته مش بالضرورة بتسرّع النظام، لأن التنبيهات اللي هتحل محله حقيقية وخدمتها أطول.

**Short oral version:** A False Positive is a benign alert that still needs investigation; 48% of alerts are FP but only 25.4% of busy time, because FP service is half TP service.

---

# Group 7 — Validation: Little's Law, Erlang-C, M/M/c, Verification vs Validation

## Q7.1 — What is the difference between verification and validation?

**Strong answer:** Verification asks "did I build the model right?" — does the code implement the intended equations, ordering, and accounting? Validation asks "did I build the right model?" — does the model behave like the theory or the real system it represents? In this project, verification is the 66 Pytest tests, and validation is the analytical comparison against M/M/c theory plus Little's Law. A model can be verified but not validated (correct code, wrong assumptions), or validated in one special case but wrong elsewhere, so both are reported separately.

**شرح بالمصري:** التحقق من الكود بيسأل "هل بنيت النموذج صح؟" — يعني الكود بينفذ المعادلات والترتيب والمحاسبة اللي قصدناها؟ والتحقق من النموذج بيسأل "هل بنيت النموذج الصح؟" — يعني النموذج بيتصرف زي النظرية أو زي النظام الحقيقي؟ وعندنا التحقق من الكود هو 66 اختبار Pytest، والتحقق من النموذج هو المقارنة مع نظرية M/M/c وقانون ليتل. وممكن الكود يبقى صح والافتراضات غلط، أو النموذج يبقى صح في حالة خاصة وغلط في غيرها، فالاتنين بيتعرضوا منفصلين.

**Short oral version:** Verification is "did I build the model right?" — 66 passing tests; validation is "did I build the right model?" — comparison with M/M/c theory and Little's Law.

## Q7.2 — What is Little's Law, and what did it prove in your project?

**Strong answer:** Little's Law says $L^q = \lambda^{eff} \bar{W}^q$: the mean number waiting in the queue equals the effective arrival rate times the mean waiting time, and it holds very generally, without needing Poisson arrivals or exponential service. In this project the check used $\lambda^{eff} = N^{raw}/T^{end}$ over $[0, T^{end}]$, and the relative difference was below $10^{-6}$ — exact, because the queue integral is defined as the sum of waiting times divided by $T^{end}$. That proves the integral code is internally consistent, not that the waiting times themselves are correct; those come from the SimPy engine and the ordering tests.

**شرح بالمصري:** قانون ليتل بيقول $L^q = \lambda^{eff} \bar{W}^q$: متوسط العدد اللي مستني في الطابور يساوي معدل الوصول الفعّال مضروب في متوسط الانتظار، وده بيصح بشكل عام من غير ما يحتاج بواسون أو خدمة أسية. وعندنا الفحص استخدم $\lambda^{eff} = N^{raw}/T^{end}$، والفرق النسبي كان أقل من $10^{-6}$ — يعني مضبوط بالظبط، لأن تكامل الطابور متعرّف كمجموع أوقات الانتظار مقسوم على $T^{end}$. وده بيثبت إن كود التكامل متسق داخليًا، مش إن أوقات الانتظار نفسها صح؛ دي بتيجي من محرك SimPy واختبارات الترتيب.

**Short oral version:** Little's Law, $L^q = \lambda W^q$, held to under $10^{-6}$ in my runs — it proves the queue-integral code is consistent, not that the waiting times are right by themselves.

## Q7.3 — What is Erlang-C, and what is the worked example?

**Strong answer:** Erlang-C, $C(c, a)$, is the probability that an arriving alert must wait — that is, all $c$ analysts are busy — in an M/M/c queue with offered load $a = \lambda/\mu$. In the validation case $\lambda = 6$ per hour, mean service 10 minutes so $\mu = 6$ per hour, and $c = 2$, the offered load is $a = 1.0$ Erlang and $C(2, 1) = 1/3 \approx 0.333$. The test suite checks that value to an error below $10^{-9}$. From it, expected waiting is $E[W^q] = C(c,a)/(c\mu - \lambda) = 0.333/6$ hours $= 3.33$ minutes, and expected queue length is $E[L^q] = \lambda E[W^q] = 0.333$ incidents.

**شرح بالمصري:** إرلانج-C هو احتمال إن التنبيه اللي يوصل يضطر يستنى — يعني كل المحللين مشغولين — في طابور M/M/c بحمل $a = \lambda/\mu$. وفي حالة التحقق، $\lambda = 6$ في الساعة ومتوسط الخدمة 10 دقائق فـ $\mu = 6$ في الساعة و $c = 2$، الحمل $a = 1.0$ إرلانج و $C(2,1) = 1/3 \approx 0.333$. والاختبارات بتتأكد من القيمة دي بخطأ أقل من $10^{-9}$. ومنها متوسط الانتظار المتوقع 3.33 دقيقة، ومتوسط طول الطابور المتوقع 0.333 حادث.

**Short oral version:** Erlang-C is the probability all analysts are busy; in my validation case $C(2,1) = 1/3$, giving an expected waiting time of 3.33 minutes.

## Q7.4 — How did you validate the simulation against M/M/c theory?

**Strong answer:** I reduced the model to the theory's exact assumptions — one severity class, Poisson arrivals at $\lambda = 6$ per hour, exponential service with mean 10 minutes, FIFO, 2 analysts, no surge, no correlation — and compared the simulated mean waiting time with the theoretical 3.33 minutes from Q7.3. The analytical values (Erlang-C, $E[W^q]$, $E[L^q]$) pass to errors below $10^{-4}$, and the simulation-versus-theory check uses a deliberately loose band of 0.5 to 8.0 minutes over 5 replications of 8 hours. That band is wide because 5 short replications are noisy; a tighter validation would need a longer horizon or more replications, and the report states that as a limitation rather than hiding it.

**شرح بالمصري:** أنا قلّلت النموذج لافتراضات النظرية بالظبط — فئة واحدة، ووصول بواسون 6 في الساعة، وخدمة أسية بمتوسط 10 دقائق، و FIFO، ومحللين، ومن غير Surge ومن غير دمج — وقارنت متوسط الانتظار في المحاكاة مع 3.33 دقيقة النظرية. والقيم التحليلية بتعدّي بخطأ أقل من $10^{-4}$، وفحص المحاكاة مقابل النظرية بيستخدم نطاق واسع عمدًا من 0.5 لـ 8.0 دقائق على 5 تكرارات. والنطاق واسع لأن 5 تكرارات قصيرة فيها ضوضاء كتير، والتحقق الأدق محتاج أفق أطول أو تكرارات أكتر، والتقرير بيقول ده كقيد بدل ما يخبيه.

**Short oral version:** I ran the model reduced to one class, exponential service, $\lambda = 6$, 2 analysts, and compared it with the theoretical 3.33 minutes — the formulas pass exactly, and the simulation band is honestly wide at 0.5–8.0 minutes over 5 replications.

## Q7.5 — What does the M/M/c validation NOT prove?

**Strong answer:** It does not prove the full model is correct. M/M/c assumes exponential service, one class, FIFO, no surge, and no correlation, while the real model is lognormal, four classes, FIFO or priority, with surge and correlation. Agreement in that special case only shows the engine is not grossly wrong when reduced to the theory's assumptions. It says nothing about whether the lognormal parameters, the FP rates, the correlation window, or the SLA thresholds are realistic — those are synthetic assumptions, and no real SOC data was used to check them.

**شرح بالمصري:** التحقق ده مش بيثبت إن النموذج الكامل صح. الـ M/M/c بيفترض خدمة أسية وفئة واحدة و FIFO ومن غير Surge ومن غير دمج، بينما النموذج الحقيقي لوغ-نورمال و4 فئات و FIFO أو أولوية ومع Surge ودمج. والاتفاق في الحالة الخاصة دي بس بيورّي إن المحرك مش غلط بشكل فادح لما نقلّله لافتراضات النظرية. وهو مش بيقول حاجة عن واقعية معاملات اللوغ-نورمال أو نسب الكاذب أو نافذة الدمج أو حدود الـ SLA — دي كلها افتراضات اصطناعية، ومفيش بيانات SOC حقيقية اتستخدمت لفحصها.

**Short oral version:** M/M/c only validates the engine in one simplified special case; it proves nothing about the lognormal parameters, FP rates, or correlation window, which are all assumed.

## Q7.6 — How is mean queue length calculated, and why not a simple average of samples?

**Strong answer:** Mean queue length uses the time-weighted integral $L^q = (1/T^{end}) \int_0^{T^{end}} Q(t)\,dt$: queue length multiplied by how long it stayed at that length, summed and divided by total time. A simple average of occasional samples would depend on when the samples were taken and would be wrong if the queue changes quickly — for example, a queue of 5 for 30 minutes and 0 for 30 minutes has a true mean of 2.5, which sampling might miss entirely. The audit found and fixed a real bug here: sorting same-time events by queue value inflated the integral, and after fixing it to a stable sort by time only, Little's Law became exact to under $10^{-6}$.

**شرح بالمصري:** متوسط طول الطابور بيتحسب بالتكامل الموزون بالزمن: طول الطابور مضروب في المدة اللي فضل فيها على الطول ده، ويتجمع ويتقسم على الوقت الكلي. ومتوسط عينات عشوائية بسيط كان هيعتمد على إمتى أخدنا العينات وهيغلط لو الطابور بيتغير بسرعة — مثلًا طابور 5 لمدة نص ساعة وصفر لمدة نص ساعة متوسطه الحقيقي 2.5، والعينات ممكن تفوّته تمامًا. والمراجعة لقت وصلّحت خطأ حقيقي هنا: ترتيب أحداث نفس اللحظة حسب قيمة الطابور كان بيكبّر التكامل، وبعد تصليحه لترتيب ثابت حسب الوقت بس، قانون ليتل بقى مضبوط لأقل من $10^{-6}$.

**Short oral version:** Mean queue length is the time-weighted integral of $Q(t)$, not a sample average — sampling would miss short spikes, and fixing the same-time sorting bug is what made Little's Law exact.

---

# Group 8 — Statistics: 30 Replications, Confidence Intervals, Bootstrap

## Q8.1 — Why 30 replications? Why not one run, or 100?

**Strong answer:** One run is one sample from a random process: arrival times, severities, verdicts, and service times are all random, so a single shift could give 7 minutes or 17 minutes of Critical waiting by luck alone. Thirty replications give a mean with a standard error of $SD/\sqrt{30}$, which is small enough to compare scenarios — for example, baseline waiting is 8.07 minutes with a 95% CI of [6.26, 9.87] — while still running in reasonable time. One hundred replications would narrow the intervals further, but the project judged 30 the standard compromise for a student project, and the model document sets 20 as the minimum for any reported scenario.

**شرح بالمصري:** تشغيلة واحدة هي عينة واحدة من عملية عشوائية: أوقات الوصول والخطورة والحكم والخدمة كلها عشوائية، فوردية واحدة ممكن تطلع انتظار حرج 7 دقائق أو 17 دقيقة بالحظ بس. و30 تكرار بيدّوا متوسط بخطأ معياري $SD/\sqrt{30}$، صغير كفاية لمقارنة السيناريوهات — مثلًا انتظار الأساس 8.07 دقيقة بفترة ثقة [6.26, 9.87] — وفي نفس الوقت وقت التشغيل معقول. و100 تكرار كانت هتضيّق الفترات أكتر، بس المشروع شاف إن 30 هي الوسط القياسي لمشروع طلابي، والمستند بيحط 20 كحد أدنى لأي سيناريو بيتعرض.

**Short oral version:** One run is luck; 30 replications shrink the standard error enough to compare scenarios — baseline waiting 8.07 minutes, CI [6.26, 9.87] — and 20 is the stated minimum.

## Q8.2 — What is the confidence interval formula, and what does it mean?

**Strong answer:** The 95% confidence interval is $\bar{Y} \pm t_{0.975,29} \times s_Y/\sqrt{30}$, where $\bar{Y}$ is the mean over 30 replications, $s_Y$ is the sample standard deviation, and $t_{0.975,29} \approx 2.045$ is the $t$-critical value with 29 degrees of freedom. It means that if the experiment were repeated many times, about 95% of such intervals would contain the true mean; it is a statement about the procedure, not a 95% probability that this particular interval contains the truth. The $t$-distribution is used instead of the normal $z = 1.96$ because 30 is modest and $s_Y$ is estimated from the data.

**شرح بالمصري:** فترة الثقة 95% هي $\bar{Y} \pm t_{0.975,29} \times s_Y/\sqrt{30}$، حيث $\bar{Y}$ هو متوسط الـ 30 تكرار، و $s_Y$ الانحراف المعياري، و $t \approx 2.045$ بدرجات حرية 29. ومعناها إننا لو كررنا التجربة مرات كتير، حوالي 95% من الفترات اللي زي دي هتحتوي المتوسط الحقيقي؛ وده كلام عن الإجراء مش احتمال 95% إن الفترة دي بالذات فيها الحقيقة. وبنستخدم توزيع $t$ بدل الطبيعي $z = 1.96$ لأن 30 عدد متواضع و $s_Y$ متقدّر من البيانات.

**Short oral version:** The 95% CI is mean $\pm$ $t$ × SD/$\sqrt{30}$ with $t \approx 2.045$ — over many repeats, about 95% of such intervals contain the true mean.

## Q8.3 — What is a negative lower bound in a confidence interval, and is a negative waiting time real?

**Strong answer:** No — a negative waiting time is impossible, and a negative lower bound is a known limitation of the symmetric $t$-interval for a non-negative metric whose mean is near zero and whose standard deviation is large relative to it. The clearest case is Critical waiting with 5 analysts: mean 0.02 minutes, $t$-CI [−0.02, 0.06]. The correct response is to report the bootstrap interval instead — here [0.00, 0.06] minutes — and never to report a negative waiting time. With 30 replications all other $t$-CIs in the final results are non-negative; the problem appeared mainly with 5 replications in the earlier run.

**شرح بالمصري:** لأ، وقت انتظار سالب مستحيل، والحد الأدنى السالب هو قيد معروف في فترة $t$ المتماثلة لمقياس غير سالب متوسطه قريب من الصفر وانحرافه المعياري كبير بالنسبة له. أوضح مثال انتظار الحرج مع 5 محللين: المتوسط 0.02 دقيقة وفترة $t$ هي [−0.02, 0.06]. والرد الصح إننا نعرض فترة البوتستراب بدلها — هنا [0.00, 0.06] دقيقة — ومنعرضش أبدًا وقت انتظار سالب. ومع 30 تكرار كل فترات $t$ التانية في النتائج النهائية غير سالبة، والمشكلة ظهرت أساسًا مع 5 تكرارات في التشغيلة الأقدم.

**Short oral version:** No — a negative bound is an artefact of the symmetric $t$-interval near zero; for 5 analysts I report the bootstrap CI [0.00, 0.06] minutes and never a negative waiting time.

## Q8.4 — What is the bootstrap confidence interval, and why is it reported alongside the t-interval?

**Strong answer:** The bootstrap interval is built by resampling the 30 per-replication values with replacement 2,000 times, computing the mean of each resample, and taking the 2.5th and 97.5th percentiles of those means. It makes no normality assumption and, because it resamples non-negative values, its lower bound can never go below zero. It is reported as a supplementary column in every summary CSV: for example, baseline mean waiting has a $t$-CI of [6.26, 9.87] and a bootstrap CI of [6.45, 9.83] minutes — nearly identical, which increases confidence in the $t$-interval where the two agree and gives a safe alternative where they do not.

**شرح بالمصري:** فترة البوتستراب بتتبني بإعادة سحب قيم الـ 30 تكرار مع الإرجاع 2000 مرة، وحساب متوسط كل سحبة، وأخذ المئين 2.5 و97.5 من المتوسطات دي. وهي مش بتفترض التوزيع الطبيعي، ولأنها بتسحب قيم غير سالبة، حدها الأدنى مش بينزل تحت الصفر أبدًا. وبتتعرض كعمود إضافي في كل ملف ملخص: مثلًا انتظار الأساس فترة $t$ بتاعته [6.26, 9.87] والبوتستراب [6.45, 9.83] دقيقة — شبه متطابقين، وده بيزوّد الثقة في فترة $t$ لما يتفقوا، وبيدّي بديل آمن لما يختلفوا.

**Short oral version:** Bootstrap resamples the 30 values 2,000 times and takes the middle 95% of resampled means; it never goes negative, and for the baseline it gives [6.45, 9.83], nearly identical to the $t$-interval.

## Q8.5 — What are paired seeds / common random numbers, and when do they stop helping?

**Strong answer:** Common random numbers means using the same seed for the same replication index $m$ across scenarios — replication 7 of FIFO and replication 7 of Priority use seed 1007 — so both scenarios see the same arrival pattern, severities, and service draws as far as generator order allows. Shared luck then cancels in the difference, so a small real effect becomes visible with fewer replications. It stops helping when the scenarios generate different numbers of draws: in the surge the streams drift out of sync after the surge takes effect, and in correlation the grouping changes the draw order, so the report states where CRN was used and treats the surge comparison with caution.

**شرح بالمصري:** الأرقام العشوائية المشتركة يعني نستخدم نفس البذرة لنفس رقم التكرار عبر السيناريوهات — التكرار 7 في FIFO والتكرار 7 في الأولوية بيستخدموا البذرة 1007 — فالسيناريوهين بيشوفوا نفس نمط الوصول والخطورة والخدمة على قد ما ترتيب المولّد يسمح. والحظ المشترك بيتلغي في الفرق، فأثر حقيقي صغير بيبان بتكرارات أقل. وبيبطل ينفع لما السيناريوهات تولّد عدد سحبات مختلف: في الـ Surge التدفقات بتخرج عن التزامن بعد ما الـ Surge يشتغل، وفي الدمج التجميع بيغيّر ترتيب السحبات، فالتقرير بيقول فين استخدمناها وبيتعامل مع مقارنة الـ Surge بحذر.

**Short oral version:** Paired seeds give both scenarios the same random draws, so shared luck cancels in the difference — but the streams drift apart in the surge and correlation cases, so those comparisons are treated with caution.

---

# Group 9 — Experiments A–H and Results

## Q9.1 — Scenario A: what is the baseline, and what does it show?

**Strong answer:** Scenario A is 2 analysts, FIFO, 9 alerts per hour, 8 hours, lognormal service with $\sigma = 0.6$, no surge, no correlation. Over 30 replications it gives mean queue waiting 8.07 minutes [6.26, 9.87], Critical waiting 7.78 minutes, Critical p95 18.56 minutes, mean response 18.14 minutes, mean queue length 1.16, maximum queue 6.83, utilisation 0.710, throughput 8.77 raw alerts per hour, 1.23 SLA violations per shift (1.72%), 5.27 escalations, FP busy share 25.4%, and zero pending alerts. The system is stable ($\rho \approx 0.75$ theory, $U \approx 0.71$ realised) and meets the Critical SLA target on average, with a small but non-zero violation rate.

**شرح بالمصري:** السيناريو A هو محللين و FIFO و9 تنبيهات في الساعة و8 ساعات وخدمة لوغ-نورمال $\sigma = 0.6$ ومن غير Surge ومن غير دمج. وعلى 30 تكرار بيدّي متوسط انتظار 8.07 دقيقة، والحرج 7.78، والـ p95 للحرج 18.56، ومتوسط الاستجابة 18.14، ومتوسط الطابور 1.16، وأقصى طابور 6.83، والاستغلال 0.710، والإنتاجية 8.77 تنبيه في الساعة، و1.23 مخالفة SLA في الوردية (1.72%)، و5.27 تصعيد، ونسبة انشغال الكاذب 25.4%، وصفر معلّقين. والنظام مستقر ($\rho \approx 0.75$ نظريًا و $U \approx 0.71$ فعليًا) وبيحقق هدف الـ SLA للحرج في المتوسط، مع نسبة مخالفات صغيرة بس مش صفر.

**Short oral version:** Baseline A — 2 analysts, FIFO — waits 8.07 minutes overall and 7.78 for Critical, utilisation 0.710, SLA violations 1.72%, zero pending: stable, with a small violation rate.

## Q9.2 — Scenario B: how bad is the surge, really?

**Strong answer:** The surge (2.5×, minutes 120–180) raises mean queue waiting from 8.07 to 42.33 minutes, Critical waiting from 7.78 to 42.79 minutes, Critical p95 to 79.55 minutes, mean response from 18.14 to 52.99 minutes, mean queue length from 1.16 to 6.72, maximum queue from 6.83 to 17.33, utilisation from 0.710 to 0.848, and SLA violations from 1.23 to 12.43 per shift (14.32%). Under FIFO the surge hits Critical alerts as hard as any other severity — Critical waiting 42.79 is essentially the overall mean 42.33 — and that is exactly the cost of the FIFO baseline that Scenario D measures against. Escalations jump from 5.27 to 30.83 per shift, and there are still zero pending alerts because the system recovers after the surge.

**شرح بالمصري:** الـ Surge (2.5× من الدقيقة 120 لـ 180) بيرفع متوسط الانتظار من 8.07 لـ 42.33 دقيقة، والحرج من 7.78 لـ 42.79، والـ p95 للحرج لـ 79.55، ومتوسط الاستجابة من 18.14 لـ 52.99، ومتوسط الطابور من 1.16 لـ 6.72، وأقصى طابور من 6.83 لـ 17.33، والاستغلال من 0.710 لـ 0.848، ومخالفات الـ SLA من 1.23 لـ 12.43 في الوردية (14.32%). وتحت FIFO الـ Surge بيضرب الحرج زي أي خطورة تانية — انتظار الحرج 42.79 هو تقريبًا المتوسط الكلي 42.33 — وده بالظبط تمن الـ FIFO اللي السيناريو D بيقيسه. والتصعيدات بتنط من 5.27 لـ 30.83 في الوردية، ولسه صفر معلّقين لأن النظام بيتعافى بعد الـ Surge.

**Short oral version:** The surge pushes waiting from 8.07 to 42.33 minutes, Critical to 42.79, SLA violations to 14.32%, and escalations to 30.83 per shift — and under FIFO Critical suffers just as much as everyone else.

## Q9.3 — Scenario C: how does staffing change performance?

**Strong answer:** Staffing shows strong diminishing returns. Mean queue waiting is 98.07 minutes with 1 analyst (utilisation 0.970, SLA rate 22.09%, 4.1 pending per shift), 8.07 with 2, 1.39 with 3, 0.19 with 4, and 0.01 with 5. The gain from 1 to 2 analysts is enormous, from 2 to 3 is large, and after 3 there is almost nothing left to gain because mean response is already dominated by service time (about 10 minutes) at 3 analysts. One analyst is unstable in practice ($\rho \approx 1.50$), and the report's conclusion is that 2 analysts are the minimum viable staffing and 3 is comfortable, while 4 and 5 buy almost no waiting improvement.

**شرح بالمصري:** التوظيف بيورّي عائد متناقص قوي. متوسط الانتظار 98.07 دقيقة مع محلل واحد (استغلال 0.970 ونسبة SLA 22.09% و4.1 معلّق في الوردية)، و8.07 مع اتنين، و1.39 مع تلاتة، و0.19 مع أربعة، و0.01 مع خمسة. والمكسب من 1 لـ 2 ضخم، ومن 2 لـ 3 كبير، وبعد 3 مفيش حاجة تذكر تتكسب لأن متوسط الاستجابة بقى محكوم بوقت الخدمة (حوالي 10 دقائق) عند 3 محللين. ومحلل واحد غير مستقر عمليًا ($\rho \approx 1.50$)، وخلاصة التقرير إن محللين هما الحد الأدنى الممكن و3 مريح، و4 و5 مش بيشتروا تحسن يذكر في الانتظار.

**Short oral version:** Waiting is 98.07 minutes with 1 analyst, 8.07 with 2, 1.39 with 3, then 0.19 and 0.01 — huge gains to 3 analysts, almost nothing after.

## Q9.4 — Scenario E: why does waiting explode when the arrival rate rises?

**Strong answer:** Waiting grows non-linearly with load, as queueing theory predicts: at 6 alerts per hour waiting is 3.33 minutes (utilisation 0.494, SLA 0.52%), at 9 it is 8.07 (0.710, 1.72%), at 12 it is 26.78 (0.870, 6.30%), and at 15 it is 71.96 minutes (0.957, 18.11%, 0.6 pending). At 12 per hour the system is at the stability edge ($\rho \approx 1.00$), so random variation has a very large effect; at 15 it is unstable in practice ($\rho \approx 1.25$). The lesson is that a 67% increase in arrivals from 9 to 15 produces almost a nine-fold increase in waiting, because the queue amplifies load near saturation.

**شرح بالمصري:** الانتظار بيكبر بشكل غير خطي مع الحمل زي ما نظرية الطوابير بتتوقع: مع 6 تنبيهات في الساعة الانتظار 3.33 دقيقة (استغلال 0.494 و SLA 0.52%)، ومع 9 بيبقى 8.07 (0.710 و1.72%)، ومع 12 بيبقى 26.78 (0.870 و6.30%)، ومع 15 بيبقى 71.96 دقيقة (0.957 و18.11% و0.6 معلّق). وعند 12 في الساعة النظام على حافة الاستقرار ($\rho \approx 1.00$)، فالعشوائية بيبقى لها أثر كبير أوي؛ وعند 15 هو غير مستقر عمليًا ($\rho \approx 1.25$). والدرس إن زيادة الوصول 67% من 9 لـ 15 بتطلع زيادة في الانتظار حوالي 9 أضعاف، لأن الطابور بيضخّم الحمل قرب التشبع.

**Short oral version:** Waiting is 3.33 minutes at 6 per hour, 8.07 at 9, 26.78 at 12, and 71.96 at 15 — non-linear growth near saturation, with 12 at the stability edge.

## Q9.5 — Scenario F: why does a LOWER false-positive rate make waiting LONGER?

**Strong answer:** This is the most counter-intuitive result in the project, and the mechanism is in the model: FP mean service is half TP mean service, so a lower FP rate means more TP alerts, a longer mean service time, and higher utilisation. At FP scale 0.5 the overall FP rate is 24.0%, mean service is 11.53 minutes, utilisation is 0.803, and waiting is 16.15 minutes; at scale 1.0 the FP rate is 48.1%, waiting is 8.07; at scale 1.5 the FP rate is 71.2%, mean service is 8.96 minutes, utilisation is 0.642, and waiting is 6.10 minutes. FP alerts still waste time — 43.0% of busy time at scale 1.5 versus 10.6% at scale 0.5 — but the net effect on waiting is measured here, not assumed, and it runs opposite to the naive expectation.

**شرح بالمصري:** دي أكتر نتيجة عكس المتوقع في المشروع، والآلية في النموذج نفسه: خدمة الكاذب نص خدمة الحقيقي، فنسبة كاذب أقل معناها تنبيهات حقيقية أكتر ومتوسط خدمة أطول واستغلال أعلى. ومع معامل 0.5 نسبة الكاذب الكلية 24.0% ومتوسط الخدمة 11.53 دقيقة والاستغلال 0.803 والانتظار 16.15 دقيقة؛ ومع معامل 1.0 نسبة الكاذب 48.1% والانتظار 8.07؛ ومع معامل 1.5 نسبة الكاذب 71.2% ومتوسط الخدمة 8.96 دقيقة والاستغلال 0.642 والانتظار 6.10 دقائق. والكاذب لسه بيضيّع وقت — 43.0% من وقت الانشغال مع معامل 1.5 مقابل 10.6% مع 0.5 — بس الأثر الصافي على الانتظار متقاس هنا مش مفترض، وهو عكس التوقع الساذج.

**Short oral version:** Lower FP means more true positives, longer mean service (11.53 vs 8.96 minutes) and higher utilisation, so waiting rises from 6.10 to 16.15 minutes — FP waste is real, but TP work is longer.

## Q9.6 — Which experiment surprised you most, and what did you learn from it?

**Strong answer:** Scenario F surprised me most, because I expected fewer false positives to help and they made waiting worse, for the service-time reason in Q9.5. Scenario G was the second surprise: I expected correlation to help clearly, but it only cut queue waiting from 8.07 to 7.03 minutes while pushing total waiting to 16.52 minutes because of the 10-minute grouping delay. The lesson from both is the same: in queueing, the effect you measure is the net of two opposing mechanisms, and a simulation earns its keep precisely where intuition points the wrong way.

**شرح بالمصري:** السيناريو F فاجأني أكتر، لأني توقعت إن كاذب أقل يساعد، بس هو زوّد الانتظار لسبب وقت الخدمة اللي في السؤال اللي فات. والسيناريو G كان تاني مفاجأة: توقعت الدمج يساعد بوضوح، بس هو قلّل انتظار الطابور من 8.07 لـ 7.03 دقيقة بس، بينما زوّد الانتظار الكلي لـ 16.52 دقيقة بسبب تأخير التجميع 10 دقائق. والدرس من الاتنين واحد: في الطوابير الأثر اللي بتقيسه هو محصلة آليتين متعاكستين، والمحاكاة بتستاهل بالظبط في المكان اللي الحدس فيه بيغلط.

**Short oral version:** Scenario F — fewer false positives made waiting worse — and Scenario G — correlation's delay outweighed its queue saving — both taught me that queueing effects are nets of opposing mechanisms.

---

# Group 10 — Optimisation & Cost

## Q10.1 — How is total cost calculated?

**Strong answer:** Total cost per replication is $C^{total} = c \times w \times H^{op} + p^{pen} \times V$, where $c$ is analysts, $w = \$30$ per hour per analyst, $H^{op} = 8$ hours, $p^{pen} = \$200$ per SLA violation, and $V$ is the SLA violation count in that replication. Salary is therefore $240 per analyst per shift — $480 for 2 analysts, $720 for 3 — and the penalty is $200 times the mean violation count. The optimisation reports the mean total cost over 30 replications, so it uses expected costs across replications, applied consistently to all ten configurations.

**شرح بالمصري:** التكلفة الكلية لكل تكرار هي $C^{total} = c \times w \times H^{op} + p^{pen} \times V$، حيث $c$ عدد المحللين و $w = 30$ دولار في الساعة و $H^{op} = 8$ ساعات و $p^{pen} = 200$ دولار لكل مخالفة و $V$ عدد المخالفات في التكرار ده. فالأجر 240 دولار لكل محلل في الوردية — 480 لمحللين و720 لتلاتة — والغرامة 200 دولار مضروبة في متوسط عدد المخالفات. والتحسين بيعرض متوسط التكلفة الكلية على 30 تكرار، يعني بيستخدم التكاليف المتوقعة عبر التكرارات، وبنفس الطريقة لكل التشكيلات العشرة.

**Short oral version:** Total cost is salary — $240 per analyst per shift — plus $200 per SLA violation, averaged over 30 replications for all ten configurations.

## Q10.2 — What are the feasibility constraints, and which configurations pass?

**Strong answer:** A configuration is feasible only if all four constraints hold on replication means: F1, mean Critical waiting $\le 15$ minutes; F2, overall SLA violation rate $\le 5\%$; F3, utilisation $\le 0.85$; and F4, mean pending raw alerts $\le 2$. Eight of the ten configurations pass. The two that fail are both 1-analyst configurations: 1 analyst FIFO fails all four (Critical 99.11 minutes, SLA 22.09%, utilisation 0.970, pending 4.1), and 1 analyst Priority fails F2, F3, and F4 (Critical 13.46 minutes passes F1, but SLA 26.70%, utilisation 0.969, pending 11.4). Every configuration with 2 or more analysts is feasible.

**شرح بالمصري:** التشكيلة ممكنة بس لو كل الشروط الأربعة اتحققت على متوسطات التكرارات: F1 متوسط انتظار الحرج ≤ 15 دقيقة، و F2 نسبة مخالفات الـ SLA الكلية ≤ 5%، و F3 الاستغلال ≤ 0.85، و F4 متوسط المعلّقين ≤ 2. وتمانية من العشر تشكيلات بيعدّوا. والاتنين اللي بيفشلوا هما تشكيلتا المحلل الواحد: محلل واحد FIFO بيفشل في الأربعة (حرج 99.11 دقيقة و SLA 22.09% واستغلال 0.970 ومعلّقين 4.1)، ومحلل واحد أولوية بيفشل في F2 و F3 و F4 (الحرج 13.46 دقيقة بيعدّي F1، بس SLA 26.70% واستغلال 0.969 ومعلّقين 11.4). وكل تشكيلة بمحللين أو أكتر ممكنة.

**Short oral version:** Feasible means Critical waiting ≤ 15 minutes, SLA rate ≤ 5%, utilisation ≤ 0.85, and pending ≤ 2 — eight of ten pass; only the two 1-analyst configurations fail.

## Q10.3 — What is the cheapest feasible configuration, and why is it not 2 analysts FIFO?

**Strong answer:** The cheapest feasible configuration among the ten tested is 2 analysts with severity-priority, at a mean total cost of $513: $480 salary plus $200 × 0.17 mean violations ≈ $33 penalty. Two analysts FIFO costs $727 ($480 salary plus $200 × 1.23 ≈ $247 penalty), so Priority saves about $213 in expected penalties for no extra salary. Priority is cheaper here only because the cost model penalises SLA violations and does not penalise the extra Low waiting it causes; if Low waiting were penalised, the ranking could change, and the report states that limitation.

**شرح بالمصري:** أرخص تشكيلة ممكنة من العشرة اللي جرّبناهم هي محللين مع الأولوية، بتكلفة متوسطة 513 دولار: 480 أجر زائد 200 × 0.17 مخالفة ≈ 33 غرامة. ومحللين مع FIFO بتكلف 727 دولار (480 أجر زائد 200 × 1.23 ≈ 247 غرامة)، فالأولوية بتوفّر حوالي 213 دولار غرامات متوقعة من غير أجر زيادة. والأولوية أرخص هنا بس لأن نموذج التكلفة بيعاقب مخالفات الـ SLA ومش بيعاقب الانتظار الزيادة للمنخفض؛ ولو انتظار المنخفض اتعاقب، الترتيب ممكن يتغير، والتقرير بيقول القيد ده.

**Short oral version:** Two analysts with Priority at $513 — $480 salary plus about $33 in penalties — beats 2 FIFO at $727 because Priority cuts violations from 1.23 to 0.17 per shift at no extra salary.

## Q10.4 — Why do 2 analysts FIFO ($727) and 3 analysts FIFO ($720) cost almost the same?

**Strong answer:** Because the two cost components move in opposite directions: adding the third analyst costs $240 more in salary ($720 versus $480), but it cuts mean SLA violations from 1.23 to 0.00 per shift, saving about $247 in expected penalties. The two effects almost exactly cancel, leaving a $7 difference. That difference is smaller than the sampling variation across replications, so with different seeds or a different penalty the ranking of those two could flip; the robust conclusion is that 2 and 3 analysts under either policy are all feasible and close in cost, while 1 analyst is not feasible at all.

**شرح بالمصري:** لأن جزأي التكلفة بيتحركوا في اتجاهين عكس بعض: المحلل التالت بيزوّد الأجر 240 دولار (720 مقابل 480)، بس بيقلّل متوسط مخالفات الـ SLA من 1.23 لـ 0.00 في الوردية، فبيوفّر حوالي 247 دولار غرامات متوقعة. والأثرين بيلغوا بعض تقريبًا، فالفرق 7 دولار بس. والفرق ده أصغر من التباين بين التكرارات، فمع بذور مختلفة أو غرامة مختلفة ترتيب الاتنين ممكن يتقلب؛ والخلاصة القوية إن محللين و3 محللين بأي سياسة كلهم ممكنين وقريبين في التكلفة، بينما محلل واحد مش ممكن خالص.

**Short oral version:** The third analyst costs $240 more in salary but saves about $247 in penalties, so 2 FIFO ($727) and 3 FIFO ($720) differ by only $7 — a difference smaller than sampling variation.

## Q10.5 — Is this a proven global optimum?

**Strong answer:** No, and the project never claims it is. The result is the best feasible configuration among the ten tested alternatives — 5 staffing levels × 2 policies — evaluated by mean cost over 30 replications. It is not a global optimum because staffing is integer, only two policies were tested, and arrival rate, FP rate, correlation, and the cost parameters were all fixed in Scenario H. A different penalty, for example, could change the ranking, and a configuration outside the tested set (such as a mixed-skill team or a different threshold) was never evaluated. The correct wording, used everywhere in the report, is "cheapest feasible among the tested alternatives".

**شرح بالمصري:** لأ، والمشروع مش بيدّعي ده أبدًا. النتيجة هي أحسن تشكيلة ممكنة من العشر بدائل اللي جرّبناهم — 5 أعداد محللين × سياستين — ومتقيّمة بمتوسط التكلفة على 30 تكرار. وهي مش أمثلية عالمية لأن التوظيف عدد صحيح، وسياستين بس اتجربوا، ومعدل الوصول ونسبة الكاذب والدمج ومعاملات التكلفة كلها ثابتة في السيناريو H. وغرامة مختلفة مثلًا ممكن تغيّر الترتيب، وتشكيلة بره المجموعة اللي اتجربت (زي فريق بمهارات مختلطة أو حد مختلف) متقيّمتش أصلًا. والصياغة الصح، المستخدمة في كل التقرير، هي "أرخص تشكيلة ممكنة من البدائل اللي اتجربت".

**Short oral version:** No — it is the cheapest feasible configuration among the ten tested, not a proven global optimum; only two policies and five staffing levels were evaluated.

---

# Group 11 — Limitations & Future Work

## Q11.1 — What are the biggest limitations of this project?

**Strong answer:** The biggest limitation is that every parameter is synthetic: no real SOC data was used, so the results are illustrative, not operational advice for a real SOC. The model also assumes identical analysts, unlimited queue capacity, independent sources and severities, no warm-up deletion (the system starts empty), and escalation as a flag only with no senior tier. On the validation side, the M/M/c simulation-versus-theory band is wide (0.5–8.0 minutes over 5 replications), and the dashboard comparison buttons were verified by code and by the functions they call, not by clicking every button in a live browser session.

**شرح بالمصري:** أكبر قيد إن كل المعاملات اصطناعية: مفيش بيانات SOC حقيقية اتستخدمت، فالنتائج توضيحية مش نصيحة تشغيلية لـ SOC حقيقي. والنموذج كمان بيفترض محللين متطابقين، وطابور بلا حد، ومصادر وخطورة مستقلة، ومن غير حذف فترة إحماء (النظام بيبدأ فاضي)، والتصعيد مجرد علامة من غير طبقة كبار. وعلى ناحية التحقق، نطاق المحاكاة مقابل النظرية واسع (0.5–8.0 دقيقة على 5 تكرارات)، وأزرار المقارنة في الداشبورد اتفحصت بالكود وبالدوال اللي بتستدعيها، مش بالضغط على كل زرار في جلسة متصفح حية.

**Short oral version:** All parameters are synthetic with no real SOC data; analysts are identical, the queue is unlimited, there is no warm-up deletion and no senior tier — and the M/M/c validation band is honestly wide.

## Q11.2 — Why is "no warm-up deletion" a limitation, and how big is it?

**Strong answer:** The system starts empty and idle at $t = 0$ and all time from zero is included in the metrics, but a real SOC never starts empty — at the start of a shift there is already a queue. The empty start makes the first minutes optimistic, because early alerts find free analysts. The effect is small over an 8-hour shift, which is why the project accepts it and lists it as Assumption A7, but a future version should add a warm-up period and delete it from the metrics, with a justification for the warm-up length.

**شرح بالمصري:** النظام بيبدأ فاضي وفاضي تمامًا عند $t = 0$ وكل الوقت من الصفر بيدخل في المقاييس، بس SOC حقيقي مش بيبدأ فاضي أبدًا — في بداية الوردية فيه طابور موجود أصلًا. والبداية الفاضية بتخلي الدقائق الأولى متفائلة، لأن التنبيهات الأولى بتلاقي محللين فاضيين. والأثر صغير على وردية 8 ساعات، وعشان كده المشروع قابله وسجّله كافتراض A7، بس نسخة مستقبلية لازم تضيف فترة إحماء وتحذفها من المقاييس، مع تبرير لطولها.

**Short oral version:** The run starts empty, so early alerts find free analysts; the bias is small over 8 hours, but a future version should add and delete a warm-up period.

## Q11.3 — What would you do next if you had more time?

**Strong answer:** First, I would tighten the M/M/c validation with a longer horizon or more replications so the 0.5–8.0 minute band becomes a real test instead of a loose one. Second, I would test the sensitivities the report flags as open: correlation at higher load, the optimisation at penalties of $100 and $400, and a warm-up period. Third, I would add the realism the boundary currently excludes — analyst skill levels, a finite queue with a drop rule, a senior escalation tier, and time-of-day arrival rates — one at a time, so each addition can be tested against the current baseline. Replacing synthetic parameters with anonymised real data, with permission, would be the last step, not the first.

**شرح بالمصري:** أولًا كنت هشدّد التحقق بـ M/M/c بأفق أطول أو تكرارات أكتر عشان النطاق 0.5–8.0 دقيقة يبقى اختبار حقيقي مش واسع. ثانيًا كنت هختبر الحساسيات اللي التقرير سايبها مفتوحة: الدمج في حمل أعلى، والتحسين بغرامات 100 و400 دولار، وفترة إحماء. ثالثًا كنت هضيف الواقعية اللي الحدود مستبعداها — مستويات مهارة المحللين وطابور محدود بقاعدة إسقاط وطبقة تصعيد عليا ومعدلات وصول حسب وقت اليوم — واحدة واحدة، عشان كل إضافة تتختبر مقابل الأساس الحالي. واستبدال المعاملات الاصطناعية ببيانات حقيقية مجهّلة، بإذن، هيبقى آخر خطوة مش أول خطوة.

**Short oral version:** Tighten the M/M/c validation, test correlation at higher load and penalties of $100/$400, then add skill levels, a finite queue, and a senior tier one at a time.

## Q11.4 — Can a real SOC use your numbers to decide how many analysts to hire?

**Strong answer:** No — and saying so is part of defending the project, not a weakness in it. The numbers answer the question "given these assumptions, how do staffing and policy change waiting, SLA, and cost inside the model?" They cannot answer how many analysts a real SOC needs, what a real SLA should be, or what a real FP rate is, because every parameter was chosen to make the system stable at 2 analysts and unstable at 1 for teaching purposes. A real SOC would need its own arrival rates, service times, and costs measured from its own data, and then this same simulation structure could be re-run with those values.

**شرح بالمصري:** لأ، وقول ده جزء من الدفاع عن المشروع مش ضعف فيه. الأرقام بتجاوب على سؤال "في ظل الافتراضات دي، تغيير عدد المحللين والسياسة بيغيّر الانتظار والـ SLA والتكلفة إزاي جوه النموذج؟" وهي مش بتجاوب على كام محلل SOC حقيقي محتاج، أو الـ SLA الحقيقي المفروض يبقى كام، أو نسبة الكاذب الحقيقية كام، لأن كل معامل اتختار عشان النظام يبقى مستقر بمحللين وغير مستقر بواحد لأغراض تعليمية. و SOC حقيقي محتاج معدلات وصول وأوقات خدمة وتكاليف مقاسة من بياناته هو، وبعدين نفس بنية المحاكاة دي ممكن تتشغّل بالقيم دي.

**Short oral version:** No — the results describe the model under synthetic assumptions, not a real SOC; a real SOC would need its own measured rates and times fed into this same structure.

---

# Group 12 — Tricky / Follow-Up Questions an Examiner Would Ask

## Q12.1 — If Priority is cheaper and better for Critical alerts, why is the baseline FIFO at all?

**Strong answer:** The baseline is a reference for comparison, not a recommendation. FIFO is the fair, neutral starting point: it treats every severity equally, it is the simplest policy to explain and validate, and it is the policy against which the cost of prioritising Critical alerts — longer Low waiting, higher overall waiting — can be measured. Choosing Priority as the baseline would have hidden that trade-off, because there would have been no neutral case to compare it with. The project did in fact change the baseline from Priority to FIFO during the audit (bug B1) precisely so the comparison would be honest, and the earlier 5-replication Priority-baseline results were preserved separately and must not be cited as baseline results.

**شرح بالمصري:** الوضع الأساسي مرجع للمقارنة مش توصية. الـ FIFO هو نقطة البداية العادلة والمحايدة: بيعامل كل الخطورة بالتساوي، وهو أبسط سياسة للشرح والتحقق، وهو السياسة اللي قدامها ممكن نقيس تمن تفضيل الحرج — انتظار أطول للمنخفض وانتظار كلي أعلى. ولو كنا اخترنا الأولوية كأساس كنا هنخبي المقايضة دي، لأنه مكنش هيبقى فيه حالة محايدة نقارن بيها. والمشروع فعلًا غيّر الأساس من الأولوية لـ FIFO أثناء المراجعة (خطأ B1) عشان المقارنة تبقى صادقة، ونتائج الأساس القديمة بالأولوية اتحفظت منفصلة وممنوع تستشهد بيها كنتائج أساسية.

**Short oral version:** FIFO is the neutral reference, not the recommendation — it lets me measure what Priority costs Low alerts, and the audit corrected the baseline to FIFO for exactly that reason.

## Q12.2 — Priority raises overall waiting from 8.07 to 11.15 minutes. How can it still be "better"?

**Strong answer:** It is better only against the criteria the project actually optimises: Critical waiting and SLA violations. Priority cuts Critical waiting by about 5.4 minutes and SLA violations from 1.23 to 0.17 per shift, and the cost model charges $200 per violation and nothing per minute of Low waiting. If the objective were minimising overall mean waiting, FIFO would win; if Low waiting were penalised, the ranking could change. The honest statement is that Priority is better for Critical alerts and for SLA cost, and worse for overall waiting — and the report says both halves.

**شرح بالمصري:** هي أحسن بس مقابل المعايير اللي المشروع بيحسّنها فعلًا: انتظار الحرج ومخالفات الـ SLA. الأولوية بتقلّل انتظار الحرج حوالي 5.4 دقائق والمخالفات من 1.23 لـ 0.17 في الوردية، ونموذج التكلفة بيحاسب 200 دولار لكل مخالفة ومفيش حاجة لكل دقيقة انتظار للمنخفض. ولو الهدف كان تقليل متوسط الانتظار الكلي، الـ FIFO كان هيكسب؛ ولو انتظار المنخفض اتعاقب، الترتيب ممكن يتغير. والصياغة الصادقة إن الأولوية أحسن للحرج ولتكلفة الـ SLA وأوحش للانتظار الكلي — والتقرير بيقول النصين.

**Short oral version:** Priority is better for Critical waiting and SLA cost, worse for overall waiting — "better" depends on the objective, and the report states both sides.

## Q12.3 — You said lower FP increases waiting (Q9.5). Does that mean false positives are good?

**Strong answer:** No. False positives waste analyst time — at FP scale 1.5 they consume 43.0% of busy time — and nobody wants them. What Scenario F shows is subtler: in this model, the alerts that replace FP alerts when the FP rate falls are TP alerts, and TP service is twice as long as FP service for the same severity, so mean service rises from 8.96 to 11.53 minutes and utilisation from 0.642 to 0.803. The correct conclusion is that reducing FP rate helps only if the FP alerts are removed without being replaced by longer TP work — for example by tuning a noisy rule that fires on benign traffic — not that FP alerts are beneficial in themselves.

**شرح بالمصري:** لأ. التنبيهات الكاذبة بتضيّع وقت المحللين — ومعامل 1.5 بتستهلك 43.0% من وقت الانشغال — ومحدش عايزها. واللي السيناريو F بيورّيه أدق من كده: في النموذج ده، التنبيهات اللي بتحل محل الكاذب لما نسبته تقل هي تنبيهات حقيقية، وخدمة الحقيقي ضعف خدمة الكاذب لنفس الخطورة، فمتوسط الخدمة بيزيد من 8.96 لـ 11.53 دقيقة والاستغلال من 0.642 لـ 0.803. والخلاصة الصح إن تقليل نسبة الكاذب بيساعد بس لو التنبيهات الكاذبة اتشالت من غير ما يحل محلها شغل حقيقي أطول — مثلًا بضبط قاعدة مزعجة بتشتغل على ترافيك سليم — مش إن الكاذب مفيد في حد ذاته.

**Short oral version:** No — FP alerts waste up to 43% of busy time; the paradox comes only from TP replacements being twice as long to investigate, so FP reduction helps only if the alerts are truly removed.

## Q12.4 — Correlation cuts queue waiting but raises response time. Should a SOC use it?

**Strong answer:** On these numbers, not for speed alone: correlation saves about 1 minute of queue waiting (8.07 to 7.03) and costs about 9 minutes of total waiting (8.07 to 16.52) and response (18.14 to 27.28), with the SLA rate unchanged. Its value would be in analyst workload — fewer incidents to investigate, utilisation 0.677 versus 0.710 — and in presenting one coherent incident instead of many fragments, neither of which the waiting-time metrics reward. At higher load, or with a larger compression ratio than 0.90, the queue saving could outweigh the delay, so the defensible answer is "not at this load for speed, but worth re-testing at higher load, and valuable for workload and clarity reasons the metrics do not capture".

**شرح بالمصري:** على الأرقام دي، مش عشان السرعة لوحدها: الدمج بيوفّر حوالي دقيقة انتظار طابور (8.07 لـ 7.03) وبيكلّف حوالي 9 دقائق انتظار كلي (8.07 لـ 16.52) واستجابة (18.14 لـ 27.28)، ونسبة الـ SLA زي ما هي. وقيمته هتبقى في حمل الشغل — حوادث أقل للتحقيق واستغلال 0.677 مقابل 0.710 — وفي عرض حادث واحد متماسك بدل شظايا كتير، والحاجتين دول مقاييس الانتظار مش بتكافئهم. وفي حمل أعلى أو نسبة ضغط أكبر من 0.90، توفير الطابور ممكن يغلّب التأخير، فالإجابة اللي تتقال هي "مش في الحمل ده عشان السرعة، بس يستاهل يتختبر تاني في حمل أعلى، وقيّم لأسباب حمل الشغل والوضوح اللي المقاييس مش بتلقطها".

**Short oral version:** Not for speed at this load — it saves 1 minute of queue waiting and costs 9 minutes of response — but it cuts workload and presents one incident instead of fragments, so it is worth re-testing at higher load.

## Q12.5 — Your cheapest feasible result ($513) and 2 FIFO ($727) differ by $214, but 2 FIFO ($727) and 3 FIFO ($720) differ by $7. Which difference should I trust?

**Strong answer:** Trust the $214 difference more than the $7 difference. The $214 comes from a structural effect — Priority cuts mean violations from 1.23 to 0.17, saving about $213 in penalties at the same salary — and it is visible in every replication pattern. The $7 difference is the near-cancellation of a $240 salary increase and a $247 penalty saving, and it is smaller than the sampling variation across the 30 replications, so different seeds or a different penalty could flip it. The experiment summary says this explicitly, and the robust conclusion is the grouping — 2 analysts Priority cheapest, 2–3 analysts under either policy feasible and close — not the exact $7 ordering.

**شرح بالمصري:** صدّق فرق 214 دولار أكتر من فرق 7 دولار. الـ 214 جاي من أثر بنيوي — الأولوية بتقلّل متوسط المخالفات من 1.23 لـ 0.17، فبتوفّر حوالي 213 دولار غرامات بنفس الأجر — وده باين في كل نمط التكرارات. أما الـ 7 دولار فهي إلغاء شبه كامل لزيادة أجر 240 دولار وتوفير غرامات 247 دولار، وهي أصغر من التباين بين الـ 30 تكرار، فبذور مختلفة أو غرامة مختلفة ممكن تقلبها. وملخص التجارب بيقول ده صراحة، والخلاصة القوية هي التجميع — محللين أولوية الأرخص، ومحللين و3 محللين بأي سياسة ممكنين وقريبين — مش الترتيب الدقيق بفرق 7 دولار.

**Short oral version:** Trust the $214 gap — Priority structurally cuts penalties at the same salary — more than the $7 gap, which is a near-cancellation smaller than sampling variation.

## Q12.6 — One analyst under Priority has Critical waiting 13.46 minutes, which passes F1 (≤ 15). Why is it still infeasible?

**Strong answer:** Because feasibility requires all four constraints, not just F1. One analyst under Priority does pass F1 on Critical waiting (13.46 ≤ 15), but it fails F2 with an SLA rate of 26.70% against a 5% limit, fails F3 with utilisation 0.969 against 0.85, and fails F4 with 11.4 pending alerts against a limit of 2. It also costs $3,087 — the most expensive configuration tested — because its 14.23 mean violations cost about $2,847 in penalties on top of $240 salary. Passing the Critical target while a quarter of all alerts violate SLA and eleven alerts per shift never finish is not a feasible SOC; that is exactly why the project uses four constraints instead of one.

**شرح بالمصري:** لأن الإمكانية بتتطلب الشروط الأربعة كلها مش F1 بس. محلل واحد مع الأولوية بيعدّي F1 فعلًا في انتظار الحرج (13.46 ≤ 15)، بس بيفشل في F2 بنسبة SLA 26.70% مقابل حد 5%، وبيفشل في F3 باستغلال 0.969 مقابل 0.85، وبيفشل في F4 بـ 11.4 تنبيه معلّق مقابل حد 2. وهو كمان أغلى تشكيلة اتجربت — 3087 دولار — لأن 14.23 مخالفة متوسطة بتكلف حوالي 2847 دولار غرامات فوق 240 أجر. وإنك تعدّي هدف الحرج بينما ربع التنبيهات بتخالف الـ SLA و11 تنبيه في الوردية مش بيخلصوا أصلًا، ده مش SOC ممكن؛ وده بالظبط ليه المشروع بيستخدم 4 شروط مش شرط واحد.

**Short oral version:** It passes F1 on Critical waiting (13.46 ≤ 15) but fails the other three — SLA 26.70%, utilisation 0.969, 11.4 pending — and costs $3,087, the most expensive configuration tested.

## Q12.7 — What if the examiner says "your surge is only 2.5× for one hour — a real attack is worse"?

**Strong answer:** I would agree, and then show what the model already proves about worse cases: the surge is a parameter, not a fact, and Scenarios C and E already show the system at its limits — at 12 alerts per hour waiting is 26.78 minutes, at 15 it is 71.96, and with 1 analyst it is 98.07 with pending work. A bigger or longer surge would move the system further in exactly that direction, and the dashboard lets the examiner change the multiplier, start, and duration and re-run it live. The 2.5× one-hour surge was chosen to make the system stressed but recoverable, so the recovery could be studied; a surge that never recovers would only show the pending count growing.

**شرح بالمصري:** هوافق، وبعدين هورّي اللي النموذج بيثبته أصلًا عن الحالات الأسوأ: الـ Surge معامل مش حقيقة، والسيناريوهات C و E بيورّوا النظام عند حدوده أصلًا — مع 12 تنبيه في الساعة الانتظار 26.78 دقيقة، ومع 15 بيبقى 71.96، ومع محلل واحد 98.07 مع شغل معلّق. و Surge أكبر أو أطول هيزق النظام أكتر في نفس الاتجاه بالظبط، والداشبورد بيخلي الممتحن يغيّر المضاعف والبداية والمدة ويعيد التشغيل مباشرة. والـ Surge 2.5× لمدة ساعة اتختار عشان النظام يبقى مضغوط بس بيتعافى، عشان التعافي يتدرس؛ و Surge مش بيتعافى أبدًا كان هيورّي بس عدد المعلّقين بيكبر.

**Short oral version:** Agreed — the surge is a parameter, and Scenarios C and E already show worse loads (71.96 minutes at 15/hour); the dashboard lets you raise the multiplier live and watch the same breakdown.

## Q12.8 — What if the examiner asks you to change a parameter on the spot — say, 3 analysts as the baseline?

**Strong answer:** I would not argue; I would say what the model predicts before running it, then run it. With 3 analysts under FIFO the results are already in Scenario C: mean waiting 1.39 minutes, Critical 0.90, utilisation 0.478, SLA rate 0%, cost $720, and feasible. The prediction is easy because the experiments already cover 1–5 analysts, and the honest follow-up is that the recommendation would not change much — 2 analysts Priority at $513 would still be cheaper — but the safety margin would be larger. That is the advantage of having run the full staffing sweep instead of a single baseline.

**شرح بالمصري:** مش هجادل؛ هقول النموذج بيتوقع إيه قبل التشغيل، وبعدين هشغّله. ومع 3 محللين تحت FIFO النتائج موجودة أصلًا في السيناريو C: متوسط انتظار 1.39 دقيقة، والحرج 0.90، والاستغلال 0.478، ونسبة الـ SLA 0%، والتكلفة 720 دولار، وممكنة. والتوقع سهل لأن التجارب غطّت أصلًا من 1 لـ 5 محللين، والمتابعة الصادقة إن التوصية مش هتتغير كتير — محللين أولوية بـ 513 دولار لسه أرخص — بس هامش الأمان هيبقى أكبر. وده ميزة إننا عملنا مسح التوظيف الكامل بدل أساس واحد.

**Short oral version:** With 3 analysts FIFO the answer is already in Scenario C — waiting 1.39 minutes, SLA 0%, cost $720 — and 2 Priority at $513 would still be cheaper, just with less safety margin.

---

# Complete Walkthrough — From Input Parameters to Final Results

## English walkthrough (~900 words)

The project starts with a single question: given a stream of security alerts, how many analysts does a SOC need, and should Critical alerts jump the queue? Everything else follows from that question, and every number in the answer can be traced back to an input parameter.

The inputs are the approved baseline in the mathematical model. Alerts arrive as a Poisson process at 9 per hour over an 8-hour horizon, so about 72 alerts are expected per shift. Each alert draws a source (SIEM 40%, Firewall 25%, IDS 20%, EDR 15%), a severity (Critical 8%, High 22%, Medium 35%, Low 35%), and a verdict whose probability depends on severity (FP 15% for Critical, 30% for High, 50% for Medium, 65% for Low), giving an overall FP rate of about 48%. Service time is lognormal with shape σ = 0.6, parameterised so the arithmetic mean is exactly the chosen value: Critical 25 minutes for a true positive and 12.5 for a false positive, High 18 and 9, Medium 12 and 6, Low 7 and 3.5. The weighted mean service time is 10.02 minutes (ρ ≈ 0.75 for 2 analysts). SLA thresholds are 15 minutes for Critical, 60 for High, 240 for Medium, and 480 for Low, measured on queue waiting only. Escalation is a flag for Critical true positives and waits over 60 minutes.

The SimPy engine turns those inputs into events. The generator draws exponential gaps with mean 6.67 minutes and creates one raw alert per gap, stamping it with arrival time, source, severity, verdict, and service requirement. If correlation is on, alerts sharing source and severity within 10 minutes of a root are grouped into one incident, whose service is the root's service plus 2 minutes per child; the group is submitted only when its 10-minute window closes, and that correlation delay is recorded separately from queue waiting. If correlation is off, each raw alert is its own incident and is submitted immediately. Incidents wait in a single queue for one of the analysts, modelled as a SimPy resource. Under FIFO they are taken in submission order; under severity-priority the waiting incident with the highest severity goes first, FIFO within severity, and never by interrupting an analyst who is already busy. After 480 minutes no new alerts are generated, and the run drains for up to 240 more minutes; anything unfinished at that point is pending, never counted as completed.

Metrics are computed per replication from those event times, not from samples. Mean queue waiting, mean response, and mean service are averages over completed alerts and incidents; mean queue length is the time-weighted integral of queue length over the run; utilisation is measured busy time over available time; SLA violations are counted per completed raw alert against its severity threshold; and the accounting identity — generated equals completed plus pending — must hold exactly. The engine is checked before any experiment is trusted: 66 Pytest tests pass, covering distributions, ordering, non-preemption, correlation accounting, surge boundaries, the queue integral, SLA flags, drain, and reproducibility; Little's Law holds to under 10⁻⁶; Erlang-C gives C(2,1) = 1/3; and in the reduced M/M/c case (λ = 6, μ = 6, c = 2) theory predicts 3.33 minutes of waiting, which the engine reproduces within a deliberately loose 0.5–8.0 minute band over 5 replications.

Each scenario is then run 30 times with paired seeds (replication m uses seed 1000 + m), and the 30 per-replication values are summarised by mean, standard deviation, and a 95% t-confidence interval, mean ± t × SD/√30, with a bootstrap interval as a non-negative supplement. Scenario A, the FIFO baseline with 2 analysts, gives mean waiting 8.07 minutes, Critical 7.78, Critical p95 18.56, response 18.14, utilisation 0.710, SLA rate 1.72%, and zero pending. Scenario B adds the surge — 2.5× from minute 120 to 180, with a more Critical severity mix — and waiting rises to 42.33 minutes, Critical to 42.79, SLA to 14.32%, and escalations from 5.27 to 30.83 per shift, because the surge load ρ ≈ 1.88 builds a backlog that takes longer to drain than the surge lasts. Scenario C varies staffing: 98.07 minutes with 1 analyst (ρ ≈ 1.50, 4.1 pending), 8.07 with 2, 1.39 with 3, 0.19 with 4, and 0.01 with 5 — enormous gains to 3 analysts, almost nothing after. Scenario D compares policies with paired seeds: Priority cuts Critical waiting to 2.42 minutes and violations to 0.17 per shift, but raises overall waiting to 11.15 minutes. Scenario E varies arrival rate: 3.33 minutes at 6 per hour, 8.07 at 9, 26.78 at 12, 71.96 at 15 — non-linear growth near saturation. Scenario F varies the FP rate and produces the counter-intuitive result that fewer false positives mean longer waiting (16.15 minutes at 24% FP versus 6.10 at 71.2%), because TP service is twice FP service, so mean service rises from 8.96 to 11.53 minutes. Scenario G turns correlation on: queue waiting falls from 8.07 to 7.03 minutes, but the 10-minute grouping delay pushes total waiting to 16.52 and response to 27.28, with a compression ratio of 0.90 — a trade-off, not a win.

Finally, Scenario H prices all ten combinations of 1–5 analysts and two policies. Cost is salary ($30 × analysts × 8 hours) plus $200 per mean SLA violation, and feasibility requires Critical waiting ≤ 15 minutes, SLA rate ≤ 5%, utilisation ≤ 0.85, and pending ≤ 2. Eight configurations pass; both 1-analyst configurations fail. The cheapest feasible among the tested alternatives is 2 analysts with severity-priority at $513 per shift ($480 salary + ~$33 penalties), against $727 for 2 analysts FIFO and $720 for 3 analysts FIFO — the last two differing by only $7, which is smaller than sampling variation. The project therefore recommends 2 analysts with priority as the cheapest feasible tested configuration, states explicitly that this is not a proven global optimum, and reports every limitation alongside the result, so the recommendation can be defended exactly as far as the evidence goes and no further.

## ملخص بالمصري — Walkthrough summary

المشروع بيبدأ بسؤال واحد: الـ SOC محتاج كام محلل، وهل الحرج يتقدّم في الطابور؟ والمدخلات هي الأساس المعتمد: 9 تنبيهات في الساعة لمدة 8 ساعات (حوالي 72 تنبيه)، وتوزيعات للمصدر والخطورة والكاذب، وخدمة لوغ-نورمال بمتوسط كلي 10.02 دقيقة، وحدود SLA حسب الخطورة. والمحرك بـ SimPy بيحوّل المدخلات دي لأحداث: وصول، وتجميع، وطابور، وخدمة، وانتهاء، وبعدين تصفية لحد 240 دقيقة، وأي حاجة مش خلصانة بتتحسب معلّقة مش مكتملة. والمقاييس بتتحسب من أوقات الأحداث، ومتوسط الطابور بالتكامل على الزمن، والمحرك اتفحص بـ 66 اختبار وقانون ليتل وإرلانج-C قبل ما نصدّق أي تجربة. وبعدين كل سيناريو اتشغّل 30 مرة ببذور متطابقة، والنتائج بفترات ثقة 95%. والأساس بمحللين و FIFO انتظار 8.07 دقيقة و SLA 1.72%، والـ Surge بيوصّله 42.33 دقيقة، ومحلل واحد 98.07 دقيقة ومعلّقين، والأولوية بتقلّل الحرج لـ 2.42 دقيقة بس بتزوّد الانتظار الكلي، وكاذب أقل بيزوّد الانتظار، والدمج بيوفّر دقيقة طابور ويكلّف 9 دقائق تأخير. وفي الآخر التحسين بيحسب التكلفة (أجر + 200 دولار لكل مخالفة) وبيطلع أرخص تشكيلة ممكنة من اللي اتجربت: محللين مع الأولوية بـ 513 دولار، مع التأكيد إن ده مش أمثلية عالمية وإن كل المعاملات اصطناعية.

---

# Cheat Sheet — The 12 Numbers to Memorise

Revise only this page on the morning of the viva. Every number below is a 30-replication mean from `docs/04-experiment-results-summary.md` unless stated otherwise.

| # | What to remember | Number |
|---|---|---|
| 1 | Baseline A: mean queue waiting (2 analysts, FIFO, 9/h) | **8.07 min** [6.26, 9.87] |
| 2 | Baseline A: Critical mean waiting / Critical p95 | **7.78 min / 18.56 min** |
| 3 | Baseline A: utilisation / SLA rate / pending | **0.710 / 1.72% / 0** |
| 4 | Baseline A: mean response / mean service (theory) | **18.14 min / 10.02 min** (realised 10.08) |
| 5 | Surge B: mean waiting / Critical waiting / SLA rate | **42.33 / 42.79 min / 14.32%** |
| 6 | Staffing C: waiting with 1 / 2 / 3 / 4 / 5 analysts | **98.07 / 8.07 / 1.39 / 0.19 / 0.01 min** |
| 7 | Policy D: Critical waiting FIFO vs Priority; violations | **7.78 vs 2.42 min; 1.23 vs 0.17 per shift** |
| 8 | Arrival E: waiting at 6 / 9 / 12 / 15 per hour | **3.33 / 8.07 / 26.78 / 71.96 min** |
| 9 | FP F: waiting at FP 24% / 48.1% / 71.2% | **16.15 / 8.07 / 6.10 min** |
| 10 | Correlation G: ratio; queue waiting off→on; response off→on | **κ = 0.90; 8.07 → 7.03 min; 18.14 → 27.28 min** |
| 11 | Optimisation H: cheapest feasible; 2 FIFO; 1 analyst | **2 Priority $513; 2 FIFO $727; 1 analyst infeasible** |
| 12 | Validation: tests passed; Little's Law; Erlang-C; M/M/c E[Wq] | **66 passed; < 1e-6; C(2,1) = 1/3; 3.33 min** |

**Three sentences that answer most follow-ups:**

1. *"The baseline is 2 analysts, FIFO: 8.07 minutes waiting, 1.72% SLA violations, zero pending — stable at ρ ≈ 0.75."*
2. *"Priority is the cheapest feasible tested configuration at $513 because it cuts violations from 1.23 to 0.17 at no extra salary — but it redistributes waiting to Low alerts, it does not eliminate it."*
3. *"Every parameter is a synthetic academic assumption, so these are statements about the model, not facts about a real SOC — and the cheapest feasible result is among the ten tested configurations, not a proven global optimum."*

**If you forget everything else:** baseline 8.07, surge 42.33, one analyst 98.07, Priority Critical 2.42, cheapest feasible 2 Priority $513, 66 tests passed.

---

*End of viva preparation. Sources: `docs/02-mathematical-model.md`, `docs/03-validation-report.md`, `docs/04-experiment-results-summary.md`, `docs/05-completion-report.md`. No data or citation beyond those sources was used.*

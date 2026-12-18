# Phase 1 — Mathematical Model

## SOC Alert Handling and Resource Optimization Using Discrete-Event Simulation

**Project:** SOC Alert Handling and Resource Optimization Using Discrete-Event Simulation
**Phase:** Phase 1 — Mathematical Modeling
**Status:** Draft for review. No implementation code. No dashboard build.
**Date:** 7 December 2026
**Version:** 1.0
**Governing document:** `docs/01-architecture.md` (Architecture v1.0). This model does not contradict it. Where the architecture left a decision open, this document proposes a value, explains it, and labels it **ASSUMPTION — REQUIRES APPROVAL**.

> **Reading rule.** Time is measured in **minutes** on the simulation clock, unless a quantity is explicitly stated in hours. Rates are stated in **alerts per hour** and converted to minutes where they enter a time equation. Money is in **synthetic US dollars ($)** and is labelled synthetic everywhere. All baseline numbers are synthetic illustrative assumptions, not real SOC data and not industry standards.

> **Arabic rule.** After each major section there is a box headed **شرح بالمصري**. It explains the same section in plain Egyptian Arabic, for discussion defence. The English text is the formal model; the Arabic text is an explanation, not a second model.

---

## 0. Notation conventions

- A symbol is used for one meaning only in this document.
- Random variables are written with a capital letter, for example $N(t)$, $S$.
- A realised value for alert $i$ is written with a subscript, for example $t_i^{arr}$.
- An expectation is $E[\cdot]$. A mean over a finite set is written with a bar, for example $\bar{W}^q$.
- A subscript $s$ always means severity. A subscript $u$ always means source. A subscript $m$ always means replication. A subscript $j$ always means incident. A subscript $i$ always means raw alert.
- $\Pr(\cdot)$ is probability. $\mathbf{1}\{\cdot\}$ is the indicator function: 1 if the condition is true, 0 otherwise.

---

## 1. System Description

### 1.1 What the system is

The system is a single Security Operations Center (SOC) during one operational shift. Security tools generate alerts. Alerts wait in a queue. A limited team of analysts investigates alerts one at a time. An investigation ends with the alert closed as a True Positive (TP) or a False Positive (FP), and in some cases with an escalation flag. Performance is judged by how long alerts wait, how long they take end to end, how many miss their Service Level Agreement (SLA) target, how busy analysts are, and how much the shift costs.

### 1.2 Flow of one alert

1. **Generation.** An alert is created at arrival time $t_i^{arr}$ by one source $u_i \in \mathcal{U}$, with severity $s_i \in \mathcal{S}$ and verdict $v_i \in \{TP, FP\}$.
2. **Correlation (optional).** If correlation is on, the alert may wait in a correlation buffer until its group window closes. It is then submitted to the analyst queue as part of one incident. If correlation is off, it is submitted immediately.
3. **Queueing.** The incident waits for a free analyst. The order is decided by the scheduling policy.
4. **Service.** One analyst investigates the incident for a service time $S_j$. The analyst is busy and cannot take another incident during this time.
5. **Completion.** The incident ends at $t_j^{end}$. Every raw alert in the incident is recorded as completed at that same time, with its own end-to-end response time measured from its own arrival.
6. **Escalation logging.** If an escalation rule is met, a flag $e_j = 1$ is recorded. In version 1.0 the flag changes nothing else.

### 1.3 System boundary

**Inside the model**

- Alert generation, classification, correlation, queueing, service, escalation flagging, SLA checking, and cost accounting.
- Analysts, their number $c$, their availability, and their utilisation.
- The arrival horizon, the drain period, and all event times.

**Outside the model**

- The real networks, hosts, and security tools that would produce alerts in a real SOC.
- The content of an alert, for example log lines, IP addresses, or payloads. The model uses only source, severity, and verdict.
- Real incident response after investigation, for example blocking an IP or isolating a host.
- Analyst fatigue, shift changes, breaks, training, and skill differences between analysts.
- Any machine-learning classifier. Verdicts are drawn from probabilities, not predicted.

**Assumption A1.** Analysts are identical in speed. This is a simplification for a solo project. It makes the multi-server queue well defined and lets the M/M/c validation in Section 12 apply. A future version could add skill levels.

**Assumption A2.** There is no limit on queue capacity. The queue can grow without bound in the model. This is deliberate: a finite queue would hide overload by rejecting alerts, and the project wants overload to be visible as waiting time and SLA violations.

> **شرح بالمصري:**
> النظام ده وردية شغل واحدة في SOC. التنبيهات بتيجي من الأجهزة، بتستنى في طابور، محلل بيمسكها ويحقق فيها، وبعدين بتتقفل صح أو غلط، وساعات بتتعلم كتصعيد. اللي جوه النموذج هو التوليد والطابور والتحقيق والتصعيد والـ SLA والتكلفة. واللي بره النموذج هو الشبكة الحقيقية ومحتوى التنبيه نفسه والرد الفعلي بعد التحقيق، زي حظر IP. والمحللين كلهم بنعتبرهم بنفس السرعة عشان النموذج يفضل بسيط وقابل للتحقق.

---

## 2. Sets, Indices, Parameters, and Variables

### 2.1 Sets and indices

| Symbol | English definition | Unit | شرح بالمصري |
|---|---|---|---|
| $\mathcal{I}$ | Set of all raw alerts generated in one replication | — | كل التنبيهات الخام اللي اتولدت |
| $i \in \mathcal{I}$ | Index of one raw alert | — | تنبيه واحد |
| $N^{raw} = \lvert \mathcal{I} \rvert$ | Number of raw alerts generated | alerts | عدد التنبيهات الخام |
| $\mathcal{J}$ | Set of all incidents (service tasks) in one replication | — | كل الحوادث، يعني مهام الخدمة |
| $j \in \mathcal{J}$ | Index of one incident | — | حادث واحد |
| $N^{inc} = \lvert \mathcal{J} \rvert$ | Number of incidents | incidents | عدد الحوادث |
| $\mathcal{S} = \{C, H, M, L\}$ | Severity set: Critical, High, Medium, Low | — | درجات الخطورة |
| $s \in \mathcal{S}$ | Severity of an alert or incident | — | درجة خطورة واحدة |
| $\mathcal{U} = \{SIEM, FW, IDS, EDR\}$ | Alert source set | — | مصادر التنبيهات |
| $u \in \mathcal{U}$ | Source of an alert | — | مصدر واحد |
| $\mathcal{V} = \{TP, FP\}$ | Verdict set: True Positive, False Positive | — | الحكم: حقيقي أو كاذب |
| $v \in \mathcal{V}$ | Verdict of an alert | — | حكم واحد |
| $a = 1, \dots, c$ | Analyst index | — | محلل واحد |
| $m = 1, \dots, M^{rep}$ | Replication index | — | تكرار واحد من المحاكاة |
| $M^{rep}$ | Number of replications | replications | عدد التكرارات |
| $t$ | Simulation clock time | minutes | وقت المحاكاة |

A raw alert and an incident are different objects. When correlation is off, every raw alert is its own incident, so $\mathcal{J} = \mathcal{I}$ and $N^{inc} = N^{raw}$. When correlation is on, several raw alerts can belong to one incident, so $N^{inc} < N^{raw}$. This distinction is kept in every metric.

### 2.2 Parameters — arrivals, classification, service

| Symbol | English definition | Unit | Baseline | شرح بالمصري |
|---|---|---|---|---|
| $\lambda_0$ | Baseline mean arrival rate of raw alerts in normal periods | alerts / hour | 9 | متوسط التنبيهات في الساعة في الوضع العادي |
| $\lambda(t)$ | Arrival rate at time $t$ | alerts / hour | see §3 | معدل الوصول في اللحظة $t$، بيتغير في الـ Surge |
| $\pi_u$ | Probability an alert comes from source $u$ | — | §4 | احتمال إن التنبيه ييجي من مصدر معين |
| $p_s$ | Probability an alert has severity $s$ | — | §4 | احتمال درجة خطورة معينة |
| $p_s^{surge}$ | Severity probability during a surge | — | §3 | توزيع الخطورة وقت الهجوم |
| $f_s$ | Probability an alert is FP, given severity $s$ | — | §4 | احتمال إن التنبيه يطلع كاذب حسب خطورته |
| $\tau_{s,v}$ | Mean service time for severity $s$ and verdict $v$ | minutes | §5 | متوسط وقت التحقيق حسب الخطورة والحكم |
| $\sigma$ | Lognormal shape parameter for service time | — | 0.6 | معامل يحدد تشتت زمن الخدمة |
| $c$ | Number of analysts | analysts | 2 | عدد المحللين |
| $\phi$ | Surge multiplier on arrival rate | — | 2.5 | الـ Surge بيضرب معدل الوصول في كام |
| $t^{surge}$ | Surge start time | minutes from 0 | 120 | الـ Surge بيبدأ إمتى |
| $D^{surge}$ | Surge duration | minutes | 60 | الـ Surge بيقعد قد إيه |
| $W^{corr}$ | Correlation window | minutes | 10 | مهلة تجميع التنبيهات المتشابهة |
| $\delta^{corr}$ | Extra service minutes per additional child alert in a group | minutes / child | 2 | كل تنبيه زيادة في المجموعة بيزود وقت التحقيق قد إيه |

### 2.3 Parameters — SLA, escalation, time, cost

| Symbol | English definition | Unit | Baseline | شرح بالمصري |
|---|---|---|---|---|
| $\theta_s^{SLA}$ | SLA waiting-time threshold for severity $s$ | minutes | §10 | أقصى انتظار مسموح قبل ما يبقى مخالفة SLA |
| $\theta^{esc}$ | Waiting-time escalation threshold | minutes | 60 | لو الانتظار عدّى الرقم ده، التنبيه بيتعلم كتصعيد |
| $H$ | Arrival horizon | hours | 8 | مدة توليد التنبيهات، يعني الوردية |
| $H^{min} = 60H$ | Arrival horizon in minutes | minutes | 480 | نفس المدة بس بالدقائق |
| $D^{drain}$ | Maximum drain timeout after $H$ | minutes | 240 | أقصى مهلة لتصفية الشغل المتبقي بعد انتهاء التوليد |
| $T^{end}$ | Final completion time of the replication | minutes | measured | الوقت اللي آخر حادث خلص فيه فعلًا |
| $w$ | Analyst cost | $ / hour / analyst | 30 * | أجر المحلل في الساعة، رقم افتراضي |
| $p^{pen}$ | Penalty cost per SLA violation | $ / violation | 200 * | غرامة كل مخالفة SLA، رقم افتراضي |
| $H^{op}$ | Operational duration used for costing | hours | 8 | مدة التشغيل اللي بنحسب عليها التكلفة |

\* Synthetic assumption, not a market rate. See §15 and §17.

### 2.4 State and outcome variables

| Symbol | English definition | Unit | شرح بالمصري |
|---|---|---|---|
| $t_i^{arr}$ | Arrival time of raw alert $i$ | minutes | التنبيه وصل إمتى |
| $t_i^{sub}$ | Time raw alert $i$ is submitted to the analyst queue | minutes | التنبيه دخل طابور المحللين إمتى |
| $t_j^{start}$ | Service start time of incident $j$ | minutes | التحقيق بدأ إمتى |
| $t_j^{end}$ | Service end time of incident $j$ | minutes | التحقيق خلص إمتى |
| $S_j$ | Service time of incident $j$ | minutes | التحقيق خد وقت قد إيه |
| $Q(t)$ | Number of incidents waiting in queue at time $t$ | incidents | كام حادث مستني في الطابور في اللحظة $t$ |
| $B(t)$ | Number of busy analysts at time $t$ | analysts | كام محلل مشغول في اللحظة $t$ |
| $n_j$ | Number of raw alerts in incident $j$ | alerts | المجموعة دي فيها كام تنبيه |
| $e_j$ | Escalation flag for incident $j$, 1 if escalated, 0 otherwise | — | هل الحادث ده متصعّد ولا لأ |
| $y_i^{SLA}$ | SLA violation indicator for raw alert $i$, 1 if violated | — | هل التنبيه ده خالف الـ SLA ولا لأ |

**Consistency rule.** No symbol is reused. In particular, $M$ alone is never used: severity Medium is written $M$ only inside the set $\mathcal{S} = \{C, H, M, L\}$ and as a subscript $s = M$, while the number of replications is always $M^{rep}$. The letter $p$ is used for probabilities $p_s$ and for the penalty $p^{pen}$ only with a superscript, so the two are never confused.

> **شرح بالمصري:**
> الجداول دي هي قاموس المشروع. كل رمز له معنى واحد ووحدة واحدة. فيه فرق مهم بين التنبيه الخام والحادث: التنبيه الخام هو اللي وصل من الجهاز، والحادث هو مهمة الشغل اللي المحلل بيحقق فيها. من غير دمج، كل تنبيه هو حادث لوحده. مع الدمج، كذا تنبيه ممكن يبقوا حادث واحد. وده فرق هنحافظ عليه في كل المقاييس، عشان ما نحسبش التنبيهات المدموجة على إنها ضاعت.

---

## 3. Arrival Process

### 3.1 Poisson process — definition

Alert arrivals follow a homogeneous Poisson process with rate $\lambda_0$ in normal periods. Let $N(t)$ be the number of raw alerts that have arrived by time $t$, with $t$ in hours for this subsection only, and $N(0) = 0$.

**Equation (3.1) — Poisson count**

$$
\Pr\{N(t) = n\} = e^{-\lambda_0 t} \frac{(\lambda_0 t)^n}{n!}, \qquad n = 0, 1, 2, \dots
$$

- $\lambda_0$: mean arrival rate, alerts per hour.
- $t$: elapsed time, hours.
- $n$: a possible count of arrivals.
- $E[N(t)] = \lambda_0 t$ and $\operatorname{Var}(N(t)) = \lambda_0 t$. Mean equals variance. That is a testable property of the Poisson model.

**Plain language.** In any fixed interval, the count is random, but its average is rate times length. Arrivals are independent between disjoint intervals, and two arrivals do not happen at exactly the same instant.

**Assumptions.** Arrivals are independent of each other, the rate is constant within a period, and the process has no memory of the exact past arrival times except through the count. This is the standard starting model for uncoordinated arrivals from many independent tools and users. It is justified here as a baseline, not as a claim about a real SOC.

**Numerical example.** Baseline $\lambda_0 = 9$ alerts per hour, $H = 8$ hours.

$$
E[N(H)] = 9 \times 8 = 72 \text{ alerts per shift.}
$$

The standard deviation of the count is $\sqrt{72} \approx 8.49$ alerts. A single shift with 60 alerts and another with 84 alerts are both ordinary Poisson variation, not evidence that the rate changed. That is exactly why one replication is not enough; see §14.

### 3.2 Exponential inter-arrival times

Let $A_k$ be the time between arrival $k-1$ and arrival $k$.

**Equation (3.2) — Inter-arrival distribution**

$$
A_k \sim \operatorname{Exp}(\lambda_0), \qquad f_{A}(a) = \lambda_0 e^{-\lambda_0 a}, \quad a \ge 0,
$$

where $a$ is in hours if $\lambda_0$ is in alerts per hour.

**Equation (3.3) — Mean inter-arrival time**

$$
E[A_k] = \frac{1}{\lambda_0}.
$$

- $f_A(a)$: probability density of a gap of length $a$.
- $E[A_k]$: mean gap between consecutive alerts.

**Plain language.** Most gaps are short, a few are long. The distribution is memoryless: the fact that no alert has arrived for a while does not make the next one more likely in the next minute. That is a strong assumption, and it is the price of the Poisson model.

**Numerical example.** $\lambda_0 = 9$ per hour. Mean gap $= 1/9$ hour $= 6.67$ minutes. The probability that a gap exceeds 15 minutes is $\Pr\{A > 0.25\} = e^{-9 \times 0.25} = e^{-2.25} \approx 0.105$, about 10.5% of gaps.

**Unit conversion used in the engine.** The simulation clock is in minutes. A rate $\lambda$ in alerts per hour corresponds to a mean gap in minutes of $60 / \lambda$. For $\lambda_0 = 9$, the mean gap is $60/9 = 6.67$ minutes. This conversion must be applied once, in the generator, and nowhere else.

### 3.3 Surge — piecewise-constant rate

A surge is a temporary change in the arrival rate. The rate function is piecewise constant:

**Equation (3.4) — Arrival rate with surge**

$$
\lambda(t) =
\begin{cases}
\lambda_0 \cdot \phi, & t^{surge} \le t < t^{surge} + D^{surge}, \\
\lambda_0, & \text{otherwise,}
\end{cases}
$$

where $t$ is in minutes, $t^{surge}$ is the surge start, $D^{surge}$ is the surge duration, and $\phi > 1$ is the multiplier.

- $\phi$: how many times faster alerts arrive during the surge. Baseline $\phi = 2.5$ **(ASSUMPTION — REQUIRES APPROVAL)**.
- $t^{surge} = 120$ minutes, $D^{surge} = 60$ minutes, baseline **(ASSUMPTION — REQUIRES APPROVAL)**. The surge therefore covers simulated hour 3, after the system has warmed up.

**Expected arrivals with a surge.** Let $H^{min}$ be the horizon in minutes and $D^{surge}$ in minutes. The expected raw count is

**Equation (3.5)**

$$
E[N^{raw}] = \frac{\lambda_0}{60} \left( H^{min} - D^{surge} \right) + \frac{\lambda_0 \phi}{60} D^{surge}.
$$

**Numerical example.** $\lambda_0 = 9$, $H^{min} = 480$, $D^{surge} = 60$, $\phi = 2.5$. Normal minutes contribute $9/60 \times 420 = 63$ alerts. Surge minutes contribute $22.5/60 \times 60 = 22.5$ alerts. Total expected $= 85.5$ alerts, against 72 without a surge. The surge adds 13.5 alerts in one hour, and its queue effect lasts longer than the surge itself, because the backlog must drain.

### 3.4 Two separate surge effects — do not mix them

A surge can do two different things, and the model keeps them separate and configurable:

1. **Volume effect.** $\phi$ increases the total rate. This is always on when a surge is configured.
2. **Severity-mix effect.** During the surge, severity probabilities change from $p_s$ to $p_s^{surge}$. For example, the Critical share may rise. Baseline proposal: $p^{surge} = \{C: 0.20, H: 0.30, M: 0.30, L: 0.20\}$ **(ASSUMPTION — REQUIRES APPROVAL)**. If this effect is set equal to $p_s$, the surge is volume-only.

**Why separate them.** If volume and mix change together and are reported as one effect, the experiment cannot tell whether longer Critical waiting was caused by more alerts or by more Critical alerts. Keeping them separate lets Scenario B test volume alone, mix alone, and both together.

> **شرح بالمصري:**
> التنبيهات بتيجي عشوائي، بس بمتوسط معروف. في الساعة العادية بييجي في المتوسط 9 تنبيهات، يعني حوالي تنبيه كل 6.7 دقائق، لكن ممكن ييجوا اتنين ورا بعض وممكن نستنى ربع ساعة. ده توزيع بواسون، والفجوة بين تنبيهين توزيع أسي. الـ Surge يعني فجأة المعدل يتضرب في 2.5 لمدة ساعة، فبدل 9 يبقى 22.5 في الساعة. ولازم نفرّق بين حاجتين: هل الـ Surge زوّد العدد بس، ولا زوّد كمان نسبة التنبيهات الحرجة؟ لأن كل واحدة لها أثر مختلف، وهنختبرهم منفصلين.

---

## 4. Alert Classification

### 4.1 How one alert gets its attributes

Each raw alert $i$ is generated in three independent steps, in this order:

1. Draw source $u_i$ from $\pi_u$.
2. Draw severity $s_i$ from $p_s$, or from $p_s^{surge}$ if $t_i^{arr}$ is inside the surge window.
3. Draw verdict $v_i$ from $f_{s_i}$: with probability $f_{s_i}$ the alert is FP, otherwise TP.

Independence here means the draws use separate random numbers and no step changes the probabilities of the next step, except that the FP probability is allowed to depend on severity. Source and severity are independent of each other in version 1.0. That is a simplification, stated as Assumption A3 below.

### 4.2 Source distribution

**Equation (4.1)**

$$
\Pr\{u_i = u\} = \pi_u, \qquad \sum_{u \in \mathcal{U}} \pi_u = 1, \quad \pi_u \ge 0.
$$

Baseline **(ASSUMPTION — REQUIRES APPROVAL)**:

| Source $u$ | $\pi_u$ | Expected count in 72 alerts |
|---|---|---|
| SIEM | 0.40 | 28.8 |
| Firewall (FW) | 0.25 | 18.0 |
| IDS/IPS (IDS) | 0.20 | 14.4 |
| EDR | 0.15 | 10.8 |

### 4.3 Severity distribution

**Equation (4.2)**

$$
\Pr\{s_i = s\} = p_s, \qquad \sum_{s \in \mathcal{S}} p_s = 1, \quad p_s \ge 0.
$$

Baseline **(ASSUMPTION — REQUIRES APPROVAL)**:

| Severity $s$ | $p_s$ | Expected count in 72 alerts |
|---|---|---|
| Critical (C) | 0.08 | 5.76 |
| High (H) | 0.22 | 15.84 |
| Medium (M) | 0.35 | 25.20 |
| Low (L) | 0.35 | 25.20 |

**Check.** $0.08 + 0.22 + 0.35 + 0.35 = 1.00$. Any configuration that does not sum to 1 is invalid and must be rejected by the configuration validator.

### 4.4 TP/FP verdict — severity-dependent

**Equation (4.3)**

$$
\Pr\{v_i = FP \mid s_i = s\} = f_s, \qquad \Pr\{v_i = TP \mid s_i = s\} = 1 - f_s.
$$

Baseline **(ASSUMPTION — REQUIRES APPROVAL)**:

| Severity $s$ | $f_s$ | Meaning |
|---|---|---|
| Critical | 0.15 | 15% of Critical alerts are false |
| High | 0.30 | 30% of High alerts are false |
| Medium | 0.50 | Half of Medium alerts are false |
| Low | 0.65 | 65% of Low alerts are false |

**Overall FP rate (derived, not a parameter).**

**Equation (4.4)**

$$
f^{overall} = \sum_{s \in \mathcal{S}} p_s f_s.
$$

**Numerical example.** $f^{overall} = 0.08(0.15) + 0.22(0.30) + 0.35(0.50) + 0.35(0.65) = 0.012 + 0.066 + 0.175 + 0.2275 = 0.4805$. About 48% of all alerts are FP in the baseline. In 72 alerts, about 35 are FP and 37 are TP. The FP share is higher for Low alerts by design: low-severity rules fire more often on benign activity.

**Extension, not in version 1.0.** The model allows $f_{s,u}$, an FP probability depending on both severity and source, but version 1.0 uses $f_s$ only. Adding $f_{s,u}$ would need 16 parameters instead of 4 and is not justified for a solo project without data.

**Assumption A3.** Source and severity are independent. In reality, for example, EDR might produce more Critical alerts than a Firewall. The model ignores that association in version 1.0 to keep the parameter count small and the classification testable.

### 4.5 Raw alert versus incident

- A **raw alert** $i$ is one generated record. It has one arrival time, one source, one severity, one verdict.
- An **incident** $j$ is one service task. It has a group of $n_j \ge 1$ raw alerts, one submission time, one service start, one service end, and one service time $S_j$.
- Without correlation, $n_j = 1$ for all $j$ and the two concepts coincide.
- With correlation, $n_j > 1$ is possible. The incident inherits the source and severity of its root alert, defined in §7. Its verdict for service-time purposes is the verdict of its root alert; see §5.4.

> **شرح بالمصري:**
> كل تنبيه بياخد 3 حاجات بالحظ: مصدره منين، وخطورتها إيه، وحقيقي ولا كاذب. التوزيعات دي لازم مجموعها يساوي 1. التنبيهات الحرجة قليلة بس معظمها حقيقي، والتنبيهات المنخفضة كتير بس معظمها كاذب. وفي الآخر حوالي نص التنبيهات بتطلع كاذبة، وده هو اللي بيضيع وقت المحللين. ولازم نفرّق بين التنبيه الخام والحادث: التنبيه هو اللي وصل، والحادث هو الشغل اللي المحلل بيعمله، ولو فيه دمج ممكن كذا تنبيه يبقوا حادث واحد.

---

## 5. Service-Time Model

### 5.1 What service time means

$S_j$ is the time one analyst spends investigating incident $j$, from $t_j^{start}$ to $t_j^{end}$, in minutes. It includes reading the alert, checking context, and deciding TP or FP. It does not include queue waiting or correlation delay. Service times are independent across incidents, given severity and verdict.

### 5.2 Exponential versus lognormal — comparison

| Property | Exponential $\operatorname{Exp}(\mu)$ | Lognormal $\operatorname{LogN}(m, \sigma^2)$ |
|---|---|---|
| Support | $S > 0$ | $S > 0$ |
| Mean | $1/\mu$ | $\exp(m + \sigma^2/2)$ |
| Standard deviation | $1/\mu$, equal to the mean | Mean $\times \sqrt{\exp(\sigma^2)-1}$ |
| Coefficient of variation | 1, fixed | $\sqrt{\exp(\sigma^2)-1}$, tunable |
| Memoryless | Yes | No |
| Shape | Mode at 0, many very short services | Mode $> 0$, right-skewed, few very long services |
| Fit to investigation work | Poor: implies many near-zero investigations and a fixed spread | Better: most investigations take a typical few minutes, a few take much longer |

**Exponential density (for reference and for validation only).**

$$
f_S(s) = \mu e^{-\mu s}, \quad s \ge 0, \qquad E[S] = \frac{1}{\mu}.
$$

### 5.3 Recommendation: lognormal for the main model

**Decision D1 — Recommended and requires approval.** Use the lognormal distribution for service time in the main model, and keep the exponential only as a special validation case in §12.

**Justification.** Investigation work is not memoryless. An analyst who has already spent 10 minutes on an alert is not equally likely to finish in the next minute as one who just started. Real service times are right-skewed with a typical value away from zero and a long tail of difficult cases. The lognormal gives that shape, keeps times positive, and lets the mean and the spread be set separately through $\tau_{s,v}$ and $\sigma$. The exponential is kept for validation because it is the only service distribution with a closed-form M/M/c result.

**Lognormal definition.** $S \sim \operatorname{LogN}(m, \sigma^2)$ means $\ln S \sim \mathcal{N}(m, \sigma^2)$.

**Equation (5.1) — Mean and median**

$$
E[S] = \exp\left(m + \frac{\sigma^2}{2}\right), \qquad \operatorname{Median}(S) = \exp(m).
$$

**Equation (5.2) — Parameterisation from a chosen mean**

If the modeller chooses a mean $\tau$ and a shape $\sigma$, the log-mean is

$$
m = \ln(\tau) - \frac{\sigma^2}{2}.
$$

**Equation (5.3) — Variance and coefficient of variation**

$$
\operatorname{Var}(S) = \left(\exp(\sigma^2) - 1\right) \exp(2m + \sigma^2), \qquad CV(S) = \sqrt{\exp(\sigma^2) - 1}.
$$

**Numerical example.** Take $\tau = 10$ minutes, $\sigma = 0.6$. Then $m = \ln(10) - 0.18 = 2.3026 - 0.18 = 2.1226$. Median $= \exp(2.1226) = 8.35$ minutes. $CV = \sqrt{\exp(0.36)-1} = \sqrt{0.433} = 0.658$. Standard deviation $= 6.58$ minutes. So a typical investigation is about 8 minutes, the average is 10 because of the long tail, and about 5% of services exceed roughly 25 minutes.

**Baseline shape.** $\sigma = 0.6$ for all severity and verdict classes **(ASSUMPTION — REQUIRES APPROVAL)**. One shape keeps the model manageable. A future version could use a larger $\sigma$ for Critical cases.

### 5.4 Service time depends on severity and verdict

**Equation (5.4)**

$$
S_j \mid (s_j = s, v_j = v) \sim \operatorname{LogN}\left(m_{s,v}, \sigma^2\right), \quad \text{where } m_{s,v} = \ln(\tau_{s,v}) - \frac{\sigma^2}{2}.
$$

Baseline mean service times $\tau_{s,v}$ in minutes **(ASSUMPTION — REQUIRES APPROVAL)**:

| Severity $s$ | $\tau_{s,TP}$ (minutes) | $\tau_{s,FP}$ (minutes) | Reason |
|---|---|---|---|
| Critical | 25 | 12.5 | Real critical cases need deep checks; FP critical cases are cleared faster once ruled out |
| High | 18 | 9 | — |
| Medium | 12 | 6 | — |
| Low | 7 | 3.5 | Low cases are usually quick triage |

FP service is set to half the TP service for the same severity. That is a modelling choice, not a measured fact. It encodes the idea that ruling out a false alarm is faster than confirming and scoping a real incident.

**Derived overall mean service time (raw alerts, no correlation).**

**Equation (5.5)**

$$
\bar{\tau} = \sum_{s \in \mathcal{S}} p_s \left[ (1 - f_s)\tau_{s,TP} + f_s \tau_{s,FP} \right].
$$

**Numerical example.** Using the baselines in §4 and §5:

- Critical: $0.85(25) + 0.15(12.5) = 23.125$
- High: $0.70(18) + 0.30(9) = 15.30$
- Medium: $0.50(12) + 0.50(6) = 9.00$
- Low: $0.35(7) + 0.65(3.5) = 4.725$

$$
\bar{\tau} = 0.08(23.125) + 0.22(15.30) + 0.35(9.00) + 0.35(4.725) = 10.02 \text{ minutes.}
$$

Hence the mean service rate per analyst is

$$
\bar{\mu} = \frac{60}{\bar{\tau}} = \frac{60}{10.02} \approx 5.99 \text{ alerts per hour per analyst.}
$$

This number is used only for the theoretical utilisation in §11. The simulation itself draws each service time from its own lognormal distribution; it never uses $\bar{\tau}$ as a service time.

### 5.5 Service time for a correlated group

Let incident $j$ contain $n_j$ raw alerts, with root service time $S_j^{root}$ drawn as in §5.4 from the root alert's severity and verdict.

**Equation (5.6) — Group service time (proposed)**

$$
S_j = S_j^{root} + \delta^{corr} \cdot (n_j - 1),
$$

where $\delta^{corr} = 2$ minutes per additional child **(ASSUMPTION — REQUIRES APPROVAL)**.

- If $n_j = 1$, $S_j = S_j^{root}$. No change.
- If $n_j = 4$, $S_j = S_j^{root} + 6$ minutes. Investigating four grouped alerts costs 6 extra minutes, not three extra full investigations. The formula is subadditive by design: grouping saves work.
- The formula is additive and simple, so it can be tested and explained. A multiplicative alternative would make large groups grow too fast and would be harder to justify without data.

**Assumption A4.** Group service time is the root service plus a fixed extra per child. The root's severity and verdict determine the base. Children do not each draw a full service time. This is a deliberate simplification.

> **شرح بالمصري:**
> وقت التحقيق مش ثابت، وبيتوزع توزيع لوغ-نورمال، يعني معظم التحقيقات بتاخد وقت قريب من المتوسط، وقليل منها بيطوّل أوي. اخترنا اللوغ-نورمال بدل الأسي لأن الأسي بيقول إن التحقيق ممكن يخلص في ثواني كتير، وده مش واقعي، وكمان الأسي بيفترض إن اللي بقاله 10 دقائق بيحقق فرصته في الخلاص زي اللي لسه بادئ، وده مش صح. والتحقيق في تنبيه حرج حقيقي أطول من المنخفض الكاذب. ولو مجموعة تنبيهات اتدمجت في حادث واحد، وقت التحقيق بيبقى وقت التنبيه الأصلي زائد دقيقتين لكل تنبيه زيادة، مش تحقيق كامل لكل واحد، وده هو التوفير اللي الدمج بيعمله.

---

## 6. Queueing and Analyst Resource Model

### 6.1 The system as a multi-server queue

The analyst team is a multi-server queue with $c$ identical parallel servers, an unlimited waiting room, and a single queue feeding all servers. In Kendall notation the baseline is $M/G/c$ in general, and $M/M/c$ only in the special validation case where service is exponential and there is one class. The full model is a multi-class $M/G/c$ queue with time-varying arrivals and optional correlation; the baseline discipline is FIFO, and severity-priority is the non-preemptive alternative in Scenario D.

- **Servers:** $c$ analysts. Baseline $c = 2$.
- **Queue discipline:** one shared queue, ordered by policy in §6.2.
- **Service:** non-preemptive, see §6.3.

### 6.2 Scheduling policies

Let $\pi(s)$ be the priority number of severity $s$. A smaller number means higher priority.

**Equation (6.1) — Priority numbers**

$$
\pi(C) = 0, \quad \pi(H) = 1, \quad \pi(M) = 2, \quad \pi(L) = 3.
$$

**Policy P1 — FIFO.** All incidents have the same priority. Order is by submission time $t_j^{sub}$, then by arrival time $t_j^{arr}$ for ties. This is the fair baseline.

**Policy P2 — Severity-priority.** When an analyst becomes free, the waiting incident with the smallest $\pi(s)$ is chosen. Within the same severity, order is FIFO by $t_j^{sub}$.

**Tie-breaking rule.** If two incidents have the same severity and the same submission time, the one with the earlier root arrival time goes first. If still tied, the smaller incident id goes first. Ties must be deterministic so replications are reproducible.

### 6.3 Non-preemptive priority — the key rule

**Non-preemptive means:** a Critical alert may move ahead of waiting alerts, but it **cannot** interrupt an investigation already in progress. The analyst finishes the current incident, then takes the highest-priority waiting incident.

**Plain language.** Priority changes who is next, not who is interrupted. This matters for the results: even under priority, a Critical alert that arrives while all analysts are busy with long Low investigations must wait for at least one of them to finish.

**Numerical example.** Two analysts are busy. Analyst 1 is 2 minutes into a 20-minute Low investigation. Analyst 2 is 1 minute into a 15-minute Medium investigation. A Critical alert arrives now. It jumps the queue, but it still waits $\min(18, 14) = 14$ minutes for the first analyst to free, unless another incident finishes earlier. Priority does not make waiting zero.

### 6.4 Queue, waiting, service, and response

For incident $j$:

**Equation (6.2) — Analyst-queue waiting time**

$$
W_j^q = t_j^{start} - t_j^{sub}, \qquad W_j^q \ge 0.
$$

**Equation (6.3) — Incident response time**

$$
R_j^{inc} = t_j^{end} - t_j^{sub} = W_j^q + S_j.
$$

For raw alert $i$ belonging to incident $j(i)$:

**Equation (6.4) — Raw-alert queue waiting time**

$$
W_i^q = t_{j(i)}^{start} - t_i^{sub}.
$$

**Equation (6.5) — Raw-alert total waiting time including correlation**

$$
W_i^{tot} = t_{j(i)}^{start} - t_i^{arr} = D_i^{corr} + W_i^q,
$$

where $D_i^{corr}$ is defined in §7.

**Equation (6.6) — Raw-alert response time**

$$
R_i = t_{j(i)}^{end} - t_i^{arr} = D_i^{corr} + W_i^q + S_{j(i)}.
$$

**Equation (6.7) — Queue length**

$$
Q(t) = \text{number of incidents submitted but not yet in service at time } t.
$$

$Q(t)$ counts incidents waiting, not analysts busy and not raw alerts. The incident count and the raw-alert count differ when correlation is on; the report must say which one is plotted.

### 6.5 Starvation of Low-severity alerts

Under severity-priority, Low alerts are served only when no Critical, High, or Medium incident is waiting. If the arrival rate of higher severities is high enough, Low waiting time grows without bound even while the system as a whole is stable. That is starvation.

**How the model handles it.** The model does not prevent starvation. It measures it. Mean and 95th percentile waiting time are reported separately for Low alerts, and the Low SLA violation rate is reported alongside the Critical rate. A policy that helps Critical alerts but makes Low waiting time explode is visible in the results and must be discussed, not hidden by reporting only an overall average.

**When starvation is expected.** In the baseline, higher severities are $0.08 + 0.22 + 0.35 = 0.65$ of arrivals, so Low alerts are 35%. With $\lambda_0 = 9$ and $c = 2$, the system is stable overall, so Low alerts will wait longer under priority than under FIFO, but they will still be served. Starvation becomes severe in the surge and in the $c = 1$ staffing case, and those are the cases where the experiment is designed to show it.

> **شرح بالمصري:**
> عندنا $c$ محللين وطابور واحد. في نظام FIFO اللي ييجي الأول يتحقق الأول. وفي نظام الأولوية، الحرج بيتقدم على الكل، وبعدين العالي، وبعدين المتوسط، وبعدين المنخفض، وداخل نفس الدرجة اللي ييجي الأول يتعالج الأول. بس مهم أوي: الأولوية مش بتقطع تحقيق شغال. لو محلل ماسك تحقيق منخفض ولسه مخلصش، التنبيه الحرج لازم يستناه يخلص. وده ممكن يخلي التنبيهات المنخفضة تستنى كتير أوي في نظام الأولوية، وده اسمه تجويع، وهنقيسه ونعرضه بوضوح مش نخبيه.

---


## 7. Correlation Model

### 7.1 Purpose

Correlation groups raw alerts that are probably about the same underlying event, so the analyst investigates once instead of many times. The model is deliberately simple and fully implementable. It is not a real correlation engine.

### 7.2 Grouping rule

An incident group is defined by a key and a window.

**Key.** Two raw alerts can belong to the same group only if they share:

$$
\text{key}(i) = (u_i, s_i),
$$

that is, the same source and the same severity.

**Window.** Let $W^{corr}$ be the correlation window in minutes. Baseline $W^{corr} = 10$ minutes **(ASSUMPTION — REQUIRES APPROVAL)**.

**Formation rule.**

- The first alert with a given key that is not already in an open group becomes the **root alert** of a new group. Its arrival time is $t^{root}$.
- The group stays **open** for arrivals with the same key in the interval $(t^{root}, t^{root} + W^{corr}]$.
- Every matching alert arriving in that interval becomes a **child alert** of the group.
- At time $t^{root} + W^{corr}$ the group **closes**. No later alert can join it, even with the same key. A later matching alert starts a new group.
- The closed group becomes one incident $j$ and is submitted to the analyst queue at $t_j^{sub} = t^{root} + W^{corr}$.

**Equation (7.1) — Submission time**

$$
t_j^{sub} = t_j^{root} + W^{corr}.
$$

If correlation is off, $W^{corr} = 0$ and $t_j^{sub} = t_j^{root} = t_i^{arr}$ for the single alert in the group.

### 7.3 Correlation delay

Correlation delay is the time an alert spends in the correlation buffer before it reaches the analyst queue. It is **not** analyst-queue waiting time.

**Equation (7.2) — Correlation delay for raw alert $i$ in incident $j$**

$$
D_i^{corr} = t_j^{sub} - t_i^{arr}.
$$

- For the root alert, $D_i^{corr} = W^{corr}$, the full window.
- For a child arriving $d$ minutes after the root, $D_i^{corr} = W^{corr} - d$, smaller.
- If correlation is off, $D_i^{corr} = 0$ for all $i$.

**Why measure it separately.** Correlation trades delay for work. It saves analyst time but it delays the root alert by a full window even if an analyst is free. If $D^{corr}$ were mixed into $W^q$, the model would blame analysts for a delay caused by the correlation buffer. The report therefore shows both components, as in Equation (6.5).

**Numerical example.** $W^{corr} = 10$ minutes. Root arrives at $t = 0$, child 1 at $t = 3$, child 2 at $t = 8$. The group closes at $t = 10$ and is submitted then. Delays: root 10 minutes, child 1 seven minutes, child 2 two minutes. If an analyst is free at $t = 10$, service starts at $t = 10$. The root waited 10 minutes for correlation and 0 minutes in the analyst queue.

### 7.4 Group service time

Group service time is defined in §5.5, repeated here for completeness:

$$
S_j = S_j^{root} + \delta^{corr} \cdot (n_j - 1), \qquad \delta^{corr} = 2 \text{ minutes}.
$$

The incident inherits the source, severity, and verdict of its root alert for service-time and SLA purposes. Children keep their own arrival times and their own SLA thresholds, because SLA is measured per raw alert in §10.

### 7.5 Effect on workload

Let $N^{raw}$ be raw alerts and $N^{inc}$ incidents in a replication.

**Equation (7.3) — Compression ratio**

$$
\kappa = \frac{N^{inc}}{N^{raw}}, \qquad 0 < \kappa \le 1.
$$

**Equation (7.4) — Correlation reduction**

$$
\rho^{corr} = 1 - \kappa = \frac{N^{raw} - N^{inc}}{N^{raw}}.
$$

- $\kappa = 1$ means no grouping happened.
- $\kappa = 0.83$ means 100 raw alerts became 83 incidents, a 17% reduction in service tasks.

**Effective arrival rate of incidents.** Approximately,

$$
\lambda^{eff} \approx \lambda_0 \cdot E[\kappa],
$$

where $E[\kappa]$ is the expected compression. This is an approximation because $\kappa$ is random and depends on the arrival pattern. The simulation measures $\kappa$ per replication; the formula is only for pre-run utilisation estimates.

**Numerical example.** Suppose in a replication $N^{raw} = 72$ and $N^{inc} = 60$. Then $\kappa = 60/72 = 0.833$ and $\rho^{corr} = 0.167$. Effective incident rate $\approx 9 \times 0.833 = 7.5$ per hour. Theoretical utilisation falls from 0.75 to about 0.63; see §11.

### 7.6 Accounting — merged alerts are not lost

Every raw alert is in exactly one incident, and every incident is counted once. The accounting identity in §10.7 must hold in every replication:

$$
N^{raw} = N^{completed, raw} + N^{pending, raw},
$$

where a raw alert is completed when its incident completes, and pending when its incident has not completed by $T^{end}$. Merged alerts are completed with their incident. They are never counted as lost, dropped, or completed separately.

> **شرح بالمصري:**
> الدمج يعني لو كذا تنبيه من نفس المصدر ونفس الخطورة وصلوا ورا بعض في خلال 10 دقائق، بنجمعهم في حادث واحد. أول تنبيه هو الأصل، والباقي ولاد. المجموعة بتتقفل بعد 10 دقائق وبعدين تدخل طابور المحللين. ده بيوفر شغل لأن المحلل بيحقق مرة واحدة بدل 4 مرات، بس بيدفع تمنه تأخير: التنبيه الأصلي بيستنى الـ 10 دقائق كاملة حتى لو فيه محلل فاضي. فلازم نحسب تأخير الدمج لوحده، وتأخير الطابور لوحده، وما نعتبرش التنبيهات المدموجة ضاعت، هي بتخلص مع الحادث بتاعها.

---

## 8. Escalation Model

### 8.1 Version 1.0 rule — flag only

Escalation in version 1.0 is a **logged flag only**. It does not change queue priority, does not interrupt an analyst, and does not reroute an alert to a different queue or analyst. This restriction is deliberate. If escalation changed priority silently, the experiment could not tell whether a result came from the scheduling policy or from escalation.

### 8.2 Escalation rules

For incident $j$, let $e_j = 1$ if escalated, else $0$.

**Equation (8.1)**

$$
e_j = \mathbf{1}\{s_j = C \text{ and } v_j = TP\} \;\lor\; \mathbf{1}\{W_j^q > \theta^{esc}\},
$$

where $\lor$ is logical OR and $\theta^{esc} = 60$ minutes **(ASSUMPTION — REQUIRES APPROVAL)**.

- **Rule E1:** A Critical True Positive is always escalated, even if it waited 0 minutes.
- **Rule E2:** Any incident whose analyst-queue waiting time exceeds 60 minutes is escalated, whatever its severity.

A raw alert $i$ in incident $j$ inherits the flag: $e_i = e_{j(i)}$.

### 8.3 Severity priority versus escalation

| Concept | What it does in v1.0 | When it is decided |
|---|---|---|
| Severity priority $\pi(s)$ | Decides who is next in the queue | At submission, from severity alone |
| Escalation flag $e_j$ | Records that the incident needed higher attention | At completion of waiting (Rule E2) or from Critical TP status (Rule E1); it is only a record |

**Plain language.** Priority is a scheduling decision. Escalation is a label. In a real SOC an escalation might page a senior analyst. In this model it does not, because the project has one analyst pool and no senior tier. A future version could add a second tier, but version 1.0 must not pretend to have one.

**Numerical example.** In a baseline shift with about 6 Critical alerts, about 85% are TP, so about 5 Critical TP incidents are escalated by Rule E1. If 3 other incidents wait more than 60 minutes, total escalations are about 8 per shift. The exact number is a simulation output, not a parameter.

> **شرح بالمصري:**
> التصعيد في النسخة دي مجرد علامة بتتسجل، مش بيغيّر الطابور ولا بيقطع شغل محلل ولا بيحوّل التنبيه لمكان تاني. فيه قاعدتين: أي تنبيه حرج وحقيقي بيتصعّد على طول، وأي تنبيه يستنى في الطابور أكتر من 60 دقيقة بيتصعّد برضه. الفرق مهم: الأولوية بتحدد مين اللي بعده في الطابور، والتصعيد مجرد تسجيل إن الحادث ده كان محتاج اهتمام أعلى.

---

## 9. Simulation Time and Termination

### 9.1 Horizons

- **Arrival horizon $H$.** New raw alerts are generated only in $[0, H^{min}]$, where $H^{min} = 60H$. Baseline $H = 8$ hours, so $H^{min} = 480$ minutes.
- **Drain period.** After $H^{min}$, no new alerts are generated. Incidents already submitted, waiting, or in service are allowed to finish.
- **Final time $T^{end}$.** The clock time when the last incident finishes, or when the drain timeout expires, whichever is first. $T^{end} \ge H^{min}$.

### 9.2 Drain timeout and pending work

Let $D^{drain} = 240$ minutes **(ASSUMPTION — REQUIRES APPROVAL)**.

**Rule.** The simulation runs until either all incidents are complete or the clock reaches $H^{min} + D^{drain}$. If the timeout is reached first, the run stops.

**Pending alerts.** An incident that has not completed by $T^{end}$ is **pending**, not completed. Its raw alerts are counted in $N^{pending, raw}$ in §10. They are excluded from mean waiting-time and mean response-time calculations, because their waiting and response times are censored — they have no end time. They are included in the pending count, in the queue-length time series, and in the accounting identity. They are never reported as completed.

**Why a timeout is needed.** In an unstable configuration, $\rho \ge 1$, the queue never drains. Without a timeout the simulation would run forever in simulated time. The timeout bounds the run and makes instability visible as a large pending count.

**Numerical example.** $H = 8$ hours, $D^{drain} = 4$ hours. Latest allowed $T^{end} = 720$ minutes. If the last incident finishes at 510 minutes, $T^{end} = 510$ and $N^{pending, raw} = 0$. If 12 raw alerts are still waiting at 720 minutes, $T^{end} = 720$ and $N^{pending, raw} = 12$.

### 9.3 Which interval is used for which metric

| Metric | Time interval used |
|---|---|
| Throughput, arrival counts, severity mix | Arrival horizon $[0, H^{min}]$ for arrivals; completions counted up to $T^{end}$ |
| Mean waiting and response time | Completed incidents and raw alerts only, with times measured as in §6.4 |
| Mean queue length $L_q$ | Integral over $[0, T^{end}]$, see §10.5 |
| Utilisation | Busy time over $[0, T^{end}]$, see §10.6; also reported over $[0, H^{min}]$ for comparison |
| SLA violations | Completed raw alerts only, plus pending alerts reported separately as a distinct category |

**Warm-up.** Version 1.0 uses **no warm-up deletion**. The system starts empty and idle at $t = 0$, and all time from 0 is included. This is a stated simplification. A real SOC never starts empty, but a warm-up period would need a longer horizon and a justification for its length. The empty-start bias is largest in the first minutes and small over an 8-hour shift. It is listed as a limitation in §16.

> **شرح بالمصري:**
> بنولّد تنبيهات لمدة 8 ساعات بس، وبعدين نوقف التوليد ونسيب الشغل اللي موجود يخلص. دي فترة التصفية. ولو الشغل مخلصش خلال 4 ساعات إضافية، بنوقف ونحسب الباقي على إنه معلّق، مش مكتمل. وممنوع نحسب تنبيه معلّق على إنه خلص. ولو النظام غير مستقر والطابور مش بيخلص، المهلة دي هي اللي بتمنع المحاكاة من إنها تشتغل للأبد، وعدد المعلّقين هو الدليل على عدم الاستقرار.

---

## 10. Performance Measures

All measures in this section are defined **per replication $m$** first. Aggregation across replications is in §14. Let $\mathcal{J}^{comp}_m$ be completed incidents in replication $m$, and $\mathcal{I}^{comp}_m$ completed raw alerts. Let $N^{comp, inc}_m = \lvert \mathcal{J}^{comp}_m \rvert$ and $N^{comp, raw}_m = \lvert \mathcal{I}^{comp}_m \rvert$.

### 10.1 Mean waiting, response, and service time

**Equation (10.1) — Mean analyst-queue waiting time, incidents**

$$
\bar{W}^q_m = \frac{1}{N^{comp, inc}_m} \sum_{j \in \mathcal{J}^{comp}_m} W_j^q \quad \text{[minutes]}.
$$

**Equation (10.2) — Mean raw-alert total waiting time**

$$
\bar{W}^{tot}_m = \frac{1}{N^{comp, raw}_m} \sum_{i \in \mathcal{I}^{comp}_m} W_i^{tot} \quad \text{[minutes]}.
$$

**Equation (10.3) — Mean response time, raw alerts**

$$
\bar{R}_m = \frac{1}{N^{comp, raw}_m} \sum_{i \in \mathcal{I}^{comp}_m} R_i \quad \text{[minutes]}.
$$

**Equation (10.4) — Mean service time, incidents**

$$
\bar{S}_m = \frac{1}{N^{comp, inc}_m} \sum_{j \in \mathcal{J}^{comp}_m} S_j \quad \text{[minutes]}.
$$

Each mean is also computed **by severity**: restrict the sum to alerts or incidents with $s_i = s$ or $s_j = s$, and divide by the completed count in that severity. The by-severity means are the primary results; the overall mean alone can hide a Critical problem behind many fast Low alerts.

**Percentiles.** For Critical waiting time, report the mean and the 95th percentile. The 95th percentile $W^{q, C}_{95}$ is the value below which 95% of completed Critical waiting times fall. Percentiles are computed from the empirical distribution of completed alerts, not from a fitted distribution.

### 10.2 Throughput

**Equation (10.5) — Throughput, incidents**

$$
X^{inc}_m = \frac{N^{comp, inc}_m}{H} \quad \text{[incidents / hour]}.
$$

**Equation (10.6) — Throughput, raw alerts**

$$
X^{raw}_m = \frac{N^{comp, raw}_m}{H} \quad \text{[alerts / hour]}.
$$

Throughput is divided by the arrival horizon $H$, not by $T^{end}$, so that scenarios with the same $H$ are comparable. If there are no pending alerts, $X^{raw}_m$ is close to the arrival rate $\lambda_0$ averaged over the shift, including any surge. If there are pending alerts, throughput is lower than the arrival rate, and the gap is the pending count divided by $H$.

**Numerical example.** $N^{comp, raw} = 70$, $H = 8$. $X^{raw} = 70/8 = 8.75$ alerts per hour, against an arrival rate of 9. The gap of 0.25 per hour is 2 pending alerts.

### 10.3 Queue length — time-weighted, not sampled

Let $Q(t)$ be the number of incidents waiting at time $t$, as in §6.4.

**Equation (10.7) — Mean queue length (required formula)**

$$
L^q_m = \frac{1}{T^{end}_m} \int_{0}^{T^{end}_m} Q(t) \, dt \quad \text{[incidents]}.
$$

**Plain language.** The integral adds up queue length multiplied by how long it stayed at that length. A queue of 5 for 30 minutes contributes $5 \times 0.5 = 2.5$ incident-hours. Dividing by total time gives the time-average. This is the correct definition. A simple average of occasional samples would depend on when the samples were taken and would be wrong if the queue changes quickly.

**Numerical example.** Over 1 hour, $Q(t) = 5$ for 30 minutes and $0$ for 30 minutes. $L^q = (5 \times 0.5 + 0 \times 0.5)/1 = 2.5$ incidents.

**Equation (10.8) — Maximum queue length**

$$
Q^{max}_m = \max_{0 \le t \le T^{end}_m} Q(t) \quad \text{[incidents]}.
$$

The maximum is reported alongside the mean, because a system with a low mean but a short spike to 20 waiting incidents behaved very differently during the spike.

### 10.4 SLA violations

Let $\theta_s^{SLA}$ be the SLA waiting threshold for severity $s$. Baseline **(ASSUMPTION — REQUIRES APPROVAL)**:

| Severity $s$ | $\theta_s^{SLA}$ (minutes) |
|---|---|
| Critical | 15 |
| High | 60 |
| Medium | 240 |
| Low | 480 |

The SLA in version 1.0 is on **analyst-queue waiting time $W^q$**, not on total waiting including correlation delay, and not on response time. This is stated explicitly so the SLA result is not confused by correlation delay. Correlation delay is reported separately.

**Equation (10.9) — SLA violation indicator**

$$
y_i^{SLA} = \mathbf{1}\{W_i^q > \theta_{s_i}^{SLA}\}.
$$

**Equation (10.10) — SLA violation count and rate, overall**

$$
V_m = \sum_{i \in \mathcal{I}^{comp}_m} y_i^{SLA}, \qquad r^{SLA}_m = \frac{V_m}{N^{comp, raw}_m}.
$$

$V_m$ is a count, $r^{SLA}_m$ is a fraction, often shown as a percentage.

**Equation (10.11) — SLA violation rate by severity**

$$
r^{SLA}_{m,s} = \frac{\sum_{i \in \mathcal{I}^{comp}_m, \, s_i = s} y_i^{SLA}}{N^{comp, raw}_{m,s}}.
$$

Pending alerts are **not** counted as SLA violations in $V_m$, because their waiting time is censored. They are reported as a separate pending count. Counting them as violations without an end time would be a modelling error.

### 10.5 Analyst utilisation — empirical

Let $B_a(t) = 1$ if analyst $a$ is busy at time $t$, else $0$. Total busy analyst-minutes in replication $m$ is $\sum_{a=1}^{c} \int_0^{T^{end}_m} B_a(t) \, dt$, which equals $\sum_{j} S_j$ over completed and partially served incidents, but the integral form is the definition.

**Equation (10.12) — Empirical utilisation**

$$
U_m = \frac{1}{c \cdot T^{end}_m} \sum_{a=1}^{c} \int_{0}^{T^{end}_m} B_a(t) \, dt, \qquad 0 \le U_m \le 1.
$$

- $U_m$ is a fraction. $U_m = 0.75$ means analysts were busy 75% of available time.
- Utilisation is also reported per analyst if needed, but the headline measure is the team average.

**Numerical example.** $c = 2$, $T^{end} = 480$ minutes, total busy time $= 720$ analyst-minutes. $U = 720 / (2 \times 480) = 0.75$.

### 10.6 Other counts

| Symbol | Definition | Unit |
|---|---|---|
| $N^{raw}_m$ | Raw alerts generated | alerts |
| $N^{inc}_m$ | Incidents created | incidents |
| $N^{comp, raw}_m$ | Raw alerts completed | alerts |
| $N^{comp, inc}_m$ | Incidents completed | incidents |
| $N^{pend, raw}_m$ | Raw alerts pending at $T^{end}$ | alerts |
| $E_m$ | Escalated incidents, $\sum_j e_j$ | incidents |
| $\kappa_m$, $\rho^{corr}_m$ | Compression and reduction, §7.5 | — |
| $\bar{W}^{q, C}_m$, $W^{q, C}_{95, m}$ | Critical mean and 95th percentile queue waiting time | minutes |

### 10.7 Accounting identity — must hold

**Equation (10.13)**

$$
N^{raw}_m = N^{comp, raw}_m + N^{pend, raw}_m.
$$

**Equation (10.14)**

$$
N^{inc}_m = N^{comp, inc}_m + N^{pend, inc}_m.
$$

If either identity fails in a replication, the run is invalid and the test must fail. This is the strongest internal check in the project.

> **شرح بالمصري:**
> المقاييس دي هي اللي هنحكم بيها على النظام. متوسط الانتظار ومتوسط زمن الاستجابة ومتوسط الخدمة، والإنتاجية يعني كام تنبيه خلص في الساعة، ومتوسط طول الطابور ولازم يتحسب بالتكامل على الزمن مش بمتوسط عينات عشوائية، وأقصى طول طابور، ونسبة انشغال المحللين، ومخالفات الـ SLA بعددها ونسبتها لكل درجة خطورة، وتأخير الحرج بالمتوسط و 95th percentile. والـ SLA هنا على انتظار الطابور بس، مش على تأخير الدمج. والتنبيهات المعلّقة لا تتحسب مكتملة ولا مخالفة، بتتعد لوحدها. وفي الآخر لازم المعادلة تظبط: اللي اتولد يساوي اللي خلص زائد اللي معلّق، وإلا التشغيلة بايظة.

---

## 11. Utilization and Stability

### 11.1 Theoretical utilisation — homogeneous M/M/c approximation

For a simple homogeneous system with one class, arrival rate $\lambda$ and mean service rate $\mu$ per server, offered load in Erlangs is $a = \lambda / \mu$.

**Equation (11.1)**

$$
\rho = \frac{\lambda}{c \mu} = \frac{a}{c}.
$$

- $\lambda$: alerts per hour.
- $\mu$: alerts per hour per analyst, $\mu = 60 / \bar{\tau}$ if $\bar{\tau}$ is mean service time in minutes.
- $c$: number of analysts.
- $\rho$: fraction, dimensionless.

**Equation (11.2) — Stability condition**

$$
\rho < 1.
$$

If $\rho < 1$, the system can be stable in the long run: on average, service capacity exceeds arrivals. If $\rho \ge 1$, arrivals exceed capacity on average, the queue grows without bound, and no steady state exists.

**Numerical example — baseline.** $\lambda_0 = 9$, $\bar{\tau} = 10.02$ minutes, $\bar{\mu} = 5.99$, $c = 2$.

$$
\rho = \frac{9}{2 \times 5.99} = \frac{9}{11.98} \approx 0.75.
$$

The baseline is stable in theory, with 25% spare capacity on average. With $c = 1$, $\rho = 9/5.99 = 1.50$, unstable. With $c = 3$, $\rho = 0.50$. With $c = 5$, $\rho = 0.30$.

**With correlation.** Replace $\lambda$ by $\lambda^{eff} \approx \lambda_0 \kappa$. If $\kappa = 0.83$, $\lambda^{eff} \approx 7.5$ and $\rho^{eff} \approx 0.63$ for $c = 2$. Correlation improves theoretical stability.

**During a surge.** $\lambda^{surge} = 22.5$, $\rho^{surge} = 22.5/11.98 \approx 1.88$ for $c = 2$. The system is temporarily unstable. That does not mean the run is invalid. It means the queue builds during the surge and drains after it. Stability in §11.2 is a long-run condition; a short unstable interval is allowed and is the point of Scenario B.

### 11.2 Why Equation (11.1) is only an approximation here

Equation (11.1) is exact only for a homogeneous system with a single arrival rate and a single mean service time. The full model violates that in five ways:

1. **Multiple classes.** Service time depends on severity and verdict. $\bar{\mu}$ is a weighted average, not a single service rate. The average hides that Critical service is much longer than Low service.
2. **Priority.** Priority changes waiting time by class, but it does not change total work. Equation (11.1) says nothing about who waits.
3. **Time-varying arrivals.** $\lambda(t)$ changes during a surge. A single $\lambda$ cannot describe both normal and surge periods.
4. **Correlation.** Correlation changes the arrival rate of service tasks from $\lambda_0$ to $\lambda^{eff}$, and changes service time through Equation (5.6).
5. **Lognormal service.** The M/M/c formula assumes exponential service. Lognormal service with the same mean gives different waiting times, usually longer when variance is high.

**Consequence.** Use $\rho$ from Equation (11.1) as a **pre-run warning**, not as a prediction of waiting time. If $\rho \ge 1$ for the normal period, warn the user and expect a large pending count. If $\rho < 1$, do not claim the system is fast; run the simulation and measure.

### 11.3 Empirical utilisation

Empirical utilisation $U_m$ is defined in Equation (10.12). It is measured from busy time, not from $\lambda$ and $\mu$. In a stable run with no pending work, $U_m$ is close to $\rho$. In a run with pending work, $U_m$ is close to 1 because analysts are almost always busy, while $\rho$ may be above 1. The gap between $U_m$ and $\rho$ is itself diagnostic: if $U_m \approx 1$ and pending count is large, the system was saturated.

**What happens when estimated utilisation reaches or exceeds 1.** The dashboard must show a clear warning before running. The experiment runner must still allow the run, because unstable cases are part of Scenarios C and E, but the report must label the run unstable, report the pending count prominently, and not report mean waiting time as if it were a steady-state value. Mean waiting time in an unstable run depends on the horizon and the drain timeout, not only on the system.

> **شرح بالمصري:**
> الاستغلال rho هو الحمل على النظام: معدل الوصول مقسوم على قدرة الخدمة. لازم يكون أقل من 1 عشان النظام يستقر، يعني المحللين يقدروا يخلصوا اللي بييجي في المتوسط. في الوضع الأساسي عندنا rho حوالي 0.75 مع محللين، يعني مستقر. مع محلل واحد rho حوالي 1.5، يعني غير مستقر والطابور هيكبر للأبد. بس المعادلة دي تقريبية بس، لأنها بتفترض نوع واحد من التنبيهات وخدمة أسية ومعدل ثابت، واحنا عندنا 4 درجات خطورة وأولوية و Surge ودمج وخدمة لوغ-نورمال. فهنستخدمها كتحذير قبل التشغيل، والنتيجة الحقيقية هنقيسها من وقت انشغال المحللين فعلًا.

---

## 12. Analytical Validation

### 12.1 Purpose

Validation checks that the simulation engine is correct in a case where the answer is known from theory. It does not prove the full model is correct. It proves the engine can reproduce queueing theory when the model is reduced to the theory's assumptions.

### 12.2 M/M/c reference case — assumptions

The reference case requires **all** of the following:

- One arrival class only: a single severity, a single source, all TP or a single fixed service distribution.
- Poisson arrivals with constant rate $\lambda$, no surge.
- Exponential service with rate $\mu$, i.e. mean $1/\mu$.
- $c$ identical servers, FIFO, unlimited queue.
- Correlation off.
- Stationary, long-run behaviour, approximated by a long horizon and no warm-up deletion in the comparison, with the difference reported.

If any assumption is violated, the comparison is not valid and must not be reported as a validation.

### 12.3 Erlang-C

Let $a = \lambda / \mu$ be offered load in Erlangs, with $a < c$.

**Equation (12.1) — Erlang-C waiting probability**

$$
C(c, a) = \frac{ \frac{a^c}{c!} \cdot \frac{c}{c - a} }{ \sum_{k=0}^{c-1} \frac{a^k}{k!} + \frac{a^c}{c!} \cdot \frac{c}{c - a} }.
$$

$C(c, a)$ is the probability that an arriving alert must wait, that is, all $c$ analysts are busy.

### 12.4 Expected waiting time and queue length

**Equation (12.2) — Expected queue waiting time**

$$
E[W^q] = \frac{C(c, a)}{c\mu - \lambda}.
$$

The denominator is in the same time unit as $\lambda$ and $\mu$. If $\lambda$ and $\mu$ are per hour, $E[W^q]$ is in hours; multiply by 60 for minutes.

**Equation (12.3) — Expected queue length**

$$
E[L^q] = \lambda \cdot E[W^q].
$$

**Equation (12.4) — Expected response time and system size**

$$
E[W] = E[W^q] + \frac{1}{\mu}, \qquad E[L] = \lambda \cdot E[W].
$$

### 12.5 Little's Law

**Equation (12.5) — Little's Law**

$$
L = \lambda W, \qquad L^q = \lambda W^q,
$$

where $L$ is mean number in system, $W$ is mean time in system, $L^q$ is mean number in queue, $W^q$ is mean waiting time, and $\lambda$ is the mean arrival rate. Little's Law holds very generally, under stability, and does not require Poisson arrivals or exponential service. It is therefore a second, independent check: the simulation's measured $L^q$ from Equation (10.7) should be close to $\lambda \bar{W}^q$ from the same run.

### 12.6 Worked example

Take the validation case $\lambda = 6$ per hour, mean service $10$ minutes, so $\mu = 6$ per hour, $c = 2$.

- $a = 6/6 = 1.0$ Erlang. $\rho = a/c = 0.50$.
- $\sum_{k=0}^{1} a^k/k! = 1 + 1 = 2$.
- $a^c/c! = 1/2 = 0.5$. $c/(c-a) = 2/1 = 2$.
- $C(2, 1) = (0.5 \times 2) / (2 + 0.5 \times 2) = 1/3 \approx 0.333$.
- $E[W^q] = 0.333 / (12 - 6) = 0.0556$ hours $= 3.33$ minutes.
- $E[L^q] = 6 \times 0.0556 = 0.333$ incidents.
- $E[W] = 3.33 + 10 = 13.33$ minutes. $E[L] = 6 \times (13.33/60) = 1.33$ incidents.

**Validation criterion (proposal).** Run the M/M/c case for a long horizon with many replications. The simulated $\bar{W}^q$ should be within, for example, 15% of 3.33 minutes, or within its 95% confidence interval containing 3.33 minutes. The exact tolerance is a test parameter, not a theoretical constant, and will be recorded in the validation report. If the simulation is far from theory in this case, the engine is wrong, not the theory.

> **شرح بالمصري:**
> عشان نتأكد إن المحرك صح، هنختبره في حالة بسيطة ليها حل نظري معروف: نوع واحد من التنبيهات، ووصول بواسون، وخدمة أسية، و FIFO، وبدون Surge وبدون دمج. في الحالة دي فيه معادلات جاهزة اسمها Erlang-C بتحسب احتمال الانتظار ومتوسط الانتظار وطول الطابور. وفي مثالنا، لو بييجي 6 في الساعة ومتوسط الخدمة 10 دقائق ومحللين اتنين، متوسط الانتظار النظري 3.33 دقيقة. لو المحاكاة طلعت قريب من كده، يبقى المحرك صح. ولو بعيد، يبقى فيه غلط في المحرك مش في النظرية. وقانون ليتل بيقول إن متوسط العدد في النظام يساوي معدل الوصول مضروب في متوسط الوقت في النظام، وده فحص تاني مستقل.

---

## 13. Experimental Design

### 13.1 Baseline configuration

The baseline is Scenario A. Every other scenario changes one factor from the baseline, or a stated combination, and keeps the rest controlled. Baseline values are in §17.2.

| Baseline element | Value |
|---|---|
| Analysts $c$ | 2 |
| Policy | FIFO (Scenario A baseline; severity-priority is the Scenario D alternative) |
| Arrival rate $\lambda_0$ | 9 alerts / hour |
| Horizon $H$ | 8 hours |
| Surge | Off |
| Correlation | Off in baseline A; on/off is Scenario G |
| FP rates | §4.4 |
| Severity mix | §4.3 |
| Replications $M^{rep}$ | 30, see §14 |

**Correction 2026-12-07 (Audit Phase B).** The architecture names Scenario A as "Baseline SOC with 2 analysts" without fixing its policy. Phase 1 proposed baseline A as severity-priority, labelled ASSUMPTION — REQUIRES APPROVAL. The approved decision (2026-12-07 audit) fixes baseline A to **FIFO**. Severity-priority is the alternative in Scenario D. All baseline numbers in this document that were computed for the priority baseline are therefore superseded by the FIFO baseline results in `experiments/results/`; the equations themselves are unchanged.

### 13.2 Scenarios A–H

For each scenario: research question, independent variable, controlled variables, dependent metrics, and expected trend as a hypothesis. An expected trend is a prediction to test, not a guaranteed result. If the simulation contradicts it, the simulation wins and the report must say so.

**Scenario A — Baseline, 2 analysts, FIFO**

- Question: What is normal performance with 2 analysts?
- Independent: none, this is the reference.
- Controlled: $\lambda_0 = 9$, $H = 8$, FIFO, no surge, correlation off, baseline FP.
- Dependent: all metrics in §10, especially $\bar{W}^{q,C}$, $r^{SLA}$, $U$.
- Expected: stable, $\rho \approx 0.75$, Critical mean waiting below 15 minutes on average but with some violations in unlucky replications.

**Scenario B — High volume / cyberattack surge**

- Question: How much does a surge degrade performance, and how long does recovery take?
- Independent: surge on, $\phi = 2.5$, $D^{surge} = 60$ minutes, $t^{surge} = 120$ minutes. Sub-cases: volume only, mix only, both.
- Controlled: $c = 2$, FIFO, baseline FP, correlation off.
- Dependent: $Q^{max}$, $\bar{W}^{q,C}$, $r^{SLA}$, pending count, queue-length time series.
- Expected: $Q^{max}$ and Critical waiting rise sharply during and after the surge; recovery takes longer than the surge itself.

**Scenario C — Staffing levels 1, 2, 3, 4, 5 analysts**

- Question: How does performance improve with each added analyst?
- Independent: $c \in \{1, 2, 3, 4, 5\}$.
- Controlled: $\lambda_0 = 9$, FIFO, no surge, correlation off.
- Dependent: $\bar{W}^q$ by severity, $r^{SLA}$, $U$, cost in §15.
- Expected: large improvement from 1 to 2 and 2 to 3, diminishing returns from 3 to 4 and 4 to 5; utilisation falls as $c$ rises; $c = 1$ is unstable ($\rho \approx 1.50$).

**Scenario D — FIFO versus severity-priority**

- Question: Does priority help Critical alerts enough to justify delaying Low alerts?
- Independent: policy $\in \{FIFO, Priority\}$.
- Controlled: $c = 2$, $\lambda_0 = 9$, no surge, correlation off.
- Dependent: $\bar{W}^q$ by severity, $W^{q,C}_{95}$, $r^{SLA}$ by severity.
- Expected: priority reduces Critical waiting and Critical SLA violations, increases Low waiting and Low violations; overall mean waiting is similar, the distribution changes.

**Scenario E — Different arrival rates**

- Question: How sensitive is the system to load?
- Independent: $\lambda_0 \in \{6, 9, 12, 15\}$ alerts per hour. These correspond to $\rho \approx 0.50, 0.75, 1.00, 1.25$ for $c = 2$ before correlation.
- Controlled: $c = 2$, FIFO, no surge, correlation off.
- Dependent: $\bar{W}^q$, $Q^{max}$, $r^{SLA}$, pending count.
- Expected: waiting grows non-linearly with $\lambda_0$; at $\lambda_0 = 12$ the system is at the stability edge and waiting is very sensitive to random variation; at 15 it is unstable with large pending counts.

**Scenario F — Different false-positive rates**

- Question: How much analyst time do false positives waste?
- Independent: FP scale factor. Low FP: multiply all $f_s$ by 0.5. Baseline: factor 1.0. High FP: multiply all $f_s$ by 1.5, capped at 0.95. This keeps the severity pattern while changing the level.
- Controlled: $c = 2$, $\lambda_0 = 9$, FIFO, no surge, correlation off.
- Dependent: $\bar{\tau}$ implied, $U$, $\bar{W}^q$, $r^{SLA}$, analyst busy time spent on FP.
- Expected: higher FP lowers mean service time because FP service is shorter, but it also increases the number of alerts that need any service; the net effect on waiting is measured, not assumed. The report must show FP busy-time share separately.

**Scenario G — Alert correlation on versus off**

- Question: How much does correlation reduce workload, and what delay does it cost?
- Independent: correlation $\in \{off, on\}$, $W^{corr} = 10$ minutes when on.
- Controlled: $c = 2$, $\lambda_0 = 9$, FIFO, no surge.
- Dependent: $\kappa$, $\rho^{corr}$, $\bar{W}^q$, $\bar{W}^{tot}$, $\bar{R}$, $U$.
- Expected: correlation reduces $N^{inc}$, $U$, and $W^q$, but increases $W^{tot}$ and $R$ for the root alert by up to $W^{corr}$; net response time may improve or worsen depending on queue length.

**Scenario H — Cost versus SLA optimisation**

- Question: What is the cheapest feasible staffing and policy?
- Independent: $c \in \{1, 2, 3, 4, 5\}$ and policy $\in \{FIFO, Priority\}$, 10 configurations.
- Controlled: $\lambda_0 = 9$, no surge, correlation off, cost and constraints in §15.
- Dependent: total cost, feasible set, recommended configuration.
- Expected: $c = 1$ is infeasible on SLA; $c = 2$ may be feasible or borderline; $c = 3$ is feasible but more expensive in salary; the optimum is the cheapest feasible, not necessarily $c = 2$ or $c = 3$. The result is data, not a hypothesis to prove.

### 13.3 Fair comparison

Scenarios are compared with the **same replication seeds** where practical, see §14.4, and with the same $H$ and the same baseline parameters except for the independent variable. A scenario that changes two variables at once must be labelled as a combined case and not presented as a single-factor effect.

> **شرح بالمصري:**
> السيناريو A هو الأساس: محللان وأولوية خطورة وبدون Surge وبدون دمج. وبعدين كل سيناريو بيغيّر حاجة واحدة بس: B بيشغّل الـ Surge، و C بيغيّر عدد المحللين من 1 لـ 5، و D بيقارن FIFO بالأولوية، و E بيغيّر معدل الوصول، و F بيغيّر نسبة الكاذب، و G بيشغّل الدمج ويطفيه، و H بيجمع كل ده في جدول تكلفة. والتوقعات اللي مكتوبة دي فرضيات هنتختبرها، مش نتائج مضمونة. لو المحاكاة طلعت عكس التوقع، المحاكاة هي الصح وهنكتب كده في التقرير.

---

## 14. Replications and Statistical Analysis

### 14.1 Why one run is insufficient

A simulation run is one sample from a random process. Arrival times, severities, verdicts, and service times are all random. Two runs with the same parameters but different seeds give different waiting times. A conclusion from one run confuses random luck with a real effect. Replications turn one anecdote into an estimate with a known uncertainty.

**Numerical illustration.** If true mean Critical waiting is 12 minutes with a per-replication standard deviation of 4 minutes, a single run could easily give 7 minutes or 17 minutes. Reporting 7 minutes as "the result" would be misleading. With 30 replications, the standard error is $4/\sqrt{30} \approx 0.73$ minutes, and the mean is known to about $\pm 1.5$ minutes.

### 14.2 Replications and seeds

- **Number of replications $M^{rep}$.** Configurable. Baseline proposal: $M^{rep} = 30$ **(ASSUMPTION — REQUIRES APPROVAL)**. Minimum for a reported scenario is 20. Fewer than 20 gives confidence intervals too wide to compare scenarios.
- **Seeds.** Replication $m$ uses seed $s_m = s^{base} + m$, where $s^{base}$ is a fixed base seed, for example 1000. Seeds are recorded in the output files. The same $s_m$ is used for the same $m$ across scenarios when common random numbers are used, see §14.4.
- **Independence across replications.** Different $m$ use different seeds and independent random streams. Within a replication, all random draws come from that replication's stream, in a fixed order, so the replication is reproducible.

### 14.3 Mean, standard deviation, confidence interval

Let $Y_m$ be a per-replication metric, for example $\bar{W}^{q,C}_m$, for $m = 1, \dots, M^{rep}$.

**Equation (14.1) — Sample mean**

$$
\bar{Y} = \frac{1}{M^{rep}} \sum_{m=1}^{M^{rep}} Y_m.
$$

**Equation (14.2) — Sample standard deviation**

$$
s_Y = \sqrt{\frac{1}{M^{rep} - 1} \sum_{m=1}^{M^{rep}} (Y_m - \bar{Y})^2}.
$$

**Equation (14.3) — 95% confidence interval**

$$
\bar{Y} \pm t_{0.975, \, M^{rep}-1} \cdot \frac{s_Y}{\sqrt{M^{rep}}},
$$

where $t_{0.975, \, M^{rep}-1}$ is the 97.5th percentile of the $t$-distribution with $M^{rep} - 1$ degrees of freedom.

- $\bar{Y}$: best estimate of the true mean.
- $s_Y$: spread between replications.
- $s_Y / \sqrt{M^{rep}}$: standard error of the mean.
- $t_{0.975, \, M^{rep}-1}$: about 2.045 for $M^{rep} = 30$, about 2.093 for $M^{rep} = 20$. The $t$ distribution is used, not the normal $z = 1.96$, because $M^{rep}$ is modest and $s_Y$ is estimated.

**Assumptions.** Replications are independent and identically distributed, and $Y_m$ is approximately normal or $M^{rep}$ is large enough for the central limit effect. For heavily skewed metrics such as maximum queue length, the CI is still reported but the report must note the skew and also show the median.

**Numerical example.** $M^{rep} = 30$, $\bar{Y} = 12.4$ minutes, $s_Y = 3.2$ minutes. Standard error $= 3.2/\sqrt{30} = 0.584$. Half-width $= 2.045 \times 0.584 = 1.19$. 95% CI $= [11.21, 13.59]$ minutes. The true mean is plausibly in that interval; a single run of 12.4 minutes alone would not tell us that.

### 14.4 Common random numbers

Common random numbers (CRN) means using the **same seed for the same replication index $m$ across scenarios**. For example, replication 7 of Scenario C with $c = 2$ and replication 7 of Scenario C with $c = 3$ use the same seed, so they see the same arrival pattern, the same severities, and the same service draws, as far as the generator order allows.

**Why it helps.** When two scenarios share randomness, the difference between them has smaller variance than the difference between two independent runs, because the shared luck cancels. A small real effect becomes visible with fewer replications.

**When to use it carefully.** CRN helps only if the random draws stay synchronised. If one scenario generates a different number of alerts, for example a surge scenario, the streams drift out of sync after the surge, and the benefit is reduced. CRN must not be used to claim a difference is significant when the streams have drifted. The report must state for each comparison whether CRN was used and whether synchronisation was maintained.

**Practical rule in this project.** Use CRN for Scenarios C, D, F, and G, where the arrival process is the same or closely aligned. Use it with caution for Scenario B, and report the surge comparison with and without CRN if the streams drift.

> **شرح بالمصري:**
> تشغيلة واحدة لا تكفي أبدًا، لأن كل تشغيلة حظها مختلف. لازم نكرر المحاكاة 30 مرة ببذور مختلفة، وبعدين نحسب المتوسط والانحراف المعياري وفترة ثقة 95%. فترة الثقة بتقول إن المتوسط الحقيقي غالبًا جوه الفترة دي، مش رقم واحد. ولو قارنا سيناريوهين بنفس البذور لنفس رقم التكرار، ده اسمه أرقام عشوائية مشتركة، وبيخلي المقارنة أوضح لأن الحظ المشترك بيتلغي. بس لازم ننتبه إن ده بينفع أكتر لما السيناريوهين بيولّدوا نفس عدد التنبيهات تقريبًا.

---

## 15. Cost and Optimization Model

### 15.1 Cost components

All money values are **synthetic assumptions**, not market rates and not industry standards.

**Equation (15.1) — Salary cost per replication**

$$
C^{salary} = c \cdot w \cdot H^{op},
$$

where $c$ is analysts, $w$ is analyst cost in $ per hour per analyst, $H^{op}$ is operational duration in hours.

**Equation (15.2) — Penalty cost per replication**

$$
C^{penalty} = p^{pen} \cdot V_m,
$$

where $p^{pen}$ is penalty in $ per SLA violation and $V_m$ is the SLA violation count in replication $m$ from Equation (10.10).

**Equation (15.3) — Total cost per replication**

$$
C^{total}_m = C^{salary} + C^{penalty}_m = c \cdot w \cdot H^{op} + p^{pen} \cdot V_m.
$$

**Equation (15.4) — Mean total cost over replications**

$$
\bar{C}^{total} = \frac{1}{M^{rep}} \sum_{m=1}^{M^{rep}} C^{total}_m.
$$

Baseline **(ASSUMPTION — REQUIRES APPROVAL)**: $w = 30$ $/hour, $p^{pen} = 200$ $/violation, $H^{op} = 8$ hours.

**Numerical example.** $c = 2$: salary $= 2 \times 30 \times 8 = 480$ $. If $V = 6$ violations, penalty $= 1200$ $, total $= 1680$ $. $c = 3$: salary $= 720$ $. If $V = 1$, penalty $= 200$ $, total $= 920$ $. In this illustration, adding an analyst is cheaper in total because it avoids penalties. This is an illustration of the arithmetic, not a result. The real numbers come from the simulation.

### 15.2 Objective

**Equation (15.5) — Optimisation objective**

$$
\text{Minimise} \quad \bar{C}^{total}(c, \text{policy}) \quad \text{subject to feasibility in §15.3,}
$$

over the tested set $c \in \{1, 2, 3, 4, 5\}$ and policy $\in \{FIFO, Priority\}$.

### 15.3 Feasibility constraints

A configuration is feasible only if **all** constraints hold, using means over replications:

**Constraint F1 — Critical SLA.** Mean Critical queue waiting time:

$$
\bar{W}^{q, C} \le 15 \text{ minutes.}
$$

**Constraint F2 — Overall SLA violation rate.**

$$
\bar{r}^{SLA} \le 0.05, \quad \text{that is, at most 5\% of completed raw alerts violate SLA.}
$$

**Constraint F3 — Utilisation ceiling (if used).**

$$
\bar{U} \le 0.85.
$$

F3 is proposed as a guard against running analysts at near-saturation even if SLA is met on average. It is labelled **ASSUMPTION — REQUIRES APPROVAL**, because it may make an otherwise feasible configuration infeasible. If F3 is rejected, F1 and F2 alone define feasibility.

**Constraint F4 — Pending limit.** Mean pending raw alerts per replication $\le 2$. This prevents an unstable configuration from being called feasible because its completed alerts happened to be fast.

All constraints are **(ASSUMPTION — REQUIRES APPROVAL)**. They are targets chosen for the project, not industry standards.

### 15.4 Search method

The search is **exhaustive enumeration over the tested set**: 5 staffing levels $\times$ 2 policies $= 10$ configurations. Each configuration is run for $M^{rep}$ replications. For each, compute $\bar{C}^{total}$ and check F1–F4. The feasible set is all configurations passing all constraints, sorted by $\bar{C}^{total}$ ascending. The recommendation is the cheapest feasible configuration.

**What the result is, and is not.** The result is the **best feasible configuration among the tested alternatives**. It is not a proven global optimum, because staffing is integer, policies are only two, and arrival rate, FP rate, and correlation are fixed in Scenario H. The report must use that exact wording.

**Sensitivity.** The optimisation is repeated with $p^{pen} \in \{100, 200, 400\}$ to show how the recommendation changes with penalty. If the recommendation changes with penalty, the report must say the optimum is penalty-sensitive, not robust.

> **شرح بالمصري:**
> التكلفة فيها جزأين: أجر المحللين، وغرامة لكل مخالفة SLA. المعادلة بسيطة: عدد المحللين مضروب في الأجر في الساعة مضروب في 8 ساعات، زائد 200 دولار لكل مخالفة. والهدف نلاقي أرخص تشكيلة تحقق الشروط: متوسط انتظار الحرج أقل من أو يساوي 15 دقيقة، ونسبة مخالفات SLA الكلية أقل من أو يساوي 5%، والاستغلال أقل من أو يساوي 85%، والمعلّقين قليلين. وهنجرّب 10 تشكيلات بس: 5 أعداد محللين في سياستين، والأرخص من اللي يعدّي الشروط هو التوصية. وده مش أمثلية عالمية مثبتة، ده أحسن حل من اللي جرّبناهم بس. وكل أرقام الفلوس دي افتراضية.

---

## 16. Assumptions and Limitations

| # | Assumption | Reason | Impact on results | Possible future improvement |
|---|---|---|---|---|
| A1 | Analysts identical in speed | Keeps the queue well defined, allows M/M/c validation | Hides skill differences; a slow analyst would increase waiting more than the model shows | Add analyst skill levels and routing |
| A2 | Unlimited queue capacity | Overload must be visible as waiting, not hidden by rejection | Waiting and pending counts are higher than in a system that drops alerts | Add finite queue with a drop rule and a drop metric |
| A3 | Source and severity independent | Keeps parameters to 4 + 4 instead of 16 combinations | Misses real associations, e.g. EDR producing more Critical alerts | Use a joint source-severity table if data becomes available |
| A4 | Group service = root + 2 min per child | Simple, subadditive, testable | May over- or under-estimate grouping benefit; the benefit scales with $\delta^{corr}$ | Calibrate $\delta^{corr}$ from a grouping study |
| A5 | FP service = half TP service, same severity | Encodes that ruling out is faster than confirming | If FP work is actually as long as TP work, waiting is underestimated | Measure FP and TP times separately |
| A6 | Lognormal service, $\sigma = 0.6$ for all classes | Right-skewed, positive, tunable spread | A larger true $\sigma$ would give longer waiting and more SLA violations | Fit $\sigma$ per severity from data |
| A7 | No warm-up deletion, system starts empty | Simple, no extra horizon needed | First minutes are optimistic; effect is small over 8 hours | Add a warm-up period and delete it from metrics |
| A8 | Escalation is a flag only | One analyst pool, no senior tier in v1.0 | Escalated incidents do not get faster service than the model shows | Add a senior tier and an escalation queue |
| A9 | Poisson arrivals, memoryless gaps | Standard baseline, testable, allows M/M/c validation | Real arrivals may be bursty or time-of-day dependent | Use a non-homogeneous Poisson process with hourly rates |
| A10 | All parameters synthetic | No real SOC data is available for this project | Results are illustrative, not operational advice for a real SOC | Replace synthetic values with anonymised real data, with permission |
| A11 | Correlation key is (source, severity) only | Implementable with two fields | Groups may be too broad or too narrow; content-based grouping would differ | Add a richer key, e.g. source + severity + alert type |
| A12 | SLA is on queue waiting time only | Separates analyst delay from correlation delay | A user who expects SLA on response time will read a different number | Report SLA on waiting, total waiting, and response side by side |

**Limitations of synthetic data.** No parameter in this document was measured from a real SOC. The baseline values are chosen to make the system stable at $c = 2$, unstable at $c = 1$, and sensitive to surge and staffing. They are plausible for teaching, not evidence about any real organisation. The report must state this in the abstract, the methodology, and the limitations.

**What the model cannot answer.** It cannot say how many analysts a real SOC needs, what a real SLA should be, or what a real FP rate is. It can say, given these assumptions, how staffing and policy change waiting time, SLA violations, and cost inside the model. That is the correct scope for a university simulation project.

> **شرح بالمصري:**
> الجدول ده مهم جدًا للمناقشة. كل افتراض مكتوب مع سببه وأثره على النتائج وإزاي ممكن يتحسّن بعدين. أهم نقطة: كل الأرقام اصطناعية، ومش من SOC حقيقي، فالنتائج توضيحية وتعليمية، مش نصيحة تشغيلية لشركة حقيقية. والنموذج مش بيجاوب على سؤال "شركة حقيقية محتاجة كام محلل"، هو بيجاوب على سؤال "في ظل الافتراضات دي، تغيير عدد المحللين والسياسة بيغيّر الانتظار والتكلفة إزاي". وده هو النطاق الصح لمشروع جامعي.

---

## 17. Mathematical Model Summary

### 17.1 Concise formulation

The system is a multi-class, non-preemptive priority, multi-server queue with $c$ servers, Poisson arrivals with piecewise-constant rate $\lambda(t)$, severity and verdict drawn from $p_s$ and $f_s$, lognormal service with mean $\tau_{s,v}$, optional correlation with window $W^{corr}$, and an arrival horizon $H$ followed by a drain period.

Formally, for each replication $m$:

1. Generate $N(t)$ by a Poisson process with rate $\lambda(t)$ in $[0, H^{min}]$.
2. For each raw alert $i$, draw $(u_i, s_i, v_i)$ as in §4.
3. Group alerts by $(u, s)$ in windows $W^{corr}$ into incidents $j$, with $t_j^{sub} = t_j^{root} + W^{corr}$ and $S_j$ as in §5.5.
4. Serve incidents in order of $\pi(s)$, FIFO within severity, non-preemptively, on $c$ servers.
5. Record $t_j^{start}$, $t_j^{end}$, $W_j^q$, $R_i$, $y_i^{SLA}$, $e_j$, $Q(t)$, $B(t)$.
6. Stop at $T^{end} = \min(\text{all complete}, H^{min} + D^{drain})$.
7. Compute per-replication metrics in §10, aggregate over $M^{rep}$ replications with §14, and optimise cost with §15.

### 17.2 Complete parameter table — baseline values

| Symbol | Value | Unit | Status |
|---|---|---|---|
| $\lambda_0$ | 9 | alerts / hour | Assumption |
| $\pi_{SIEM}, \pi_{FW}, \pi_{IDS}, \pi_{EDR}$ | 0.40, 0.25, 0.20, 0.15 | — | Assumption |
| $p_C, p_H, p_M, p_L$ | 0.08, 0.22, 0.35, 0.35 | — | Assumption |
| $p^{surge}_C, p^{surge}_H, p^{surge}_M, p^{surge}_L$ | 0.20, 0.30, 0.30, 0.20 | — | Assumption |
| $f_C, f_H, f_M, f_L$ | 0.15, 0.30, 0.50, 0.65 | — | Assumption |
| $\tau_{C,TP}, \tau_{H,TP}, \tau_{M,TP}, \tau_{L,TP}$ | 25, 18, 12, 7 | minutes | Assumption |
| $\tau_{C,FP}, \tau_{H,FP}, \tau_{M,FP}, \tau_{L,FP}$ | 12.5, 9, 6, 3.5 | minutes | Assumption |
| $\sigma$ | 0.6 | — | Assumption |
| $c$ (baseline) | 2 | analysts | Design choice |
| $\phi$ | 2.5 | — | Assumption |
| $t^{surge}$ | 120 | minutes | Assumption |
| $D^{surge}$ | 60 | minutes | Assumption |
| $W^{corr}$ | 10 | minutes | Assumption |
| $\delta^{corr}$ | 2 | minutes / child | Assumption |
| $\theta^{SLA}_C, \theta^{SLA}_H, \theta^{SLA}_M, \theta^{SLA}_L$ | 15, 60, 240, 480 | minutes | Assumption |
| $\theta^{esc}$ | 60 | minutes | Assumption |
| $H$ | 8 | hours | Design choice |
| $D^{drain}$ | 240 | minutes | Assumption |
| $M^{rep}$ | 30 | replications | Assumption |
| $s^{base}$ | 1000 | — | Design choice |
| $w$ | 30 | $ / hour / analyst | Synthetic assumption |
| $p^{pen}$ | 200 | $ / violation | Synthetic assumption |
| $H^{op}$ | 8 | hours | Design choice |
| Feasibility: $\bar{W}^{q,C} \le 15$ min, $\bar{r}^{SLA} \le 0.05$, $\bar{U} \le 0.85$, pending $\le 2$ | see §15.3 | — | Assumption |

**Derived baseline checks (not parameters).** $\bar{\tau} \approx 10.02$ minutes, $\bar{\mu} \approx 5.99$ per hour per analyst, $\rho \approx 0.75$ for $c = 2$, $E[N^{raw}] = 72$ alerts per shift without surge, $85.5$ with the baseline surge, $f^{overall} \approx 0.48$.

### 17.3 Parameters that still require approval

The following decisions need your explicit approval before Phase 2. No code will be written until they are fixed, as you instructed.

1. **Baseline arrival rate $\lambda_0 = 9$ / hour.** Approve, or change to 8 or 10.
2. **Severity mix and FP rates** in §4. Approve the tables, or change any row.
3. **Service means $\tau_{s,v}$ and FP = half TP.** Approve, or change any mean.
4. **Lognormal $\sigma = 0.6$.** Approve, or change to 0.5 or 0.8.
5. **Surge: $\phi = 2.5$, start 120 min, duration 60 min, and surge severity mix.** Approve, or change.
6. **Correlation: $W^{corr} = 10$ min, $\delta^{corr} = 2$ min per child.** Approve, or change.
7. **SLA thresholds 15 / 60 / 240 / 480 min.** Approve, or change.
8. **Escalation threshold $\theta^{esc} = 60$ min.** Approve, or change.
9. **Baseline policy = FIFO for Scenario A.** Approved 2026-12-07 (Audit Phase B). Severity-priority is the Scenario D alternative.
10. **Replications $M^{rep} = 30$, base seed 1000, drain $D^{drain} = 240$ min.** Approve, or change.
11. **Cost: $w = 30$ $/hour, $p^{pen} = 200$ $/violation.** Approve, or change.
12. **Feasibility constraints F1–F4, including utilisation ceiling 0.85.** Approve all, or drop F3.

### 17.4 Mapping — mathematics to future Python module

| Mathematical component | Future Python module (from Architecture §5) | What the module will implement |
|---|---|---|
| §2 Notation, config, validation | `src/config.py`, `src/models.py` | Dataclasses, YAML loading, range checks, $\rho$ warning |
| §3 Poisson arrivals, surge | `src/distributions.py`, `src/generator.py` | Exponential gaps, $\lambda(t)$, severity and FP draws |
| §4 Classification | `src/generator.py` | $\pi_u$, $p_s$, $f_s$ |
| §5 Lognormal service | `src/distributions.py`, `src/engine.py` | $m_{s,v}$ from $\tau_{s,v}$ and $\sigma$, group service Equation (5.6) |
| §6 Queue, priority | `src/scheduling.py`, `src/engine.py` | $\pi(s)$, FIFO tie-break, non-preemptive `PriorityResource` |
| §7 Correlation | `src/correlation.py` | Key $(u, s)$, window $W^{corr}$, $D^{corr}$, $\kappa$ |
| §8 Escalation | `src/engine.py`, `src/metrics.py` | Flag $e_j$ from Equation (8.1), logged only |
| §9 Time, drain, pending | `src/engine.py` | Horizon $H$, drain $D^{drain}$, $T^{end}$, pending handling |
| §10 Metrics | `src/metrics.py` | Equations (10.1)–(10.14), including integral $L^q$ |
| §11 Utilisation, stability | `src/config.py`, `src/validation.py` | $\rho$ in Equation (11.1), empirical $U$ in Equation (10.12) |
| §12 M/M/c validation | `src/validation.py` | Erlang-C, Little's Law |
| §13 Scenarios A–H | `src/experiments.py`, `config/scenarios.yaml` | One function per scenario, fair comparison |
| §14 Replications, CI | `src/experiments.py` | Equations (14.1)–(14.3), CRN seeds |
| §15 Cost, optimisation | `src/optimization.py` | Equations (15.1)–(15.5), feasibility F1–F4 |
| §16 Assumptions | `docs/03-validation-report.md`, report | Table carried into the final report |

No module is listed here that is not already in the architecture. No new module is introduced by the mathematics.

### 17.5 Checklist — Phase 1 complete

- [ ] System description, boundary, and flow defined (§1).
- [ ] Complete notation table, no symbol reused (§2).
- [ ] Poisson arrivals, exponential gaps, surge as piecewise rate, volume and mix kept separate (§3).
- [ ] Source, severity, and FP distributions defined, severity sums to 1, raw alert vs incident distinguished (§4).
- [ ] Exponential vs lognormal compared, lognormal recommended with justification, service by severity and verdict, group service formula (§5).
- [ ] Multi-server queue, FIFO and priority, non-preemptive rule, tie-break, starvation discussed (§6).
- [ ] Correlation rule precise and implementable, delay measured separately, merged alerts not lost (§7).
- [ ] Escalation as flag only, with two clear rules, distinguished from priority (§8).
- [ ] Horizon, drain, pending handling, and metric intervals defined (§9).
- [ ] All performance measures defined with equations and units, queue length by integral (§10).
- [ ] Utilisation formula, stability condition, and why it is only an approximation (§11).
- [ ] M/M/c reference case, Erlang-C, Little's Law, worked example (§12).
- [ ] Baseline and Scenarios A–H with question, variables, metrics, and hypothesis (§13).
- [ ] Replications, seeds, mean, SD, 95% CI, and CRN explained (§14).
- [ ] Cost model, objective, constraints, search, and no global-optimum claim (§15).
- [ ] Assumptions and limitations table (§16).
- [ ] Summary formulation, parameter table, approval list, module mapping (§17).
- [ ] Egyptian Arabic explanation after each major section.
- [ ] No implementation code written. No dashboard built. No real SOC statistic invented.

---

## Approval

**Phase 1 status:** Complete as a draft for review.
**Next step:** Review the 12 approval items in §17.3 and fix the numbers. As you instructed, code will **not** start immediately after this model. The model, the code, the report, and the presentation must all use the same approved numbers.

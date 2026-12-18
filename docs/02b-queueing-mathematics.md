# Mathematical Model — Equation Handbook

## SOC Alert Handling and Resource Optimization Using Discrete-Event Simulation

**Companion to:** `docs/02-mathematical-model.md` — Phase 1, Sections 1–17
**Status:** Equation handbook for review. No implementation code. No dashboard build.
**Date:** 7 December 2026
**Version:** 1.0

> This handbook does **not** replace Phase 1. Phase 1 is the master model. This handbook restates the same model equation by equation, in the exact format requested: formula, symbols, units, numerical example, and role in the simulation. Where the two documents disagree, Phase 1 wins until it is formally updated.

> **Same baseline, same numbers.** Every numerical example in this handbook uses the Phase 1 baseline, unless it is explicitly labelled as a separate validation example. Baseline: $\lambda_0 = 9$ alerts/hour, $H = 8$ hours, $c = 2$ analysts, FIFO (approved 2026-12-07, Audit Phase B; severity-priority is the Scenario D alternative), lognormal service with $\sigma = 0.6$, $M^{rep} = 30$ replications. All baseline numbers are **synthetic illustrative assumptions**, not real SOC data and not industry standards.

> **Time rule.** The simulation clock is in **minutes**. Rates are in **alerts per hour** and are converted by $60$ minutes per hour where they enter a time equation. Money is in **synthetic dollars ($)**.

> **How to read an equation.** Every numbered equation E1–E48 follows the same five parts:
> 1. **Formula** — the mathematics.
> 2. **Symbols** — every symbol defined.
> 3. **Units** — the unit of every quantity.
> 4. **Numerical example** — one worked calculation with baseline numbers.
> 5. **Role in the simulation** — what the engine or the analysis does with it.

---

## 1. System Entities and State Variables

### 1.1 Entities

| Entity | What it is | What it carries |
|---|---|---|
| Raw alert $i$ | One generated record from a tool | Arrival time, source $u_i$, severity $s_i$, verdict $v_i$ |
| Incident $j$ | One service task for an analyst | Group of $n_j \ge 1$ raw alerts, submission time, service start, service end, service time $S_j$ |
| Analyst $a$ | One server, $a = 1, \dots, c$ | Busy or idle, current incident if busy |
| Queue | One shared waiting line | Ordered list of incidents waiting for an analyst |
| Event | A point in simulated time that changes the state | Arrival, correlation close, service start, service end |
| Random-number stream | One seeded stream per replication | All draws for arrivals, severity, verdict, and service |

Without correlation, one raw alert is one incident. With correlation, several raw alerts are one incident. The distinction is kept in every metric.

### 1.2 State variables

The state at time $t$ is fully described by:

- $Q(t)$ — number of incidents waiting in queue.
- $B(t)$ — number of busy analysts, $0 \le B(t) \le c$.
- $N(t)$ — number of raw alerts arrived by time $t$.
- $N^{inc}(t)$ — number of incidents created by time $t$.
- The remaining service time of each busy analyst, and the contents of the queue.

**State transitions.** The state changes only at events:

- **Arrival:** $N(t)$ increases by 1. The alert enters correlation, or the queue.
- **Correlation close:** $N^{inc}(t)$ increases by 1. $Q(t)$ increases by 1.
- **Service start:** $Q(t)$ decreases by 1. $B(t)$ increases by 1.
- **Service end:** $B(t)$ decreases by 1. The incident is recorded as completed.

Between events, $Q(t)$ and $B(t)$ are constant. That is the definition of discrete-event simulation: the system jumps from event to event.

> **شرح بالمصري:**
> الكيانات هي التنبيه الخام، والحادث اللي هو مهمة الشغل، والمحلل، والطابور، والحدث، ومولد الأرقام العشوائية. وحالة النظام في أي لحظة بتتوصف بعدد اللي مستنيين في الطابور وعدد المحللين المشغولين وعدد اللي وصلوا. والحالة مش بتتغير غير عند حدث: وصول، أو قفل مجموعة دمج، أو بدء تحقيق، أو انتهاء تحقيق. وبين الأحداث مفيش تغيير.

---

## 2. Input Parameters and Output Metrics

### 2.1 Input parameters — what the user sets

| Symbol | Meaning | Unit | Baseline |
|---|---|---|---|
| $\lambda_0$ | Baseline arrival rate | alerts / hour | 9 |
| $H$ | Arrival horizon | hours | 8 |
| $c$ | Number of analysts | analysts | 2 |
| $p_s$ | Severity probability, $s \in \{C,H,M,L\}$ | — | 0.08, 0.22, 0.35, 0.35 |
| $\pi_u$ | Source probability, $u \in \{SIEM, FW, IDS, EDR\}$ | — | 0.40, 0.25, 0.20, 0.15 |
| $f_s$ | FP probability given severity $s$ | — | 0.15, 0.30, 0.50, 0.65 |
| $\tau_{s,v}$ | Mean service time, severity $s$, verdict $v$ | minutes | §5 |
| $\sigma$ | Lognormal shape | — | 0.6 |
| $\phi$, $t^{surge}$, $D^{surge}$ | Surge multiplier, start, duration | —, minutes, minutes | 2.5, 120, 60 |
| $W^{corr}$, $\delta^{corr}$ | Correlation window, extra minutes per child | minutes, minutes / child | 10, 2 |
| $\theta_s^{SLA}$ | SLA waiting threshold | minutes | 15, 60, 240, 480 |
| $w$, $p^{pen}$ | Analyst cost, penalty per SLA violation | $ / hour, $ / violation | 30, 200 |
| $M^{rep}$ | Number of replications | replications | 30 |

### 2.2 Output metrics — what the simulation measures

| Symbol | Meaning | Unit |
|---|---|---|
| $\bar{W}^q$, $\bar{W}^{tot}$, $\bar{R}$ | Mean queue waiting, total waiting, response time | minutes |
| $W^{q,C}_{95}$ | 95th percentile Critical queue waiting time | minutes |
| $X^{raw}$, $X^{inc}$ | Throughput, raw alerts and incidents | per hour |
| $L^q$, $Q^{max}$ | Mean and maximum queue length | incidents |
| $U$ | Analyst utilisation | fraction 0–1 |
| $V$, $r^{SLA}$ | SLA violation count and rate | count, fraction |
| $E$ | Escalation count | incidents |
| $\kappa$, $\rho^{corr}$ | Correlation compression and reduction | fraction |
| $\bar{C}^{total}$ | Mean total cost | $ |
| $N^{pend, raw}$ | Pending raw alerts at end | alerts |

Inputs are chosen before a run. Outputs are measured from the event log after a run. No output is an input, and no input is estimated from an output in the same run.

---

## 3. Alert Arrival Distributions

### E1 — Poisson count of arrivals

**Formula**

$$
\Pr\{N(t) = n\} = e^{-\lambda_0 t} \frac{(\lambda_0 t)^n}{n!}, \qquad n = 0, 1, 2, \dots
$$

**Symbols.** $N(t)$ is the number of raw alerts arrived by time $t$. $\lambda_0$ is the mean arrival rate. $t$ is elapsed time. $n$ is a possible count. $e$ is Euler's number.

**Units.** $\lambda_0$ in alerts per hour, $t$ in hours, $N(t)$ and $n$ in alerts, probability dimensionless.

**Numerical example.** $\lambda_0 = 9$, $t = 8$ hours. $E[N(8)] = 72$. $\Pr\{N(8) = 72\} = e^{-72} 72^{72} / 72! \approx 0.047$. The exact count 72 has probability only about 4.7%, because the count varies. Its standard deviation is $\sqrt{72} \approx 8.49$.

**Role in the simulation.** This is the law the generator must reproduce. Tests check that the mean count over many replications is close to $\lambda_0 H$ and that the variance is close to the mean.

### E2 — Expected number of arrivals

**Formula**

$$
E[N(t)] = \lambda_0 t, \qquad \operatorname{Var}(N(t)) = \lambda_0 t.
$$

**Symbols.** $E[\cdot]$ is expectation, $\operatorname{Var}(\cdot)$ is variance.

**Units.** $E[N(t)]$ in alerts, $\operatorname{Var}(N(t))$ in alerts squared, $\lambda_0 t$ in alerts.

**Numerical example.** $\lambda_0 = 9$, $t = 1$ hour. Expected arrivals $= 9$, variance $= 9$, standard deviation $= 3$. In one hour, 6 arrivals and 12 arrivals are both ordinary.

**Role in the simulation.** Gives the pre-run check for the generator and the expected workload for utilisation in §7. Mean equals variance is a diagnostic: if simulated variance is far from the mean, the arrival process is not Poisson.

### E3 — Exponential inter-arrival time

**Formula**

$$
A_k \sim \operatorname{Exp}(\lambda_0), \qquad f_A(a) = \lambda_0 e^{-\lambda_0 a}, \quad a \ge 0, \qquad E[A_k] = \frac{1}{\lambda_0}.
$$

**Symbols.** $A_k$ is the gap between arrival $k-1$ and arrival $k$. $f_A(a)$ is its density. $a$ is a gap length.

**Units.** If $\lambda_0$ is per hour, $a$ is in hours and $E[A_k]$ is in hours. In minutes, $E[A_k] = 60 / \lambda_0$.

**Numerical example.** $\lambda_0 = 9$ per hour. Mean gap $= 1/9$ hour $= 6.67$ minutes. $\Pr\{A_k > 15 \text{ min}\} = e^{-9 \times 0.25} = e^{-2.25} \approx 0.105$.

**Role in the simulation.** This is how arrivals are actually generated: draw a gap, advance the clock by that gap, create an alert, repeat. It is the operational form of E1.

### E4 — Per-severity arrival rate

**Formula**

$$
\lambda_s = \lambda_0 \cdot p_s, \qquad s \in \{C, H, M, L\}.
$$

**Symbols.** $\lambda_s$ is the mean arrival rate of severity $s$. $p_s$ is the severity probability.

**Units.** $\lambda_s$ in alerts per hour, $p_s$ dimensionless.

**Numerical example.** $\lambda_0 = 9$. $\lambda_C = 9 \times 0.08 = 0.72$, $\lambda_H = 1.98$, $\lambda_M = 3.15$, $\lambda_L = 3.15$ per hour. Sum $= 9$.

**Role in the simulation.** Splits the total stream into four sub-streams for per-severity waiting, SLA, and utilisation. It also gives the offered load per class in §6.

### E5 — Offered load in Erlangs

**Formula**

$$
a = \frac{\lambda}{\mu}, \qquad a_s = \lambda_s \cdot \frac{E[S_s]}{60}.
$$

**Symbols.** $a$ is total offered load. $a_s$ is offered load of severity $s$. $\mu$ is mean service rate per analyst. $E[S_s]$ is mean service time of severity $s$ in minutes.

**Units.** $a$ and $a_s$ in Erlangs, dimensionless in the sense of analyst-hours of work per hour. $\lambda$ per hour, $E[S_s]/60$ in hours.

**Numerical example.** $E[S_C] = 23.125$ min $= 0.385$ hr. $a_C = 0.72 \times 0.385 = 0.278$. Similarly $a_H = 0.505$, $a_M = 0.473$, $a_L = 0.248$. Total $a = 1.503$ Erlangs. That is the amount of analyst work arriving per hour.

**Role in the simulation.** $a$ is the numerator of utilisation. It tells the modeller, before running, how many analyst-hours of work arrive per hour. If $a > c$, the system is overloaded on average.

> **شرح بالمصري:**
> الوصول بواسون يعني العدد في أي فترة عشوائي بس متوسطه معروف: المعدل مضروب في الزمن. والفجوة بين تنبيهين توزيع أسي، متوسطها 6.67 دقيقة في الأساس. وكل درجة خطورة ليها معدل وصول خاص بيها: الحرج 0.72 في الساعة، والمنخفض 3.15 في الساعة. والحمل المعروض بالإرلانج بيقول قد إيه شغل محللين بيوصل في الساعة، وفي الأساس 1.503 إرلانج، يعني شغل محلل ونص في الساعة.

---

## 4. Severity Probability Distributions

### E6 — Severity distribution

**Formula**

$$
\Pr\{s_i = s\} = p_s, \qquad \sum_{s \in \mathcal{S}} p_s = 1, \quad p_s \ge 0.
$$

**Symbols.** $s_i$ is the severity of alert $i$. $\mathcal{S} = \{C, H, M, L\}$.

**Units.** Probability dimensionless. The sum must be exactly 1.

**Numerical example.** $p_C = 0.08$, $p_H = 0.22$, $p_M = 0.35$, $p_L = 0.35$. Sum $= 1.00$. In 72 alerts, expected counts are 5.76, 15.84, 25.20, 25.20.

**Role in the simulation.** One draw per alert decides its severity, which then decides its priority, its service-time distribution, its FP probability, and its SLA threshold. A configuration with $\sum p_s \ne 1$ is invalid and must be rejected.

### E7 — Source distribution

**Formula**

$$
\Pr\{u_i = u\} = \pi_u, \qquad \sum_{u \in \mathcal{U}} \pi_u = 1, \quad \pi_u \ge 0.
$$

**Symbols.** $u_i$ is the source of alert $i$. $\mathcal{U} = \{SIEM, FW, IDS, EDR\}$.

**Units.** Probability dimensionless.

**Numerical example.** $\pi_{SIEM} = 0.40$, $\pi_{FW} = 0.25$, $\pi_{IDS} = 0.20$, $\pi_{EDR} = 0.15$. In 72 alerts, expected counts are 28.8, 18.0, 14.4, 10.8.

**Role in the simulation.** Source decides the correlation key in §7 of Phase 1 and the source breakdown in the dashboard. In version 1.0, source and severity are independent.

### E8 — Joint classification of one alert

**Formula**

$$
\Pr\{u_i = u, \, s_i = s, \, v_i = v\} = \pi_u \cdot p_s \cdot \Pr\{v_i = v \mid s_i = s\}.
$$

**Symbols.** $v_i \in \{TP, FP\}$ is the verdict. The right-hand side is a product because the three draws are independent except that verdict depends on severity.

**Units.** Probability dimensionless.

**Numerical example.** $\Pr\{SIEM, Critical, TP\} = 0.40 \times 0.08 \times 0.85 = 0.0272$. About 2.7% of alerts are SIEM Critical TP. In 72 alerts, about 2 such alerts are expected.

**Role in the simulation.** This is the exact sampling order in the generator: source, then severity, then verdict. It makes the generator testable: each marginal distribution can be checked separately.

> **شرح بالمصري:**
> توزيع الخطورة لازم مجموعه يساوي 1، والحرج قليل 8% والمنخفض كتير 35%. وتوزيع المصدر كمان مجموعه 1، والـ SIEM أكتر مصدر 40%. والتنبيه الواحد بياخد مصدره وخطورتها وحكمه بثلاث سحوبات مستقلة، ما عدا إن الحكم بيعتمد على الخطورة. والمعادلة الأخيرة بتقول احتمال أي تركيبة معينة، زي SIEM حرج حقيقي، بيساوي حاصل ضرب الاحتمالات التلاتة.

---

## 5. Service-Time Distributions

### E9 — Lognormal service time, definition

**Formula**

$$
S \sim \operatorname{LogN}(m, \sigma^2) \iff \ln S \sim \mathcal{N}(m, \sigma^2).
$$

**Symbols.** $S$ is service time. $m$ is the mean of $\ln S$. $\sigma$ is the standard deviation of $\ln S$. $\mathcal{N}$ is the normal distribution.

**Units.** $S$ in minutes, $m$ and $\sigma$ dimensionless, because they describe $\ln S$.

**Numerical example.** If $m = 2.12$ and $\sigma = 0.6$, then $\ln S$ is normal with mean 2.12 and standard deviation 0.6. The median service is $e^{2.12} = 8.35$ minutes.

**Role in the simulation.** This is the service-time law for the main model. It gives positive, right-skewed times: most investigations are near the median, a few are much longer.

### E10 — Lognormal mean, median, and parameterisation from a chosen mean

**Formula**

$$
E[S] = \exp\left(m + \frac{\sigma^2}{2}\right), \qquad \operatorname{Median}(S) = \exp(m), \qquad m = \ln(\tau) - \frac{\sigma^2}{2}.
$$

**Symbols.** $\tau$ is the chosen mean service time. $E[S]$ is the mean. $\operatorname{Median}(S)$ is the median.

**Units.** $E[S]$, $\operatorname{Median}(S)$, $\tau$ in minutes. $\sigma$ dimensionless.

**Numerical example.** Choose $\tau = 10$ minutes, $\sigma = 0.6$. $m = \ln(10) - 0.18 = 2.1226$. Mean $= 10$, median $= 8.35$. The mean exceeds the median because of the long tail.

**Role in the simulation.** The modeller chooses a mean $\tau$ that is easy to reason about, and the engine converts it to $m$ with this formula. The engine never asks the user for $m$ directly.

### E11 — Lognormal variance and coefficient of variation

**Formula**

$$
\operatorname{Var}(S) = \left(\exp(\sigma^2) - 1\right) \exp(2m + \sigma^2), \qquad CV(S) = \frac{\sqrt{\operatorname{Var}(S)}}{E[S]} = \sqrt{\exp(\sigma^2) - 1}.
$$

**Symbols.** $\operatorname{Var}(S)$ is variance. $CV(S)$ is coefficient of variation, standard deviation divided by mean.

**Units.** $\operatorname{Var}(S)$ in minutes squared, $CV(S)$ dimensionless.

**Numerical example.** $\tau = 10$, $\sigma = 0.6$. $CV = \sqrt{\exp(0.36) - 1} = \sqrt{0.433} = 0.658$. Standard deviation $= 6.58$ minutes. For exponential service, $CV = 1$ by comparison.

**Role in the simulation.** $CV$ controls how variable service is. Higher $CV$ means longer queues for the same mean service, because variability creates waiting. This is why the choice of $\sigma$ matters and needs approval.

### E12 — Exponential service, for validation only

**Formula**

$$
f_S(s) = \mu e^{-\mu s}, \quad s \ge 0, \qquad E[S] = \frac{1}{\mu}, \qquad \operatorname{Var}(S) = \frac{1}{\mu^2}.
$$

**Symbols.** $f_S(s)$ is the density. $\mu$ is the service rate.

**Units.** $\mu$ in services per hour if $s$ is in hours, or per minute if $s$ is in minutes. $E[S]$ is the reciprocal unit.

**Numerical example.** Mean service 10 minutes. $\mu = 0.1$ per minute $= 6$ per hour. $\Pr\{S > 30 \text{ min}\} = e^{-30/10} = e^{-3} \approx 0.050$.

**Role in the simulation.** Exponential service is **not** the main model. It is used only in the M/M/c validation case in §13, because it is the only service law with a closed-form queueing result. Using it as the main model would imply memoryless investigation, which is unrealistic.

### E13 — Mean service time by severity and verdict, and overall mean

**Formula**

$$
S_j \mid (s_j = s, v_j = v) \sim \operatorname{LogN}(m_{s,v}, \sigma^2), \quad m_{s,v} = \ln(\tau_{s,v}) - \frac{\sigma^2}{2},
$$

$$
\bar{\tau} = \sum_{s \in \mathcal{S}} p_s \left[ (1 - f_s)\tau_{s,TP} + f_s \tau_{s,FP} \right], \qquad \bar{\mu} = \frac{60}{\bar{\tau}}.
$$

**Symbols.** $\tau_{s,v}$ is the mean service time for severity $s$ and verdict $v$. $\bar{\tau}$ is the overall mean service time per raw alert. $\bar{\mu}$ is the overall mean service rate per analyst.

**Units.** $\tau_{s,v}$ and $\bar{\tau}$ in minutes, $\bar{\mu}$ in alerts per hour per analyst.

**Numerical example.** $\tau_{TP} = 25, 18, 12, 7$ and $\tau_{FP} = 12.5, 9, 6, 3.5$ for C, H, M, L. Per-severity means are 23.125, 15.30, 9.00, 4.725 minutes. $\bar{\tau} = 10.02$ minutes. $\bar{\mu} = 60 / 10.02 \approx 5.99$ per hour.

**Role in the simulation.** Each incident draws its service time from its own severity-verdict lognormal. $\bar{\tau}$ and $\bar{\mu}$ are never used as service times; they are used only for the theoretical utilisation in §7.

> **شرح بالمصري:**
> وقت التحقيق توزيع لوغ-نورمال: الوسيط أقل من المتوسط بسبب الحالات الطويلة. لو المتوسط 10 دقائق و $\sigma = 0.6$، الوسيط 8.35 دقيقة والانحراف المعياري 6.58 دقيقة. والخدمة بتختلف حسب الخطورة والحكم: الحرج الحقيقي 25 دقيقة، والمنخفض الكاذب 3.5 دقيقة. والمتوسط العام لكل التنبيهات 10.02 دقيقة، يعني المحلل الواحد يخلص حوالي 6 تنبيهات في الساعة في المتوسط. والتوزيع الأسي بنستخدمه بس للتحقق النظري، مش للنموذج الرئيسي.

---

## 6. Priority Queue Mathematics

### E14 — Priority numbers

**Formula**

$$
\pi(C) = 0, \quad \pi(H) = 1, \quad \pi(M) = 2, \quad \pi(L) = 3.
$$

**Symbols.** $\pi(s)$ is the priority number of severity $s$. Smaller means higher priority.

**Units.** Dimensionless rank.

**Numerical example.** A Critical incident has $\pi = 0$. A Low incident has $\pi = 3$. When an analyst frees, the waiting incident with the smallest $\pi$ is chosen.

**Role in the simulation.** This is the only priority rule. FIFO is the special case where all $\pi$ are equal. The scheduling module implements exactly this table.

### E15 — Non-preemptive service rule

**Formula (in words, then in symbols).** A service in progress is never interrupted. Let $t^{free}$ be the next time any analyst finishes. A waiting incident $j$ starts at $\max(t_j^{sub}, t^{free})$ under the priority choice at $t^{free}$, not at $t_j^{arr}$.

$$
t_j^{start} \ge t_j^{sub}, \qquad \text{and if all analysts are busy at } t_j^{arr}, \; t_j^{start} > t_j^{arr}.
$$

**Symbols.** $t_j^{sub}$ is submission time, $t_j^{start}$ is service start, $t^{free}$ is the next freeing time.

**Units.** All times in minutes.

**Numerical example.** Two analysts are busy until minute 14 and minute 18. A Critical alert arrives at minute 0 and is first in queue. It starts at minute 14, not minute 0. Priority saved it from waiting behind Low alerts, but not from waiting for a busy analyst.

**Role in the simulation.** This is the defining rule of non-preemptive priority. It prevents the false claim that priority makes Critical waiting zero.

### E16 — Cobham's formula, non-preemptive priority in M/G/1

**Formula**

$$
E[W_k] = \frac{R}{(1 - \sigma_{k-1})(1 - \sigma_k)}, \qquad R = \frac{1}{2} \sum_{k=1}^{K} \lambda_k E[S_k^2], \qquad \sigma_k = \sum_{i=1}^{k} \rho_i, \quad \sigma_0 = 0,
$$

where classes are ordered $k = 1$ highest priority to $K$ lowest, $\rho_i = \lambda_i E[S_i]$, and $E[S_i^2]$ is the second moment of service time for class $i$.

**Symbols.** $E[W_k]$ is mean queue waiting time for class $k$. $R$ is mean residual service time seen by an arrival. $\sigma_k$ is cumulative utilisation up to class $k$.

**Units.** $\lambda_k$ per hour, $E[S_k]$ in hours, $E[S_k^2]$ in hours squared, $R$ and $E[W_k]$ in hours. Multiply by 60 for minutes.

**Numerical example — two-class M/G/1 illustration, not the baseline $c = 2$ system.** Take only Critical and High, with $c = 1$. $\lambda_C = 0.72$/hr, $E[S_C] = 0.385$ hr, $\rho_C = 0.278$. $\lambda_H = 1.98$/hr, $E[S_H] = 0.255$ hr, $\rho_H = 0.505$. $E[S_C^2] = 0.213$ hr$^2$, $E[S_H^2] = 0.093$ hr$^2$. $R = 0.5(0.72 \times 0.213 + 1.98 \times 0.093) = 0.169$ hr. $E[W_C] = 0.169 / (1 \times 0.722) = 0.234$ hr $= 14.0$ min. $E[W_H] = 0.169 / (0.722 \times 0.218) = 1.07$ hr $= 64.5$ min. High waits more than four times longer than Critical, even though both are high priority relative to Medium and Low.

**Role in the simulation.** Cobham's formula is a **reference**, not the simulation model. It is exact for M/G/1, one server, non-preemptive priority. It shows the mechanism of priority and starvation, and it gives intuition for why Low waiting explodes. It does **not** apply to $c = 2$, and the project must not report Cobham numbers as if they were the $c = 2$ results.

### E17 — Conservation law, work-conserving disciplines

**Formula**

$$
\sum_{k=1}^{K} \rho_k E[W_k] = \rho \cdot E[W^{FIFO}],
$$

where $E[W^{FIFO}]$ is the mean waiting time under FIFO in the same M/G/1 system, $\rho = \sum_k \rho_k$.

**Symbols.** $\rho_k$ is utilisation of class $k$. $E[W_k]$ is mean waiting of class $k$.

**Units.** $\rho_k$ dimensionless, $E[W_k]$ in minutes or hours, both sides in the same time unit.

**Numerical example.** In the E16 example, $\rho_C E[W_C] + \rho_H E[W_H] = 0.278 \times 14.0 + 0.505 \times 64.5 = 3.89 + 32.57 = 36.46$ minute-Erlangs. Under FIFO, both classes would wait the same mean, and the same weighted sum would hold. Priority redistributes waiting; it does not create or destroy total weighted waiting.

**Role in the simulation.** This is the defence against the claim that priority "improves everything". It improves Critical at the expense of lower classes. The simulation must report waiting by severity to show the redistribution.

### E18 — No exact closed form for M/M/c priority

**Statement, not a formula.** There is no simple exact closed-form formula for mean waiting time by class in a non-preemptive priority M/M/c queue with $c > 1$, four classes, and lognormal service.

**Role in the simulation.** This is the justification for simulation. If a closed form existed, the project would not need SimPy. The M/M/c FIFO formula in §13 is used for validation, and Cobham in E16 is used for intuition, but the priority $c = 2$ results come only from simulation.

### E19 — Starvation condition, informal

**Formula (condition)**

$$
\text{Low starvation risk is high when } \sum_{s \in \{C,H,M\}} \rho_s \to 1.
$$

**Symbols.** $\rho_s$ is utilisation of severity $s$ as in E5.

**Units.** Dimensionless.

**Numerical example.** Baseline: $\rho_C + \rho_H + \rho_M = 0.139 + 0.252 + 0.236 = 0.627$ for $c = 2$ in the sense of $a_s / c$. That is, higher severities alone use 62.7% of capacity, leaving 37.3% for Low. Low will wait longer under priority, but will still be served. In a surge, the same sum can exceed 1 temporarily, and Low waiting grows sharply.

**Role in the simulation.** Warns the analyst to look at Low waiting time and Low SLA violations, not only at Critical. A policy that passes Critical SLA while Low waiting explodes must be reported as a trade-off.

> **شرح بالمصري:**
> الأولوية بالأرقام: الحرج 0، والعالي 1، والمتوسط 2، والمنخفض 3، والأصغر بيتخدم الأول. والأولوية مش بتقطع شغل شغال. ومعادلة كوبهام بتاعة طابور محلل واحد بتوضح الفكرة: الحرج ممكن يستنى 14 دقيقة والعالي 64 دقيقة في مثال محلل واحد، لأن الحرج بياخد الأولوية. وقانون الحفظ بيقول إن الأولوية مش بتقلل الانتظار الكلي، هي بتوزعه: الحرج بيكسب والمنخفض بيخسر. ومفيش معادلة مغلقة بسيطة للأولوية مع محللين وأربع درجات وخدمة لوغ-نورمال، وده بالظبط ليه محتاجين محاكاة.

---


## 7. Analyst Utilization

### E20 — Theoretical utilisation, homogeneous approximation

**Formula**

$$
\rho = \frac{\lambda}{c \mu} = \frac{a}{c}, \qquad a = \frac{\lambda}{\mu}.
$$

**Symbols.** $\rho$ is theoretical utilisation. $\lambda$ is arrival rate. $\mu$ is service rate per analyst. $c$ is analysts. $a$ is offered load in Erlangs.

**Units.** $\lambda$ and $\mu$ in alerts per hour, $c$ in analysts, $\rho$ and $a/c$ dimensionless, $a$ in Erlangs.

**Numerical example.** Baseline: $\lambda = 9$, $\bar{\mu} = 5.99$, $c = 2$. $\rho = 9 / (2 \times 5.99) = 0.75$. For $c = 1$, $\rho = 1.50$. For $c = 3$, $\rho = 0.50$. For $c = 5$, $\rho = 0.30$.

**Role in the simulation.** Pre-run warning. If $\rho \ge 1$, the dashboard warns and the report labels the run unstable. If $\rho < 1$, the system may still wait a long time; $\rho$ is not a waiting-time prediction.

### E21 — Stability condition

**Formula**

$$
\rho < 1 \quad \text{for long-run stability.}
$$

**Symbols.** $\rho$ as in E20.

**Units.** Dimensionless.

**Numerical example.** Baseline $\rho = 0.75 < 1$, stable in the long run. Surge $\rho = 22.5 / 11.98 = 1.88 > 1$, temporarily unstable. The queue builds during the surge and drains after it.

**Role in the simulation.** Decides whether a steady state exists. In an unstable run, mean waiting depends on the horizon and the drain timeout, not only on the system, so it must not be reported as a steady-state value.

### E22 — Empirical utilisation from busy time

**Formula**

$$
U_m = \frac{1}{c \cdot T^{end}_m} \sum_{a=1}^{c} \int_{0}^{T^{end}_m} B_a(t) \, dt, \qquad 0 \le U_m \le 1.
$$

**Symbols.** $U_m$ is empirical utilisation in replication $m$. $B_a(t) = 1$ if analyst $a$ is busy at $t$, else 0. $T^{end}_m$ is final completion time.

**Units.** $T^{end}$ in minutes, the integral in analyst-minutes, $U_m$ dimensionless.

**Numerical example.** $c = 2$, $T^{end} = 480$ minutes, total busy time $= 720$ analyst-minutes. $U = 720 / (2 \times 480) = 0.75$. This matches $\rho = 0.75$ in a stable run with no pending work.

**Role in the simulation.** This is the measured utilisation, computed from the event log. It is the headline utilisation in the dashboard and the report. Its gap from $\rho$ is diagnostic: if $U \approx 1$ and pending count is large, the system was saturated.

### E23 — Utilisation by severity, work share

**Formula**

$$
U_{m,s} = \frac{\text{busy analyst-minutes spent on severity } s}{c \cdot T^{end}_m}, \qquad \sum_{s} U_{m,s} = U_m.
$$

**Symbols.** $U_{m,s}$ is utilisation attributable to severity $s$.

**Units.** Dimensionless fraction.

**Numerical example.** If Critical work is 20% of busy time and $U = 0.75$, then $U_C = 0.15$. That means 15% of all analyst capacity goes to Critical alerts.

**Role in the simulation.** Shows where analyst time goes. It is the bridge to the FP analysis in §10: the FP share of $U$ is wasted capacity.

> **شرح بالمصري:**
> الاستغلال النظري rho هو الحمل على النظام، وفي الأساس 0.75 مع محللين، يعني مستقر. ومع محلل واحد 1.5، يعني غير مستقر. والاستغلال الفعلي بيتقاس من وقت انشغال المحللين فعلًا، وفي التشغيلة المستقرة بيبقى قريب من النظري. ولو الاستغلال الفعلي قريب من 1 وفيه معلّقين كتير، يبقى النظام كان مشبع.

---

## 8. Waiting Time and Response Time Equations

### E24 — Analyst-queue waiting time, incident

**Formula**

$$
W_j^q = t_j^{start} - t_j^{sub}, \qquad W_j^q \ge 0.
$$

**Symbols.** $t_j^{start}$ is service start, $t_j^{sub}$ is submission to the analyst queue.

**Units.** Minutes.

**Numerical example.** Incident submitted at minute 100, service starts at minute 118. $W^q = 18$ minutes.

**Role in the simulation.** This is the SLA waiting time. It excludes correlation delay. Every SLA check uses this quantity.

### E25 — Raw-alert total waiting time

**Formula**

$$
W_i^{tot} = t_{j(i)}^{start} - t_i^{arr} = D_i^{corr} + W_i^q.
$$

**Symbols.** $t_i^{arr}$ is raw-alert arrival, $j(i)$ is its incident, $D_i^{corr}$ is correlation delay, $W_i^q$ is analyst-queue waiting of its incident.

**Units.** Minutes.

**Numerical example.** Root alert arrives at 0, correlation window 10 minutes, service starts at 25. $D^{corr} = 10$, $W^q = 15$, $W^{tot} = 25$ minutes.

**Role in the simulation.** This is the waiting the alert actually experienced from its own arrival. It is reported alongside $W^q$ so correlation delay is not hidden.

### E26 — Response time, raw alert

**Formula**

$$
R_i = t_{j(i)}^{end} - t_i^{arr} = D_i^{corr} + W_i^q + S_{j(i)}.
$$

**Symbols.** $t_{j(i)}^{end}$ is incident completion, $S_{j(i)}$ is incident service time.

**Units.** Minutes.

**Numerical example.** $D^{corr} = 10$, $W^q = 15$, $S = 12$. $R_i = 37$ minutes from arrival to completion.

**Role in the simulation.** Response time is the end-to-end time a user or a system would experience. It is the sum of three visible components, so a long response can be diagnosed as correlation, queueing, or service.

### E27 — Mean waiting and response time, per replication

**Formula**

$$
\bar{W}^q_m = \frac{1}{N^{comp, inc}_m} \sum_{j \in \mathcal{J}^{comp}_m} W_j^q, \qquad \bar{R}_m = \frac{1}{N^{comp, raw}_m} \sum_{i \in \mathcal{I}^{comp}_m} R_i.
$$

**Symbols.** $\bar{W}^q_m$ is mean queue waiting in replication $m$. $\bar{R}_m$ is mean response. $N^{comp}$ is completed count. $\mathcal{J}^{comp}_m$ and $\mathcal{I}^{comp}_m$ are completed sets.

**Units.** Minutes.

**Numerical example.** 70 completed raw alerts with total response 2,100 minutes. $\bar{R} = 30$ minutes.

**Role in the simulation.** These are the headline means. They are computed over completed alerts only. Pending alerts are excluded because their response time is censored. Each mean is also computed by severity.

### E28 — Mean queue length, time-weighted integral

**Formula**

$$
L^q_m = \frac{1}{T^{end}_m} \int_{0}^{T^{end}_m} Q(t) \, dt.
$$

**Symbols.** $L^q_m$ is mean queue length. $Q(t)$ is queue length at time $t$.

**Units.** Incidents. The integral is in incident-minutes, divided by minutes.

**Numerical example.** Over 60 minutes, $Q(t) = 5$ for 30 minutes and 0 for 30 minutes. $L^q = (5 \times 30 + 0 \times 30) / 60 = 2.5$ incidents.

**Role in the simulation.** This is the required definition. A simple average of occasional samples would depend on sampling times and would be wrong. The engine must integrate $Q(t)$ over event intervals.

### E29 — Little's Law

**Formula**

$$
L = \lambda W, \qquad L^q = \lambda W^q.
$$

**Symbols.** $L$ is mean number in system, $W$ is mean time in system, $L^q$ is mean number in queue, $W^q$ is mean waiting time, $\lambda$ is mean arrival rate.

**Units.** $\lambda$ per hour, $W$ in hours, $L$ in alerts. If $W$ is in minutes, use $\lambda / 60$ per minute.

**Numerical example.** $\lambda = 9$ per hour $= 0.15$ per minute. If $\bar{W}^q = 20$ minutes, then $L^q = 0.15 \times 20 = 3.0$ incidents. The integral in E28 should give about 3.0.

**Role in the simulation.** Independent validation check. If measured $L^q$ and $\lambda \bar{W}^q$ disagree far, either the metric code or the accounting is wrong. Little's Law holds generally under stability and does not require Poisson or exponential assumptions.

> **شرح بالمصري:**
> زمن الانتظار في الطابور هو بدء الخدمة ناقص دخول الطابور، وزمن الاستجابة هو النهاية ناقص الوصول، وبيساوي تأخير الدمج زائد انتظار الطابور زائد الخدمة. ومتوسط طول الطابور لازم يتحسب بالتكامل على الزمن، مش بمتوسط عينات. وقانون ليتل بيقول إن متوسط العدد في الطابور يساوي معدل الوصول مضروب في متوسط الانتظار، وده فحص مستقل لصحة المقاييس.

---

## 9. Throughput and SLA Violation Calculations

### E30 — Throughput

**Formula**

$$
X^{raw}_m = \frac{N^{comp, raw}_m}{H}, \qquad X^{inc}_m = \frac{N^{comp, inc}_m}{H}.
$$

**Symbols.** $X^{raw}_m$ is raw-alert throughput, $X^{inc}_m$ is incident throughput, $H$ is arrival horizon in hours.

**Units.** Alerts per hour and incidents per hour.

**Numerical example.** $N^{comp, raw} = 70$, $H = 8$. $X^{raw} = 8.75$ per hour, against arrival rate 9. The gap is 2 pending alerts.

**Role in the simulation.** Throughput is divided by $H$, not by $T^{end}$, so scenarios with the same $H$ are comparable. A throughput below the arrival rate signals pending work.

### E31 — Maximum queue length

**Formula**

$$
Q^{max}_m = \max_{0 \le t \le T^{end}_m} Q(t).
$$

**Symbols.** $Q^{max}_m$ is the largest queue length seen in replication $m$.

**Units.** Incidents.

**Numerical example.** If the queue peaked at 12 during the surge and was 2 on average, $Q^{max} = 12$, $L^q = 2$. The mean hides the spike; the maximum shows it.

**Role in the simulation.** Reports the worst congestion, which is what an operator remembers. It is especially important in Scenario B, the surge.

### E32 — SLA violation indicator

**Formula**

$$
y_i^{SLA} = \mathbf{1}\{W_i^q > \theta_{s_i}^{SLA}\}.
$$

**Symbols.** $y_i^{SLA} = 1$ if alert $i$ violates SLA, else 0. $\theta_s^{SLA}$ is the SLA waiting threshold for severity $s$.

**Units.** Dimensionless indicator. $W_i^q$ and $\theta_s^{SLA}$ in minutes.

**Numerical example.** Critical alert waits 22 minutes, $\theta_C^{SLA} = 15$. $22 > 15$, so $y^{SLA} = 1$. A High alert waiting 22 minutes, $\theta_H^{SLA} = 60$, gives $y^{SLA} = 0$.

**Role in the simulation.** Turns a continuous waiting time into a countable violation. SLA is on queue waiting $W^q$ in version 1.0, not on total waiting or response, so correlation delay does not create a false SLA violation.

### E33 — SLA violation count and rate

**Formula**

$$
V_m = \sum_{i \in \mathcal{I}^{comp}_m} y_i^{SLA}, \qquad r^{SLA}_m = \frac{V_m}{N^{comp, raw}_m}.
$$

**Symbols.** $V_m$ is violation count, $r^{SLA}_m$ is violation rate.

**Units.** $V_m$ in alerts, $r^{SLA}_m$ dimensionless, often shown as a percentage.

**Numerical example.** $V = 5$, $N^{comp, raw} = 70$. $r^{SLA} = 5/70 = 0.0714$, or 7.14%. That exceeds the 5% feasibility target in §12.

**Role in the simulation.** $V_m$ feeds the penalty cost. $r^{SLA}_m$ feeds the feasibility constraint. Both are reported overall and by severity.

### E34 — SLA violation rate by severity

**Formula**

$$
r^{SLA}_{m,s} = \frac{\sum_{i \in \mathcal{I}^{comp}_m, \, s_i = s} y_i^{SLA}}{N^{comp, raw}_{m,s}}.
$$

**Symbols.** $N^{comp, raw}_{m,s}$ is completed raw alerts of severity $s$.

**Units.** Dimensionless fraction.

**Numerical example.** Critical completed $= 6$, violations $= 2$. $r^{SLA}_{C} = 2/6 = 0.333$, or 33.3%. Low completed $= 25$, violations $= 0$. $r^{SLA}_{L} = 0$.

**Role in the simulation.** Prevents a good overall rate from hiding a bad Critical rate. The optimisation constraint uses the overall rate, but the report must show the by-severity rates.

### E35 — Critical 95th percentile waiting time

**Formula (definition).** $W^{q,C}_{95}$ is the value such that 95% of completed Critical queue waiting times are $\le W^{q,C}_{95}$.

$$
\Pr\{W^{q} \le W^{q,C}_{95} \mid s = C\} = 0.95.
$$

**Symbols.** $W^{q,C}_{95}$ is the 95th percentile.

**Units.** Minutes.

**Numerical example.** Critical waiting times in minutes: 2, 5, 8, 12, 18, 30. The 95th percentile is near the largest value, about 28–30 minutes, while the mean is 12.5 minutes. The mean hides the tail; the percentile shows it.

**Role in the simulation.** The mean can pass while the tail fails. Reporting the 95th percentile shows whether a few Critical alerts waited very long, which is what matters operationally.

> **شرح بالمصري:**
> الإنتاجية هي اللي خلص مقسوم على 8 ساعات، ولو أقل من معدل الوصول يبقى فيه معلّقين. ومخالفة الـ SLA بتتحسب لو انتظار الطابور عدّى حد درجته: الحرج 15 دقيقة، والعالي 60، والمتوسط 240، والمنخفض 480. وبنحسب العدد والنسبة الكلية ولكل درجة، لأن النسبة الكلية ممكن تبقى كويسة والحرج وحش. والـ 95th percentile بيوري أسوأ الحالات، مش المتوسط بس.

---

## 10. False-Positive Modeling

### E36 — FP probability by severity

**Formula**

$$
\Pr\{v_i = FP \mid s_i = s\} = f_s, \qquad \Pr\{v_i = TP \mid s_i = s\} = 1 - f_s.
$$

**Symbols.** $f_s$ is FP probability given severity $s$.

**Units.** Dimensionless probability.

**Numerical example.** $f_C = 0.15$, $f_H = 0.30$, $f_M = 0.50$, $f_L = 0.65$.

**Role in the simulation.** One Bernoulli draw per alert, with probability depending on its severity. This is how FP is generated without a classifier.

### E37 — Overall FP rate, derived

**Formula**

$$
f^{overall} = \sum_{s \in \mathcal{S}} p_s f_s.
$$

**Symbols.** $f^{overall}$ is the fraction of all alerts that are FP.

**Units.** Dimensionless.

**Numerical example.** $f^{overall} = 0.08(0.15) + 0.22(0.30) + 0.35(0.50) + 0.35(0.65) = 0.4805$. About 48% of alerts are FP. In 72 alerts, about 35 are FP.

**Role in the simulation.** $f^{overall}$ is an output of the parameters, not a parameter itself. Scenario F changes $f_s$ and the model recomputes $f^{overall}$. The report must not confuse the two.

### E38 — FP arrival rate

**Formula**

$$
\lambda^{FP} = \lambda_0 \cdot f^{overall}, \qquad \lambda^{TP} = \lambda_0 \cdot (1 - f^{overall}).
$$

**Symbols.** $\lambda^{FP}$ and $\lambda^{TP}$ are mean arrival rates of FP and TP alerts.

**Units.** Alerts per hour.

**Numerical example.** $\lambda_0 = 9$, $f^{overall} = 0.4805$. $\lambda^{FP} = 4.32$ per hour, $\lambda^{TP} = 4.68$ per hour. Almost half the arrivals need work but are not real threats.

**Role in the simulation.** Shows the load that FP creates. It is the input to the wasted-time calculation in E39.

### E39 — Analyst busy time wasted on FP

**Formula**

$$
\text{FP busy share} = \frac{\sum_{s} p_s f_s \tau_{s,FP}}{\bar{\tau}}, \qquad \bar{\tau} = \sum_{s} p_s \left[(1-f_s)\tau_{s,TP} + f_s \tau_{s,FP}\right].
$$

**Symbols.** Numerator is mean FP service minutes per raw alert. $\bar{\tau}$ is overall mean service minutes per raw alert from E13.

**Units.** Minutes divided by minutes, dimensionless fraction.

**Numerical example.** Numerator: $0.08(0.15)(12.5) + 0.22(0.30)(9) + 0.35(0.50)(6) + 0.35(0.65)(3.5) = 0.15 + 0.594 + 1.05 + 0.796 = 2.59$ minutes. $\bar{\tau} = 10.02$ minutes. FP busy share $= 2.59 / 10.02 = 0.259$, or 25.9% of analyst busy time.

**Role in the simulation.** This is the headline FP result: about one quarter of analyst time is spent on false alarms in the baseline, even though FP alerts are 48% of arrivals, because FP service is shorter. Scenario F measures how this share changes when $f_s$ changes.

> **شرح بالمصري:**
> احتمال الكاذب بيعتمد على الخطورة: الحرج 15% كاذب، والمنخفض 65% كاذب. والنسبة الكلية للكاذب حوالي 48%، يعني حوالي 35 تنبيه كاذب من 72. بس وقت المحللين الضايع على الكاذب حوالي 26% بس، لأن التحقيق في الكاذب أسرع من الحقيقي. وده رقم مهم في السيناريو F: لما نسبة الكاذب تزيد، وقت المحللين الضايع بيزيد، والانتظار بيزيد.

---

## 11. Attack Surge Modeling

### E40 — Piecewise-constant arrival rate with surge

**Formula**

$$
\lambda(t) =
\begin{cases}
\lambda_0 \cdot \phi, & t^{surge} \le t < t^{surge} + D^{surge}, \\
\lambda_0, & \text{otherwise.}
\end{cases}
$$

**Symbols.** $\lambda(t)$ is arrival rate at time $t$. $\phi$ is surge multiplier. $t^{surge}$ is surge start. $D^{surge}$ is surge duration.

**Units.** $\lambda(t)$ in alerts per hour, $t$, $t^{surge}$, $D^{surge}$ in minutes, $\phi$ dimensionless.

**Numerical example.** $\lambda_0 = 9$, $\phi = 2.5$, $t^{surge} = 120$, $D^{surge} = 60$. $\lambda(t) = 22.5$ per hour from minute 120 to minute 180, and 9 otherwise.

**Role in the simulation.** The generator switches rate at the surge boundaries. The surge is a change in the Poisson rate, not a batch of alerts arriving at one instant.

### E41 — Expected arrivals with a surge

**Formula**

$$
E[N^{raw}] = \frac{\lambda_0}{60} \left(H^{min} - D^{surge}\right) + \frac{\lambda_0 \phi}{60} D^{surge}.
$$

**Symbols.** $H^{min} = 60H$ is horizon in minutes. $N^{raw}$ is raw alerts generated.

**Units.** Alerts. Each term is (alerts per minute) $\times$ minutes.

**Numerical example.** $H^{min} = 480$, $D^{surge} = 60$, $\phi = 2.5$. $E[N^{raw}] = (9/60)(420) + (22.5/60)(60) = 63 + 22.5 = 85.5$ alerts, against 72 without a surge. The surge adds 13.5 alerts.

**Role in the simulation.** Pre-run check for Scenario B. It also gives the surge load for utilisation: during the surge, $\rho = 1.88$ for $c = 2$.

### E42 — Surge severity mix, separate effect

**Formula**

$$
\Pr\{s_i = s \mid t_i^{arr} \text{ in surge}\} = p_s^{surge}, \qquad \sum_s p_s^{surge} = 1.
$$

**Symbols.** $p_s^{surge}$ is severity probability during a surge.

**Units.** Dimensionless probability.

**Numerical example.** Baseline surge mix proposal: $p^{surge} = \{C: 0.20, H: 0.30, M: 0.30, L: 0.20\}$. Critical share rises from 8% to 20%. During the surge hour, expected Critical arrivals $= 22.5 \times 0.20 = 4.5$ per hour, against $9 \times 0.08 = 0.72$ per hour normally.

**Role in the simulation.** Keeps volume and mix as separate configurable effects. Scenario B can test volume only ($p^{surge} = p$), mix only ($\phi = 1$), or both. If they are mixed, the experiment cannot attribute the effect.

### E43 — Surge recovery, queue drain after the surge

**Formula (qualitative, with a bound).** Let $Q^{peak}$ be queue length at surge end. After the surge, the queue drains at net rate $c\bar{\mu} - \lambda_0$ incidents per hour, approximately, if no new surge occurs.

$$
\text{Approximate drain time} \approx \frac{Q^{peak}}{c\bar{\mu} - \lambda_0} \quad \text{hours, when } c\bar{\mu} > \lambda_0.
$$

**Symbols.** $Q^{peak}$ is queue at surge end. $c\bar{\mu}$ is service capacity per hour. $\lambda_0$ is normal arrival rate.

**Units.** $Q^{peak}$ in incidents, rates per hour, drain time in hours.

**Numerical example.** $Q^{peak} = 10$ incidents, $c\bar{\mu} = 11.98$, $\lambda_0 = 9$. Net drain $= 2.98$ per hour. Approximate drain time $= 10 / 2.98 = 3.36$ hours. The surge lasts 1 hour, but its queue effect lasts more than 3 hours. This is an approximation; the simulation measures the actual drain.

**Role in the simulation.** Explains why Scenario B must look at the queue-length time series after the surge, not only during it. A short surge can cause a long recovery.

> **شرح بالمصري:**
> الـ Surge يعني المعدل يتضرب في 2.5 لمدة ساعة، من 9 لـ 22.5 في الساعة، وبيضيف حوالي 13.5 تنبيه زيادة. ولازم نفرّق بين زيادة العدد وزيادة نسبة الحرج: في الـ Surge المقترح نسبة الحرج بتزيد من 8% لـ 20%. وبعد الـ Surge الطابور مش بيخلص على طول: لو الطابور وصل 10 في نهاية الـ Surge، والقدرة الصافية للتصفية حوالي 3 في الساعة، يبقى محتاج أكتر من 3 ساعات عشان يتصفى. وده ليه لازم نبص على الطابور بعد الـ Surge مش أثنائه بس.

---

## 12. Staffing Cost and Optimization Objective

### E44 — Salary cost

**Formula**

$$
C^{salary} = c \cdot w \cdot H^{op}.
$$

**Symbols.** $C^{salary}$ is salary cost per shift. $c$ is analysts. $w$ is analyst cost. $H^{op}$ is operational duration.

**Units.** $w$ in $ per hour per analyst, $H^{op}$ in hours, $C^{salary}$ in $.

**Numerical example.** $c = 2$, $w = 30$, $H^{op} = 8$. $C^{salary} = 480$ $. $c = 3$ gives $720$ $. $c = 5$ gives $1{,}200$ $.

**Role in the simulation.** This is the fixed cost of a configuration. It does not depend on random outcomes. All money values are synthetic assumptions.

### E45 — Penalty cost

**Formula**

$$
C^{penalty}_m = p^{pen} \cdot V_m.
$$

**Symbols.** $C^{penalty}_m$ is penalty in replication $m$. $p^{pen}$ is penalty per SLA violation. $V_m$ is violation count from E33.

**Units.** $p^{pen}$ in $ per violation, $V_m$ in violations, $C^{penalty}$ in $.

**Numerical example.** $p^{pen} = 200$, $V = 6$. $C^{penalty} = 1{,}200$ $. If $V = 1$, penalty $= 200$ $.

**Role in the simulation.** Turns SLA performance into money. Without a penalty, the cheapest configuration would always be $c = 1$. The penalty is what makes staffing a trade-off.

### E46 — Total cost

**Formula**

$$
C^{total}_m = C^{salary} + C^{penalty}_m, \qquad \bar{C}^{total} = \frac{1}{M^{rep}} \sum_{m=1}^{M^{rep}} C^{total}_m.
$$

**Symbols.** $C^{total}_m$ is total cost in replication $m$. $\bar{C}^{total}$ is mean total cost.

**Units.** $ in both.

**Numerical example.** $c = 2$, salary $480$, $V = 6$. Total $= 1{,}680$ $. $c = 3$, salary $720$, $V = 1$. Total $= 920$ $. In this illustration, $c = 3$ is cheaper in total despite higher salary. This is arithmetic, not a result.

**Role in the simulation.** $\bar{C}^{total}$ is the objective value for each configuration. It is compared across configurations in Scenario H.

### E47 — Feasibility constraints

**Formulas**

$$
\text{F1: } \bar{W}^{q,C} \le 15 \text{ min}, \qquad \text{F2: } \bar{r}^{SLA} \le 0.05, \qquad \text{F3: } \bar{U} \le 0.85, \qquad \text{F4: } \bar{N}^{pend, raw} \le 2.
$$

**Symbols.** $\bar{W}^{q,C}$ is mean Critical queue waiting. $\bar{r}^{SLA}$ is mean overall SLA violation rate. $\bar{U}$ is mean utilisation. $\bar{N}^{pend, raw}$ is mean pending raw alerts.

**Units.** Minutes, fraction, fraction, alerts.

**Numerical example.** A configuration with $\bar{W}^{q,C} = 12$ min passes F1, with $\bar{r}^{SLA} = 0.071$ fails F2, so it is infeasible even though Critical waiting is fine.

**Role in the simulation.** A configuration must pass **all** constraints to be feasible. The constraints are project targets, not industry standards, and need approval. F3 is the most debatable; if it is rejected, feasibility is F1, F2, and F4 only.

### E48 — Optimisation objective and search

**Formula**

$$
\min_{c \in \{1,2,3,4,5\}, \; \text{policy} \in \{FIFO, Priority\}} \bar{C}^{total}(c, \text{policy}) \quad \text{subject to F1–F4.}
$$

**Symbols.** The minimisation is over 10 tested configurations. $\bar{C}^{total}(c, \text{policy})$ is mean total cost of that configuration.

**Units.** $.

**Numerical example.** Suppose feasible costs are: $(c=3, Priority) = 920$ $, $(c=4, Priority) = 1{,}100$ $, $(c=3, FIFO) = 1{,}050$ $. The recommendation is $(3, Priority)$ at $920$ $, the cheapest feasible. $c = 2$ at $1{,}680$ $ is not feasible, so its lower salary does not matter.

**Role in the simulation.** This is Scenario H. The search is exhaustive enumeration over the tested set. The result is the **best feasible configuration among the tested alternatives**, not a proven global optimum.

> **شرح بالمصري:**
> التكلفة جزأين: أجر المحللين، وغرامة لكل مخالفة SLA. محللان بـ 480 دولار أجر في الوردية، وتلاتة بـ 720. والغرامة 200 دولار لكل مخالفة. والهدف نلاقي أرخص تشكيلة تعدّي الشروط الأربعة: انتظار الحرج أقل من 15 دقيقة، ونسبة المخالفات أقل من 5%، والاستغلال أقل من 85%، والمعلّقين أقل من 2 في المتوسط. وهنجرّب 10 تشكيلات بس، والأرخص من اللي يعدّي هو التوصية. وده مش أمثلية عالمية، ده أحسن حل من اللي جرّبناهم.

---

## 13. M/M/c Analytical Approximations Versus the Actual Simulation Model

### 13.1 What M/M/c is

M/M/c means: Markovian (Poisson) arrivals, Markovian (exponential) service, $c$ servers. It is a **reference model**, not the project model.

### 13.2 Erlang-C and M/M/c waiting time

**Formula — Erlang-C**

$$
C(c, a) = \frac{ \frac{a^c}{c!} \cdot \frac{c}{c - a} }{ \sum_{k=0}^{c-1} \frac{a^k}{k!} + \frac{a^c}{c!} \cdot \frac{c}{c - a} }, \qquad a = \frac{\lambda}{\mu} < c.
$$

**Formula — Expected queue waiting time**

$$
E[W^q] = \frac{C(c, a)}{c\mu - \lambda}.
$$

**Symbols.** $C(c, a)$ is the probability an arrival must wait. $a$ is offered load in Erlangs.

**Units.** $\lambda$ and $\mu$ per hour, $E[W^q]$ in hours, multiply by 60 for minutes.

**Numerical example — validation case.** $\lambda = 6$/hr, mean service 10 min, $\mu = 6$/hr, $c = 2$, $a = 1$. $C(2,1) = 1/3 \approx 0.333$. $E[W^q] = 0.333 / (12 - 6) = 0.0556$ hr $= 3.33$ min. $E[L^q] = \lambda E[W^q] = 0.333$.

**Role.** Validation only. The simulation must reproduce about 3.33 minutes in this reduced case. If it does not, the engine is wrong.

### 13.3 Distinction table — do not mix the two models

| Feature | M/M/c analytical model | Actual simulation model |
|---|---|---|
| Arrivals | Poisson, constant $\lambda$ | Poisson, piecewise $\lambda(t)$ with surge |
| Service | Exponential, one mean $1/\mu$ | Lognormal, mean $\tau_{s,v}$ by severity and verdict |
| Classes | One class | Four severities, two verdicts, four sources |
| Queue discipline | FIFO only | FIFO and non-preemptive severity-priority |
| Correlation | None | Optional, window $W^{corr}$ |
| SLA, cost, escalation | Not in the model | Measured and optimised |
| Result | Closed-form $E[W^q]$, $E[L^q]$ | Measured $\bar{W}^q$, $\bar{R}$, $r^{SLA}$, $U$, cost from replications |

**Rule for the report.** A number is labelled **analytical (M/M/c)** only if it was computed from the formulas in §13.2 under the assumptions in §13.2. A number is labelled **simulation** if it came from SimPy replications. The two must never be presented in the same column without a label.

> **شرح بالمصري:**
> M/M/c هو نموذج نظري بسيط: وصول بواسون وخدمة أسية ونوع واحد و FIFO. وده ليه معادلات جاهزة زي Erlang-C. أما نموذج المحاكاة الحقيقي ففيه 4 درجات خطورة وأولوية و Surge ودمج وخدمة لوغ-نورمال. فالمعادلات النظرية بنستخدمها بس للتحقق في الحالة البسيطة، والنتائج الحقيقية للمشروع بتيجي من المحاكاة. وممنوع نخلط الرقمين من غير ما نكتب ده نظري وده محاكاة.

---

## 14. Worked End-to-End Numerical Example — One Baseline Shift

This example uses one replication's expected values, not a simulated run. It shows how the equations chain together.

1. **Arrivals.** $\lambda_0 = 9$, $H = 8$. $E[N^{raw}] = 72$ (E2).
2. **Severity.** Expected counts: C 5.76, H 15.84, M 25.20, L 25.20 (E6).
3. **FP.** $f^{overall} = 0.4805$. Expected FP $= 34.6$, TP $= 37.4$ (E37).
4. **Service.** $\bar{\tau} = 10.02$ min, $\bar{\mu} = 5.99$/hr (E13). Total analyst work $= 72 \times 10.02 = 721$ analyst-minutes $= 12.0$ analyst-hours.
5. **Utilisation.** Capacity $= 2 \times 8 = 16$ analyst-hours. $\rho = 12.0 / 16 = 0.75$ (E20).
6. **Throughput if no pending.** $X^{raw} = 72 / 8 = 9$ per hour (E30).
7. **FP waste.** FP busy share $= 25.9\%$ (E39). FP work $= 0.259 \times 721 = 187$ analyst-minutes.
8. **Cost if $V = 6$.** Salary $480$, penalty $1{,}200$, total $1{,}680$ $ (E44–E46).
9. **Check.** Little's Law: if $\bar{W}^q = 20$ min, $L^q = 0.15 \times 20 = 3.0$ incidents (E29). The integral in E28 should give about 3.0.

If the simulation gives very different numbers in a baseline run, the first place to look is the generator and the service-time conversion in E10, not the dashboard.

---

## 15. Summary Table of All Equations and Assumptions

| # | Equation | What it gives |
|---|---|---|
| E1–E3 | Poisson count, mean, exponential gaps | Arrival law |
| E4–E5 | Per-severity rate, offered load | Load by class |
| E6–E8 | Severity, source, joint classification | Alert attributes |
| E9–E13 | Lognormal, mean, variance, exponential, mean service | Service law |
| E14–E19 | Priority numbers, non-preemptive rule, Cobham, conservation, starvation | Queue discipline |
| E20–E23 | Theoretical and empirical utilisation | Stability and busy time |
| E24–E29 | Waiting, response, means, queue integral, Little's Law | Time performance |
| E30–E35 | Throughput, maximum queue, SLA indicator, rates, percentile | SLA performance |
| E36–E39 | FP probability, overall rate, FP rate, FP busy share | False-positive cost |
| E40–E43 | Surge rate, expected arrivals, surge mix, drain | Surge effect |
| E44–E48 | Salary, penalty, total cost, constraints, optimisation | Cost and choice |

**Assumptions carried from Phase 1, unchanged.** Analysts identical (A1), unlimited queue (A2), source and severity independent (A3), group service $= $ root $+ 2$ min per child (A4), FP service $= $ half TP service (A5), lognormal $\sigma = 0.6$ (A6), no warm-up deletion (A7), escalation flag only (A8), Poisson arrivals (A9), all parameters synthetic (A10), correlation key $(u, s)$ only (A11), SLA on queue waiting only (A12). See Phase 1 §16 for reason, impact, and future improvement for each.

**What still needs approval.** The same 12 items in Phase 1 §17.3. This handbook introduces no new baseline number, except the Cobham two-class illustration in E16, which is labelled as an illustration for $c = 1$ and is not a baseline result.

---

## Approval

**Status:** Equation handbook complete for review.
**Next step:** Review the 12 approval items in Phase 1 §17.3. Do not start Phase 2 code until they are fixed, as instructed.

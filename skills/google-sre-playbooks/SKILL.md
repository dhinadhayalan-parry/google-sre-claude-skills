---
name: google-sre-playbooks
description: Google SRE playbooks (SRE Book 1e/2e, SRE Workbook, Building Secure and Reliable Systems) as runnable workflows. Use for SLIs/SLOs and error budgets, burn-rate alerting, pager noise, incident command, postmortems, on-call, toil, capacity and NALSD design reviews, overload and cascading failures, chaos and game days, canaries and releases, DR, peak readiness, AI in SRE, and SRE org or culture questions.
---

# Google SRE Playbooks

57 tactical playbooks distilled from Google's public SRE literature, plus fill-in templates and a calculator for the arithmetic. Each playbook has principles, a numbered workflow, decision rules, an output template, anti-patterns, related playbooks and canonical links on sre.google.

## How to use this skill

1. **Route.** Match the request to one to three playbooks in the index below and read only those files. Most real asks chain two or three (e.g. `sli-slo-design` → `alerting-on-slos` → `error-budget-policy`). Follow each playbook's "Related skills" line to find the next one; those names map to files in this index.
2. **Elicit before inventing.** If the playbook needs inputs the person has not given — critical user journeys, traffic volumes, current compliance, incident timeline, team size — ask for them first. Never fabricate CUJs, SLIs, metrics or timelines from a service name. Give a short list of concrete questions, not a questionnaire.
3. **Prefer live evidence.** When metrics, alert history, tickets, postmortems, dashboards or IaC are available (pasted, attached, or via connected tools), work from them instead of generic advice, and say which data each conclusion rests on.
4. **Do the math with the calculator,** not in your head (see below).
5. **Produce the playbook's output template**, filled in, with owners and next actions. For long-lived artifacts use the full template in `templates/`.
6. **Cite the source** (e.g. "SRE Workbook, Alerting on SLOs") when a recommendation leans on a specific chapter. Link to sre.google; do not reproduce book text.

### Operating rules that apply across every playbook

- 100% is never the target. Reliability is a product decision traded against velocity and cost.
- Measure from the user's perspective (good events / valid events); infra metrics alone are not SLIs.
- In a live incident: mitigate first, root-cause later; separate IC from hands-on debugging; one state doc.
- Postmortems are blameless; action items fix systems, are typed prevent/detect/mitigate, and have owners and dates.
- Automate toil, but keep humans accountable for risky or irreversible production actions — including actions proposed by AI.
- Translate guidance into the person's actual stack (e.g. Prometheus/Grafana/OpenTelemetry, Kubernetes, Terraform/OpenTofu, GitHub Actions/ArgoCD, Datadog, cloud provider SLO tooling) rather than Google-internal terms. Generated config should be production-ready, least-privilege and free of placeholders in core logic.
- Note trade-offs (cost, operational complexity, performance) when recommending an approach.

## Calculator — `scripts/sre_calc.py`

Stdlib-only Python; run it rather than computing by hand.

| Command | Gives |
|---|---|
| `python3 scripts/sre_calc.py budget --slo 99.9 --window 30d --events 250000000` | Error budget, downtime per window/week/day, allowed bad events; warns on low traffic |
| `python3 scripts/sre_calc.py burn --slo 99.9 --window 28d` | Workbook multi-window multi-burn-rate thresholds (page 2%/1h, page 5%/6h, ticket 10%/3d) |
| `python3 scripts/sre_calc.py prom --slo 99.9 --window 30d --service checkout --errors '<PromQL with [{w}]>' --total '<PromQL with [{w}]>' --runbook <url>` | Prometheus recording rules per window + MWMBR alert rules as YAML |
| `python3 scripts/sre_calc.py compose --serial 99.95 99.9 --parallel 99.5 99.5` | Composed availability of serial hard deps and independent replicas |

Validate generated Prometheus rules with `promtool check rules` before they ship.

## Templates — `templates/`

| File | Use for |
|---|---|
| `slo-document.md` | SLO doc with CUJ interview, objectives table, budgets, alerting, open questions |
| `error-budget-policy.md` | What happens when the budget is exhausted: freezes, escalation, exceptions |
| `incident-state.md` | Live incident state doc (IC, roles, impact, timeline, next update) |
| `postmortem.md` | Blameless postmortem with typed action items |
| `oncall-handoff.md` | Shift handoff |
| `launch-checklist.md` | Launch readiness review |
| `nalsd-worksheet.md` | Non-abstract large system design: requirements, numbers, bottlenecks, iterations |

## Common chains

| Ask | Chain |
|---|---|
| "Set SLOs for X" | `sli-slo-design` → `alerting-on-slos` → `error-budget-policy` |
| "On-call is drowning" | `operational-overload` → `alert-noise-reduction` → `pager-hygiene` → `eliminating-toil` |
| Live Sev1 | `incident-management` → `effective-troubleshooting` → (`security-incident-response` if security) |
| After an incident | `learning-from-incidents` → `safety-engineering-stpa-cast` (complex control failures) → `outage-tracking` |
| Design review | `nalsd-system-design` → `capacity-planning` → `cascading-failures` → `designing-for-resilience` |
| Peak season / big launch | `seasonal-peak-readiness` or `reliable-launches` → `capacity-planning` → `canarying-releases` |
| Game day | `chaos-engineering` → `testing-for-reliability` → `disaster-planning` |
| AI ops / agents | `ai-supports-sre` (AI helping SRE) or `sre-supports-ai` (running AI systems reliably) |
| Building an IDP | `platform-engineering-sre` → `release-engineering` → `configuration-design` |
| Interview / study prep | `learning-path-sre`, then the topic playbooks; use `nalsd-system-design` for SRE system-design rounds |

## Playbook index

### Foundations — SLOs, alerting, toil

| Playbook | Use when |
|---|---|
| [`sre-foundations`](references/foundations/sre-foundations.md) | onboarding SREs, explaining what SRE is, framing reliability work, or starting a learning path |
| [`value-of-reliability`](references/foundations/value-of-reliability.md) | pitching SRE investment, justifying error budgets, or writing exec briefs |
| [`embracing-risk`](references/foundations/embracing-risk.md) | setting targets, debating uptime goals, or pushing back on perfectionism |
| [`sli-slo-design`](references/foundations/sli-slo-design.md) | creating or revising SLIs/SLOs, writing SLO docs, or choosing what to measure |
| [`error-budget-policy`](references/foundations/error-budget-policy.md) | defining what happens when an SLO is missed |
| [`composing-slos`](references/foundations/composing-slos.md) | deriving platform or path SLOs from dependencies |
| [`monitoring-observability`](references/foundations/monitoring-observability.md) | building dashboards, instrumentation plans, or observability architecture |
| [`alerting-on-slos`](references/foundations/alerting-on-slos.md) | creating burn alerts, replacing threshold spam, or tuning pages-per-shift |
| [`alert-noise-reduction`](references/foundations/alert-noise-reduction.md) | on-call is drowning, auditing alert health, or cutting false positives |
| [`anomaly-detection`](references/foundations/anomaly-detection.md) | tuning detectors, investigating weird metrics, or adding intelligent alerting |
| [`eliminating-toil`](references/foundations/eliminating-toil.md) | on-call is drowning in repetitive work, planning automation, or defending engineering time |
| [`simplicity`](references/foundations/simplicity.md) | reviewing architecture, killing complexity, or NALSD tradeoffs |
| [`availability-math`](references/foundations/availability-math.md) | converting SLOs to allowed downtime/failure counts |

### Operations — incidents, on-call, postmortems

| Playbook | Use when |
|---|---|
| [`on-call-excellence`](references/operations/on-call-excellence.md) | creating schedules, fixing burnout, or reviewing on-call health |
| [`effective-troubleshooting`](references/operations/effective-troubleshooting.md) | during incidents or deep production debugging |
| [`incident-management`](references/operations/incident-management.md) | live incidents and process design |
| [`emergency-response`](references/operations/emergency-response.md) | Sev-level events and emergency rollouts |
| [`crisis-management`](references/operations/crisis-management.md) | wide-impact disasters and security crises |
| [`learning-from-incidents`](references/operations/learning-from-incidents.md) | after incidents and when improving learning culture |
| [`safety-engineering-stpa-cast`](references/operations/safety-engineering-stpa-cast.md) | complex incident learning, proactive change safety, and preparing STAMP-ready evidence |
| [`outage-tracking`](references/operations/outage-tracking.md) | reliability reporting and quarterly planning |
| [`pager-hygiene`](references/operations/pager-hygiene.md) | as a lightweight companion to alert-noise-reduction and on-call-excellence |

### Resilience — capacity, overload, chaos, data

| Playbook | Use when |
|---|---|
| [`designing-for-resilience`](references/resilience/designing-for-resilience.md) | architecture reviews and reliability design decisions |
| [`load-management`](references/resilience/load-management.md) | designing traffic systems or fixing imbalanced load |
| [`handling-overload`](references/resilience/handling-overload.md) | systems melt under traffic or retries, or designing anti-overload controls |
| [`cascading-failures`](references/resilience/cascading-failures.md) | during incidents with amplifying failure or design reviews for cascade risk |
| [`capacity-planning`](references/resilience/capacity-planning.md) | capacity reviews, launches, seasonal peaks, and resource risk |
| [`data-integrity`](references/resilience/data-integrity.md) | data risk reviews and backup strategy |
| [`data-pipelines`](references/resilience/data-pipelines.md) | ETL/stream reliability and pipeline SLOs |
| [`nalsd-system-design`](references/resilience/nalsd-system-design.md) | design interviews, RFCs, and capacity-aware design |
| [`distributed-consensus-reliability`](references/resilience/distributed-consensus-reliability.md) | designing strongly consistent control planes or debugging quorum pain |
| [`chaos-engineering`](references/resilience/chaos-engineering.md) | chaos planning, fault injection, game days, or blast-radius reviews |
| [`seasonal-peak-readiness`](references/resilience/seasonal-peak-readiness.md) | Black Friday/Cyber Monday, year-end, or any correlated traffic surge readiness review |

### Delivery — release, canary, config, platform

| Playbook | Use when |
|---|---|
| [`release-engineering`](references/delivery/release-engineering.md) | improving CI/CD reliability and release process design |
| [`canarying-releases`](references/delivery/canarying-releases.md) | before risky prod changes and when building progressive delivery |
| [`configuration-design`](references/delivery/configuration-design.md) | config platform design and config-caused outages |
| [`testing-for-reliability`](references/delivery/testing-for-reliability.md) | improving test strategy for production confidence |
| [`software-engineering-in-sre`](references/delivery/software-engineering-in-sre.md) | planning SRE roadmaps and engineering allocation |
| [`automation-tooling`](references/delivery/automation-tooling.md) | building ops automation, Autopilot-style systems, or AI ops agents |
| [`reliable-launches`](references/delivery/reliable-launches.md) | big launches and production readiness style gates |
| [`platform-engineering-sre`](references/delivery/platform-engineering-sre.md) | building internal platforms and developer reliability paths |

### Security & disaster

| Playbook | Use when |
|---|---|
| [`security-reliability-design`](references/security/security-reliability-design.md) | security and reliability requirements collide |
| [`disaster-planning`](references/security/disaster-planning.md) | DR programs and wide-scale outage preparedness |
| [`security-incident-response`](references/security/security-incident-response.md) | suspected compromise and security+reliability incidents |

### Cloud, AI, and non-Google environments

| Playbook | Use when |
|---|---|
| [`ai-supports-sre`](references/ai/ai-supports-sre.md) | adopting AI ops tools or agentic incident helpers |
| [`sre-supports-ai`](references/ai/sre-supports-ai.md) | productionizing models/agents/GPU fleets |
| [`cloud-reliability`](references/ai/cloud-reliability.md) | cloud architecture and ops model design |
| [`sre-in-diverse-environments`](references/ai/sre-in-diverse-environments.md) | classic Google-scale patterns do not fit and you need pragmatic reliability |

### Organization — culture, engagement, meetings

| Playbook | Use when |
|---|---|
| [`sre-culture`](references/organization/sre-culture.md) | culture blocks SRE adoption or blameless learning |
| [`sre-hiring-training`](references/organization/sre-hiring-training.md) | hiring loops, ramp plans, and career frameworks |
| [`sre-org-structures`](references/organization/sre-org-structures.md) | designing or reorging SRE |
| [`sre-engagement-model`](references/organization/sre-engagement-model.md) | taking on or offboarding services |
| [`operational-overload`](references/organization/operational-overload.md) | a team is drowning |
| [`sre-communication`](references/organization/sre-communication.md) | meeting design and stakeholder management |
| [`production-meetings`](references/organization/production-meetings.md) | weekly/biweekly prod reviews |
| [`organizational-change`](references/organization/organizational-change.md) | transformations and reliability programs |
| [`learning-path-sre`](references/organization/learning-path-sre.md) | onboarding, self-study, or building a curriculum |

## Attribution

Adapted from [mawero83/google-sre-skills](https://github.com/mawero83/google-sre-skills) (MIT; see `LICENSE`). Not affiliated with Google; concepts cite public material at sre.google.

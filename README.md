# Google SRE Playbooks for Claude

[![ci](https://github.com/dhinadhayalan-parry/google-sre-claude-skills/actions/workflows/ci.yml/badge.svg)](https://github.com/dhinadhayalan-parry/google-sre-claude-skills/actions/workflows/ci.yml)
[![release](https://img.shields.io/github/v/release/dhinadhayalan-parry/google-sre-claude-skills)](https://github.com/dhinadhayalan-parry/google-sre-claude-skills/releases/latest)
[![license: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

A Claude skill that turns Google's Site Reliability Engineering practices into workflows you can run in a chat: design SLIs and SLOs from critical user journeys, generate multi-window burn-rate alerts, command an incident, write a blameless postmortem, run a NALSD design review, plan a game day, get ready for peak season, and more.

It is built for the moments you need SRE structure most: mid-incident, mid-design-review, or when someone asks "what should our SLO be?"

## What's inside

```
skills/google-sre-playbooks/
├── SKILL.md            # Router: intent → playbook, cross-cutting rules, index
├── references/         # 57 playbooks across 7 domains
│   ├── foundations/    # SLIs/SLOs, error budgets, alerting, toil, availability math
│   ├── operations/     # incident command, troubleshooting, on-call, postmortems, STPA/CAST
│   ├── resilience/     # capacity, overload, cascading failures, chaos, NALSD, data integrity
│   ├── delivery/       # release engineering, canaries, config, testing, platform engineering
│   ├── security/       # secure + reliable design, DR, security incident response
│   ├── ai/             # AI for SRE, SRE for AI, cloud, non-Google environments
│   └── organization/   # culture, engagement models, production meetings, hiring
├── templates/          # SLO doc, error budget policy, incident state, postmortem,
│                       # on-call handoff, launch checklist, NALSD worksheet
└── scripts/sre_calc.py # error budget, burn-rate and Prometheus rule calculator
```

### Design choices

- **One skill, not 57.** A single router matches the request to the 1 to 3 playbooks it needs and reads only those. Fewer competing skill descriptions means more reliable triggering and less context spent.
- **Elicit before inventing.** The skill asks for critical user journeys, traffic and current compliance before it drafts an SLI. It never makes up metrics from a service name.
- **Evidence over generic advice.** When metrics, alert history or postmortems are available, it works from them and says which data each conclusion rests on.
- **Humans stay accountable.** Mitigation first in incidents, blameless postmortems, and no autonomous risky production actions, including ones an AI proposes.
- **Deterministic math.** Error budget and burn-rate arithmetic runs in a script, not in the model's head.

## The calculator

Stdlib-only Python 3.10+.

```bash
S=skills/google-sre-playbooks/scripts/sre_calc.py

# Error budget, downtime equivalents, allowed bad events
python3 $S budget --slo 99.9 --window 30d --events 250000000

# SRE Workbook multi-window multi-burn-rate thresholds
python3 $S burn --slo 99.9 --window 28d

# Prometheus recording + alerting rules ({w} is replaced by each window)
python3 $S prom --slo 99.9 --window 30d --service checkout \
  --errors 'sum(rate(http_requests_total{job="checkout",code=~"5.."}[{w}]))' \
  --total  'sum(rate(http_requests_total{job="checkout"}[{w}]))' \
  --runbook https://runbooks.example.com/checkout-slo > checkout-slo-rules.yml
promtool check rules checkout-slo-rules.yml

# Composed availability of serial dependencies and redundant replicas
python3 $S compose --serial 99.95 99.9 --parallel 99.5 99.5
```

Burn-rate tiers follow the SRE Workbook recommendation for a 30-day window:

| Severity | Budget consumed | Long window | Short window | Burn rate |
|----------|----------------:|------------:|-------------:|----------:|
| Page     | 2%  | 1h | 5m  | 14.4 |
| Page     | 5%  | 6h | 30m | 6    |
| Ticket   | 10% | 3d | 6h  | 1    |

For other windows the script rescales the burn rate (budget fraction × SLO window ÷ long window).

## Install

**Claude apps (web, desktop):** download [`google-sre-playbooks.skill`](https://github.com/dhinadhayalan-parry/google-sre-claude-skills/releases/latest/download/google-sre-playbooks.skill) from the [latest release](https://github.com/dhinadhayalan-parry/google-sre-claude-skills/releases/latest) and upload it in Claude's skill settings.

**Claude Code:**

```bash
git clone https://github.com/dhinadhayalan-parry/google-sre-claude-skills.git
mkdir -p ~/.claude/skills
cp -r google-sre-claude-skills/skills/google-sre-playbooks ~/.claude/skills/
```

Then just ask, for example:

- "Design SLIs and SLOs for our checkout API"
- "Turn our 99.9% availability SLO into burn-rate alerts for Prometheus"
- "Our primary on-call gets 40 pages a night. Build a noise reduction plan."
- "I'm IC on a Sev1. Set up roles and a state doc."
- "NALSD this design: 50k QPS writes, 3 regions, 90-day retention"
- "Plan a game day for our payment service."

## Development

```bash
python3 -m unittest discover -s tests -v
```

CI (GitHub Actions) runs the unit tests on Python 3.10 and 3.13, validates generated rules with `promtool`, builds the `.skill` package as an artifact, and attaches it to a GitHub release when you push a `v*` tag:

```bash
git tag v1.0.0 && git push origin v1.0.0
```

## Credits and license

Playbook content builds on the open-source [google-sre-skills](https://github.com/mawero83/google-sre-skills) pack (MIT). The router, cross-cutting guardrails, calculator, tests and CI were added in this repo.

Concepts reference Google's public SRE material at [sre.google](https://sre.google/): *Site Reliability Engineering* (1st and 2nd editions), *The Site Reliability Workbook*, and *Building Secure and Reliable Systems*. Not affiliated with Google.

Released under the [MIT License](LICENSE). 
# Chaos Engineering

<!-- playbook: chaos-engineering | domain: resilience -->
> **Use when:** Design and run chaos / resilience experiments the Google Cloud + Principles of Chaos way: CUJ steady-state, hypotheses, blast radius, basics-before-cleverness, dry/isolated first, evidence ladders, and remediations. Use for chaos planning, fault injection, game days, or blast-radius reviews.

**Domain:** `resilience`  
**Sources:** SRE Book 1e Ch17 (testing themes), SRE Book 2e Ch14/17, Google Cloud chaos engineering guidance, Principles of Chaos Engineering

## When to use

- Planning chaos experiments or game days
- Fault injection / resilience rehearsal
- Validating degrade modes and abort criteria
- Turning postmortems into executable failure hypotheses

## Principles

- Unit of value is a verified engineering decision for a customer journey — not scenario count.
- Build a hypothesis around measurable steady state (SLI/SLO proxies), then try to disprove it.
- Basics before cleverness: cover proven incident classes before novel multi-fault art.
- Blast chains matter more than isolated component kills; model shared deps and amplifiers.
- Minimize blast radius; dry/isolated and nonprod first; production only with written RoE.
- Silence is failure: if detection would not page, the experiment found an observability gap.
- Label evidence: observed config → hypothesized → reproduced behavior; unknown ≠ pass.

## Workflow

1. Confirm CUJs and steady-state metrics (`sli-slo-design`); ask 'Don't I need an SLO?' if missing.
2. Write RoE: scope, mode (dry / isolated / selective prod), abort criteria, approver, comms.
3. Inventory proven failure classes from postmortems for this stack; schedule those first.
4. Map topology neighborhood: callers, deps, shared pools, autoscalers, healthchecks.
5. Optional: run a light STPA pass (`safety-engineering-stpa-cast`) for control-loop hazards.
6. Design experiments: real-world variables, expected CUJ impact, affected vs not-affected.
7. Execute with observability on; stop on abort; capture timelines and customer-visible signals.
8. Score findings; rank remediations by blast radius × likelihood × detectability gap.
9. Close with owners, verification tests, and whether the basic-bar cell is now covered.

## Decision guide

- If no steady-state / SLO → do readiness discovery; mark provisional; do not claim pass/fail.
- If only unit/integration tests exist → still useful, but do not call it chaos until deps + CUJ metrics are in play.
- If HC stays green while CUJ fails → treat as must-fix detection gap.
- If max replicas equals partition count → backlog soak is impossible; experiment must include that constraint.
- Combinations only after the basic bar for that stack is green or explicitly blocked with a plan.

## Output template

```markdown
# Chaos engagement brief
- CUJs + steady state:
- RoE / mode / abort:
- Proven classes covered first:
- Hypotheses (variable → expected CUJ effect):
- Blast chain (affected / not-affected):
- Evidence ladder per finding:
- Remediations (ranked) + owners:
- Detection gaps:
- Follow-ups / basic-bar status:
```

## Anti-patterns

- Breaking prod without RoE, abort, or steady-state metrics.
- Catalog of failure modes counted as coverage without execution.
- Scenario bingo disconnected from CUJs and remediations.
- Retry folklore without code/config evidence.
- Calling a green scorecard when sensors cannot see the CUJ.

## Steady-state hypothesis template

> While `<CUJ>` runs at `<load>`, `<SLI>` stays within `<bound>` for `<window>`
> even if `<failure variable>` occurs. Abort if `<customer-visible abort>`.

## Experiment quality bar

| Bar | Meaning |
|-----|---------|
| Journey-linked | Ties to a named CUJ / SLO |
| Realistic | Failure happens in your stack (timeouts, drains, disk, deps) |
| Observable | Would pages/alerts fire before customers complain? |
| Contained | Blast radius + abort documented |
| Actionable | Finding becomes a ranked fix or explicit risk accept |

## Basics-before-cleverness checklist

- Deploy / config half-release and shallow health
- Process death while HC green
- Missing client timeouts vs LB idle
- Dependency outage / stall with retry amplification
- Queue/consumer scale ceilings (HPA/KEDA vs partitions)
- Shared datastore writer cliffs and hot keys
- Disk / connection / quota ceilings on stateful deps

Novel multi-fault experiments come **after** these are executed or blocked with owners.

## Related skills

`testing-for-reliability`, `designing-for-resilience`, `cascading-failures`, `safety-engineering-stpa-cast`, `sli-slo-design`, `disaster-planning`, `seasonal-peak-readiness`

## Canonical references

- [Getting started with chaos engineering](https://cloud.google.com/blog/products/devops-sre/getting-started-with-chaos-engineering)
- [Principles of Chaos Engineering](https://principlesofchaos.org/)
- [Testing for Reliability](https://sre.google/sre-book/testing-for-reliability/)

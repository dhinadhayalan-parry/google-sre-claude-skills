# Composing SLOS

<!-- playbook: composing-slos | domain: foundations -->
> **Use when:** Compose multi-service reliability mathematically: serial vs parallel dependencies, hedging, and dependency budgets. Use when deriving platform or path SLOs from dependencies.

**Domain:** `foundations`  
**Sources:** SRE Book 2e Appendix E, Workbook Ch2 (advanced)

## When to use

- Service depends on many backends and needs a path SLO
- Debating whether dependency SLOs multiply correctly
- Designing hedging / parallel fanout reliability

## Principles

- Serial dependencies multiply availability (roughly); many 99.9% deps destroy path reliability.
- Parallel with hedging can improve latency/availability — model carefully.
- Budget dependencies intentionally; do not assume independent failures.
- Prefer fewer critical deps and soft dependencies with graceful degradation.

## Workflow

1. Draw the CUJ dependency graph (critical vs soft).
2. Classify edges: serial, parallel, hedged.
3. Compute approximate path availability from component SLOs.
4. Identify weakest links and redesign (cache, degrade, shed).
5. Document assumptions (independence, correlated failure domains).

## Decision guide

- If product of deps < target → reduce critical path or raise dep SLOs / add fallbacks.
- If failures correlate (same zone/region) → treat as shared failure domain, not independent.

## Output template

```markdown
# Composed SLO analysis
- CUJ path:
- Critical deps + their SLOs:
- Serial/parallel/hedged model:
- Estimated path reliability:
- Gaps vs target + mitigations:
```

## Anti-patterns

- Multiplying SLOs blindly without correlation analysis.

## Calculator

`python3 scripts/sre_calc.py compose --serial 99.95 99.9 --parallel 99.5 99.5` — serial product and independent-redundancy upper bound. Correlated failures (shared region, config, deploy) break the independence assumption; state it.

## Related skills

`sli-slo-design`, `designing-for-resilience`, `cascading-failures`

## Canonical references

- [Implementing SLOs](https://sre.google/workbook/implementing-slos/)
- [SRE Book 2e overview](https://sre.google/books/)

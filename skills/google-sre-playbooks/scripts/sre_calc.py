#!/usr/bin/env python3
"""SRE arithmetic helpers: error budgets, multi-window multi-burn-rate (MWMBR)
alert parameters, Prometheus rule generation, and dependency composition.

Stdlib only. Examples:
  sre_calc.py budget  --slo 99.9 --window 30d --events 250000000
  sre_calc.py burn    --slo 99.9 --window 30d
  sre_calc.py prom    --slo 99.9 --window 30d --service checkout \
      --errors 'sum(rate(http_requests_total{job="checkout",code=~"5.."}[{w}]))' \
      --total  'sum(rate(http_requests_total{job="checkout"}[{w}]))'
  sre_calc.py compose --serial 99.95 99.9 --parallel 99.5 99.5

Burn-rate policy follows the SRE Workbook "Alerting on SLOs" recommendation:
  page   2% of budget in 1h  (short window 5m)
  page   5% of budget in 6h  (short window 30m)
  ticket 10% of budget in 3d (short window 6h)
"""
from __future__ import annotations

import argparse
import logging
import re
import sys
from dataclasses import dataclass

log = logging.getLogger("sre_calc")

_DUR = re.compile(r"^(\d+(?:\.\d+)?)([smhdw])$")
_SECONDS = {"s": 1, "m": 60, "h": 3600, "d": 86400, "w": 604800}


def parse_duration(text: str) -> float:
    """Parse '30d', '6h', '5m' into seconds."""
    m = _DUR.match(text.strip())
    if not m:
        raise argparse.ArgumentTypeError(f"invalid duration {text!r}; use e.g. 5m, 6h, 30d")
    secs = float(m.group(1)) * _SECONDS[m.group(2)]
    if secs <= 0:
        raise argparse.ArgumentTypeError("duration must be > 0")
    return secs


def parse_pct(text: str) -> float:
    try:
        v = float(text)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(f"not a number: {text!r}") from exc
    if not 0 < v < 100:
        raise argparse.ArgumentTypeError("percentage must be strictly between 0 and 100 (100% is never a valid SLO)")
    return v


def fmt_duration(secs: float) -> str:
    if secs < 1:
        return f"{secs * 1000:.0f}ms"
    parts, rem = [], int(round(secs))
    for unit, size in (("d", 86400), ("h", 3600), ("m", 60), ("s", 1)):
        q, rem = divmod(rem, size)
        if q:
            parts.append(f"{q}{unit}")
    return " ".join(parts) or "0s"


def prom_duration(secs: float) -> str:
    for unit, size in (("d", 86400), ("h", 3600), ("m", 60), ("s", 1)):
        if secs >= size and secs % size == 0:
            return f"{int(secs // size)}{unit}"
    return f"{int(round(secs))}s"


@dataclass(frozen=True)
class BurnTier:
    severity: str
    budget_fraction: float  # share of the whole-window budget consumed
    long_window: float      # seconds

    def burn_rate(self, slo_window: float) -> float:
        return self.budget_fraction * slo_window / self.long_window

    @property
    def short_window(self) -> float:
        return self.long_window / 12  # Workbook: short window = 1/12 of long


WORKBOOK_TIERS = (
    BurnTier("page", 0.02, 3600),
    BurnTier("page", 0.05, 6 * 3600),
    BurnTier("ticket", 0.10, 3 * 86400),
)


def tiers_for(window: float) -> list[BurnTier]:
    usable = [t for t in WORKBOOK_TIERS if t.long_window < window]
    if len(usable) < len(WORKBOOK_TIERS):
        log.warning("SLO window %s is shorter than some alert windows; dropped those tiers", fmt_duration(window))
    return usable


def cmd_budget(a: argparse.Namespace) -> None:
    budget = 1 - a.slo / 100
    print(f"SLO {a.slo}% over {fmt_duration(a.window)}")
    print(f"  error budget          : {budget * 100:.4g}% of valid events")
    print(f"  full-outage equivalent: {fmt_duration(budget * a.window)} per window")
    for label, span in (("per day", 86400), ("per week", 604800)):
        if span <= a.window:
            print(f"  downtime {label:<13}: {fmt_duration(budget * span)}")
    if a.events is not None:
        allowed = int(round(a.events * budget, 6))  # round first: 1 - 0.999 is not exactly 0.001
        print(f"  allowed bad events    : {allowed:,} of {a.events:,}")
        if allowed < 100:
            log.warning("fewer than 100 allowed bad events: low-traffic service; use longer windows or min-volume guards")


def cmd_burn(a: argparse.Namespace) -> None:
    budget = 1 - a.slo / 100
    print(f"MWMBR for SLO {a.slo}% / {fmt_duration(a.window)} (budget {budget * 100:.4g}%)")
    print(f"{'severity':<8} {'budget':>7} {'long':>6} {'short':>6} {'burn':>7} {'err-ratio >':>12} {'exhausts in':>12}")
    for t in tiers_for(a.window):
        br = t.burn_rate(a.window)
        print(f"{t.severity:<8} {t.budget_fraction * 100:>6.0f}% {prom_duration(t.long_window):>6} "
              f"{prom_duration(t.short_window):>6} {br:>7.2f} {br * budget:>12.5%} {fmt_duration(a.window / br):>12}")
    print("Fire when BOTH long and short window error ratios exceed the threshold.")


def yq(text: str) -> str:
    """YAML single-quoted scalar."""
    return "'" + text.replace("'", "''") + "'"


def cmd_prom(a: argparse.Namespace) -> None:
    for name, expr in (("--errors", a.errors), ("--total", a.total)):
        if "{w}" not in expr:
            sys.exit(f"error: {name} must contain the '{{w}}' range placeholder, e.g. rate(x[{{w}}])")
    if not re.fullmatch(r"[a-zA-Z_][a-zA-Z0-9_]*", a.service):
        sys.exit("error: --service must be a valid Prometheus label value token [a-zA-Z_][a-zA-Z0-9_]*")
    budget = 1 - a.slo / 100
    tiers = tiers_for(a.window)
    windows = sorted({w for t in tiers for w in (t.long_window, t.short_window)})
    rec = f"{a.service}:sli_error_ratio:rate"
    out = ["groups:", f"  - name: {a.service}-slo-recording", "    rules:"]
    for w in windows:
        pw = prom_duration(w)
        err = a.errors.replace("{w}", pw)
        tot = a.total.replace("{w}", pw)
        out += [f"      - record: {rec}{pw}",
                f"        expr: {yq(f'({err}) / ({tot})')}",
                f"        labels: {{service: {a.service}}}"]
    out += [f"  - name: {a.service}-slo-alerts", "    rules:"]
    for i, t in enumerate(tiers, 1):
        br = t.burn_rate(a.window)
        lw, sw = prom_duration(t.long_window), prom_duration(t.short_window)
        thr = f"{br:.4g} * {budget:.6g}"
        out += [f"      - alert: {a.service.title().replace('_', '')}ErrorBudgetBurn{t.severity.title()}{i}",
                f"        expr: {yq(f'{rec}{lw} > ({thr}) and {rec}{sw} > ({thr})')}",
                "        labels:",
                f"          severity: {t.severity}",
                f"          service: {a.service}",
                "        annotations:",
                f"          summary: \"{a.service}: {t.budget_fraction:.0%} of {prom_duration(a.window)} error budget "
                f"burning within {lw} (burn rate {br:.3g}x)\"",
                f"          runbook_url: {yq(a.runbook)}"]
    print("\n".join(out))


def cmd_compose(a: argparse.Namespace) -> None:
    serial = 1.0
    for v in a.serial or []:
        serial *= v / 100
    parallel = 1.0
    if a.parallel:
        fail = 1.0
        for v in a.parallel:
            fail *= 1 - v / 100
        parallel = 1 - fail
    total = serial * parallel
    if a.serial:
        print(f"serial chain ({len(a.serial)} hard deps) : {serial * 100:.5f}%")
    if a.parallel:
        print(f"redundant set ({len(a.parallel)} replicas): {parallel * 100:.5f}%  (assumes independent failures)")
    print(f"composed upper bound        : {total * 100:.5f}%  -> {fmt_duration((1 - total) * 30 * 86400)} / 30d")


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("-v", "--verbose", action="store_true")
    sub = p.add_subparsers(dest="cmd", required=True)

    def common(sp):
        sp.add_argument("--slo", type=parse_pct, required=True, help="target in percent, e.g. 99.9")
        sp.add_argument("--window", type=parse_duration, default=parse_duration("30d"), help="SLO window (default 30d)")

    b = sub.add_parser("budget", help="error budget and downtime equivalents"); common(b)
    b.add_argument("--events", type=int, help="expected valid events in the window")
    b.set_defaults(fn=cmd_budget)

    r = sub.add_parser("burn", help="Workbook MWMBR thresholds"); common(r); r.set_defaults(fn=cmd_burn)

    pr = sub.add_parser("prom", help="emit Prometheus recording + alerting rules"); common(pr)
    pr.add_argument("--service", required=True)
    pr.add_argument("--errors", required=True, help="PromQL for bad-event rate; use {w} for the range")
    pr.add_argument("--total", required=True, help="PromQL for valid-event rate; use {w} for the range")
    pr.add_argument("--runbook", default="https://runbooks.example.internal/slo", help="runbook URL annotation")
    pr.set_defaults(fn=cmd_prom)

    c = sub.add_parser("compose", help="compose dependency availabilities")
    c.add_argument("--serial", type=parse_pct, nargs="+", help="hard dependencies in series (percent)")
    c.add_argument("--parallel", type=parse_pct, nargs="+", help="redundant replicas, any one suffices (percent)")
    c.set_defaults(fn=cmd_compose)

    a = p.parse_args(argv)
    logging.basicConfig(level=logging.DEBUG if a.verbose else logging.INFO,
                        format="%(levelname)s: %(message)s", stream=sys.stderr)
    if a.cmd == "compose" and not (a.serial or a.parallel):
        p.error("compose needs --serial and/or --parallel")
    a.fn(a)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        sys.exit(130)

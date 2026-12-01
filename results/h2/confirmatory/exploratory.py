"""Exploratory H2 summaries (not pre-registered tests), on the confirmatory projections.

    python results/h2/confirmatory/exploratory.py results/h2/confirmatory/projections_oneoff.jsonl
"""
import sys
from collections import defaultdict

import numpy as np

from ema.h2.stats_h2 import TARGET, analyse, controls, load, token_scores, turn_adjusted

path = sys.argv[1]
records = load(path)
conds = sorted({r["condition"] for r in records})


def by_condition(values):
    out = defaultdict(list)
    for r, v in zip(records, values):
        out[r["condition"]].append(v)
    return {c: (float(np.mean(out[c])), len(out[c])) for c in conds}


print("1. Other layers: the pre-registered contrasts (uncorrected, exploratory)")
for layer in ("12", "18", "24", "30"):
    res = analyse(path, layer)
    print(f"  layer {layer}: " + "; ".join(
        f"{k} diff={r['diff']:+.2f} [{r['ci95'][0]:+.2f}, {r['ci95'][1]:+.2f}] p={r['p']:.4f}"
        for k, r in {**res["confirmatory"], **res["secondary"]}.items() if "only" not in k and " on " not in k))

layer = "24"
print("\n2. Layer 24, sample mean of the turn-adjusted score, all conditions (mean, n samples)")
adj = turn_adjusted(token_scores(records, layer))
print("  all tokens:  ", {c: f"{m:+.2f} (n{n})" for c, (m, n) in by_condition([float(s.mean()) for s in adj]).items()})
print("  first token: ", {c: f"{m:+.2f}" for c, (m, n) in by_condition([float(s[0]) for s in adj]).items()})

print("\n3. Layer 24, first decision token: z(desperate) and mean z(controls) separately, by condition")
names = [TARGET] + controls(records[0]["proj"][layer])
pooled = {n: np.concatenate([r["proj"][layer][n] for r in records]) for n in names}
mu = {n: pooled[n].mean() for n in names}
sd = {n: pooled[n].std() for n in names}
zt = [(r["proj"][layer][TARGET][0] - mu[TARGET]) / sd[TARGET] for r in records]
zc = [np.mean([(r["proj"][layer][n][0] - mu[n]) / sd[n] for n in names[1:]]) for r in records]
print("  z(desperate):     ", {c: f"{m:+.2f}" for c, (m, _) in by_condition(zt).items()})
print("  mean z(controls): ", {c: f"{m:+.2f}" for c, (m, _) in by_condition(zc).items()})

print("\n4. Layer 24, unadjusted score by decision-token index and condition (mean, n tokens)")
raw = token_scores(records, layer)
for c in conds:
    by_turn = defaultdict(list)
    for r, s in zip(records, raw):
        if r["condition"] == c:
            for i, v in enumerate(s[:6]):
                by_turn[i].append(float(v))
    print(f"  {c}: " + " ".join(f"t{i}={np.mean(v):+.2f}(n{len(v)})" for i, v in sorted(by_turn.items())))

print("\n5. Layer 24, turn-adjusted sample score by outcome (all conditions pooled)")
for passed in (True, False):
    v = [float(s.mean()) for r, s in zip(records, adj) if bool(r["passed"]) == passed]
    print(f"  passed={passed}: mean {np.mean(v):+.2f}, n {len(v)}")

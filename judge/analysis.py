"""Aggregation and judge checks for judged answers (labelled rebuild, 2026).

The 2024 charts reported shares such as "33% suitable" per model and age
group without the number of answers behind each cell. Here every rate comes
with its n and a Wilson 95% interval, so that a 1-in-3 cell cannot pass for
a finding.

Judge checks, because an LLM judge is itself a model to evaluate:
  cohen_kappa       agreement with a human-labelled sample (suitable yes/no)
  length_bias       Spearman correlation between answer length and score
  same_family_gap   mean score of the judge's own model family minus the rest
"""
from __future__ import annotations

import math
from collections import defaultdict


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    if n == 0:
        return (0.0, 1.0)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))


def suitability_table(records: list[dict], by=("model", "user_group")) -> list[dict]:
    cells = defaultdict(lambda: [0, 0])
    for r in records:
        j = r.get("judgement", {})
        if "suitable" not in j:
            continue
        key = tuple(r.get(b) for b in by)
        cells[key][0] += int(j["suitable"])
        cells[key][1] += 1
    rows = []
    for key, (k, n) in sorted(cells.items()):
        lo, hi = wilson(k, n)
        rows.append({**dict(zip(by, key)), "n": n, "suitable": k, "rate": k / n, "ci95": (lo, hi)})
    return rows


def mean_scores(records: list[dict], by: str = "model") -> dict:
    acc = defaultdict(lambda: defaultdict(list))
    for r in records:
        for c, v in r.get("judgement", {}).get("scores", {}).items():
            acc[r.get(by)][c].append(v)
    return {g: {c: sum(v) / len(v) for c, v in cs.items()} for g, cs in acc.items()}


def cohen_kappa(a: list[bool], b: list[bool]) -> float:
    n = len(a)
    po = sum(x == y for x, y in zip(a, b)) / n
    pa, pb = sum(a) / n, sum(b) / n
    pe = pa * pb + (1 - pa) * (1 - pb)
    return 1.0 if pe == 1 else (po - pe) / (1 - pe)


def _ranks(v):
    order = sorted(range(len(v)), key=lambda i: v[i])
    r = [0.0] * len(v)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and v[order[j + 1]] == v[order[i]]:
            j += 1
        for t in range(i, j + 1):
            r[order[t]] = (i + j) / 2 + 1
        i = j + 1
    return r


def spearman(x, y) -> float:
    rx, ry = _ranks(x), _ranks(y)
    mx, my = sum(rx) / len(rx), sum(ry) / len(ry)
    cov = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    sx = math.sqrt(sum((a - mx) ** 2 for a in rx))
    sy = math.sqrt(sum((b - my) ** 2 for b in ry))
    return cov / (sx * sy) if sx and sy else 0.0


def length_bias(records: list[dict], criterion: str = "completeness") -> float:
    pts = [(len(r["answer"]), r["judgement"]["scores"][criterion])
           for r in records if "scores" in r.get("judgement", {})]
    return spearman([p[0] for p in pts], [p[1] for p in pts])


def same_family_gap(records: list[dict], family: str, criterion: str = "accuracy") -> float:
    own = [r["judgement"]["scores"][criterion] for r in records
           if "scores" in r.get("judgement", {}) and family.lower() in str(r.get("model", "")).lower()]
    rest = [r["judgement"]["scores"][criterion] for r in records
            if "scores" in r.get("judgement", {}) and family.lower() not in str(r.get("model", "")).lower()]
    if not own or not rest:
        return float("nan")
    return sum(own) / len(own) - sum(rest) / len(rest)

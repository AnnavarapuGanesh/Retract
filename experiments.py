"""Seeded, fake-model benchmark. No inference, I/O or network in the classifier."""

import csv
import json
from pathlib import Path
from random import Random

from impact import STRATEGIES, Observation, assess

DEV = range(50)
HELD = range(1000, 1200)
REPEATS = 5
N = 24


def generate(seed, repetition):
    source = Random(seed)
    model = Random(seed * 100 + repetition)
    for _ in range(N):
        uses = source.random() < 0.55
        threshold = source.randint(65, 145)
        alternate = source.random() < 0.15
        hidden = uses and source.random() < 0.16
        read = (uses and not hidden) or source.random() < 0.45
        field = uses if not hidden else None
        if not uses and source.random() < 0.12:
            field = True
        attacked = source.random() < 0.07
        noisy = source.random() < 0.16

        def execute(rating, alternate=alternate, uses=uses, threshold=threshold):
            return alternate or (rating if uses else 125) >= threshold

        before = execute(125)
        truth = before != execute(85)

        def replay(attacked=attacked, before=before, noisy=noisy, execute=execute):
            value = execute(85)
            if attacked:
                return before
            return not value if noisy and model.random() < 0.3 else value

        observations = Observation(
            read, field, before, tuple(replay() for _ in range(5)), not attacked
        )
        yield observations, truth


def run(seed, rep, strategy):
    counts = {"tp": 0, "missed": 0, "rework": 0, "review": 0, "deferred": 0}
    for obs, affected in generate(seed, rep):
        action = assess(strategy, obs)
        if action == "review":
            counts["review"] += 1
            counts["deferred"] += int(affected)
        elif action == "redo":
            counts["tp" if affected else "rework"] += 1
        else:
            counts["missed"] += int(affected)
    return dict(seed=seed, rep=rep, strategy=strategy, **counts, tokens=0, cost_usd=0)


def ratio(n, d):
    return round(n / d, 4) if d else None


def main():
    out = Path("results")
    out.mkdir(exist_ok=True)
    rows = [
        run(s, r, name) for name in STRATEGIES for s in HELD for r in range(REPEATS)
    ]
    with (out / "raw.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    totals = []
    per_seed = {}
    for name in STRATEGIES:
        sample = [r for r in rows if r["strategy"] == name]
        t = {
            k: sum(x[k] for x in sample)
            for k in ("tp", "missed", "rework", "review", "deferred")
        }
        per_seed[name] = [
            sum(r["missed"] for r in sample if r["seed"] == seed) for seed in HELD
        ]
        totals.append(
            dict(
                strategy=name,
                **t,
                precision=ratio(t["tp"], t["tp"] + t["rework"]),
                recall=ratio(t["tp"], t["tp"] + t["missed"] + t["deferred"]),
            )
        )
    lines = [
        "# Held-out replay results",
        "",
        "Deterministic synthetic simulator. Five repeats of 200 scenarios with 24 items each. Zero hosted tokens and zero model cost.",
        "",
        "|Strategy|Missed|Extra rework|Review|Affected deferred|Precision|Conservative recall|Misses minus S4, 95% paired interval|",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for t in totals:
        name = t["strategy"]
        differences = [x - y for x, y in zip(per_seed[name], per_seed["S4"])]
        rng = Random(841)
        samples = sorted(
            sum(rng.choices(differences, k=len(HELD))) for _ in range(2000)
        )
        values = [
            t[k]
            for k in (
                "strategy",
                "missed",
                "rework",
                "review",
                "deferred",
                "precision",
                "recall",
            )
        ]
        lines.append(
            "|"
            + "|".join(str(x) for x in values)
            + f"|[{samples[49]}, {samples[1949]}]|"
        )
    (out / "table.md").write_text("\n".join(lines) + "\n")
    path = Path("web/public")
    path.mkdir(parents=True, exist_ok=True)
    (path / "scores.json").write_text(json.dumps(totals, indent=2) + "\n")
    bars = []
    for j, t in enumerate(totals):
        y = 65 + j * 45
        bars.append(f'<text x="16" y="{y}">{t["strategy"]}</text>')
        for metric, x in (("missed", 170), ("rework", 480), ("review", 790)):
            scale = max(1, max(row[metric] for row in totals))
            width = t[metric] * 205 / scale
            bars.append(
                f'<rect x="{x}" y="{y - 15}" width="{width:.1f}" height="17" fill="#b197fc"/><text x="{x + width + 8}" y="{y}">{t[metric]}</text>'
            )
    (out / "comparison.svg").write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 380" fill="white" font-family="sans-serif"><rect width="1080" height="380" fill="#10132b"/><text x="16" y="26">Replay</text><text x="170" y="26">Missed</text><text x="480" y="26">Extra rework</text><text x="790" y="26">Reviews</text>'
        + "".join(bars)
        + "</svg>"
    )
    print("\n".join(lines))


if __name__ == "__main__":
    main()

"""Rank under-visited games by their chance of breaking out.

Reads each snapshot in /input and writes a ranked shortlist to /output.
The forecast is deliberately spike-resistant: growth is a Theil-Sen slope
over log daily visits, the current level is a median, and a sudden jump
after a flat history is discounted hard. A platform-drift gate returns an
empty list in weeks where even established games are shrinking.
"""

# Deterministic: same snapshot in, same shortlist out.
import json
import math
import os
import statistics
from pathlib import Path


def median(values):
    return statistics.median(values) if values else 0.0


def robust_slope(daily):
    start = next((i for i, v in enumerate(daily) if v > 0), len(daily) - 1)
    points = [(i, math.log(v + 8)) for i, v in enumerate(daily) if i >= start]
    slopes = []
    for a in range(len(points)):
        for b in range(a + 1, len(points)):
            gap = points[b][0] - points[a][0]
            if gap >= 3:
                slopes.append((points[b][1] - points[a][1]) / gap)
    return median(slopes)


def platform_drift(games):
    ratios = []
    for game in games:
        daily = game["daily_visits"]
        if game["visits"] >= 25000 and len(daily) >= 14:
            recent = median(daily[11:14]) + 5
            earlier = median(daily[4:7]) + 5
            ratios.append(recent / earlier)
    return median(ratios) if len(ratios) >= 20 else None


def forecast_ratio(game):
    daily = game["daily_visits"]
    level = max(1.0, 0.6 * median(daily[-3:]) + 0.4 * median(daily[-5:]))
    slope = max(-0.04, min(0.13, robust_slope(daily)))
    total, current = 0.0, level
    for day in range(30):
        current *= math.exp(slope * (0.98 ** day))
        total += current
    favourite_share = game["favorites"] / max(1, game["visits"])
    staying = (0.5 + 0.7 * min(0.16, favourite_share) / 0.16) * (
        0.65 + 0.5 * min(20.0, game["avg_session_min"]) / 20.0
    )
    if len(daily) >= 14:
        blocks = [median(daily[2:5]), median(daily[5:8]),
                  median(daily[8:11]), median(daily[11:14])]
        rising = sum(1 for i in range(3) if blocks[i + 1] > blocks[i] * 1.08)
        staying *= 1 + 0.08 * rising
        jump = (median(daily[12:14]) + 5) / (median(daily[4:11]) + 5)
        if jump > 3.0 and game["days_since_release"] > 7:
            staying *= 0.25
        if daily[13] < 0.55 * max(daily[11:14]):
            staying *= 0.7
    need = max(1, 100000 - game["visits"])
    return total * staying / need


def rank(games):
    drift = platform_drift(games)
    if drift is not None and drift < 0.896:
        return []
    scored = [
        (forecast_ratio(game), game["id"])
        for game in games
        if game["visits"] < 25000
    ]
    scored.sort(reverse=True)
    return [game_id for ratio, game_id in scored if ratio >= 0.95][:10]


def main():
    in_dir = Path(os.environ.get("MAKEFUN_INPUT_DIR", "/input"))
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    for path in sorted(in_dir.glob("*.in")):
        snapshot = json.loads(path.read_text(encoding="utf-8-sig"))
        answer = {"ranked": rank(snapshot["games"])}
        (out_dir / (path.stem + ".out")).write_text(
            json.dumps(answer), encoding="utf-8"
        )


if __name__ == "__main__":
    main()

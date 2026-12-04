# Undervisited Radar Forecaster

Reads each game snapshot from `/input`, forecasts which under-visited
games can pass 100,000 visits within 30 days, and writes a ranked
shortlist to `/output`. Growth is measured with a spike-resistant
Theil-Sen slope, current level with medians, and staying power from
favourite share and session length. When established games across the
platform are shrinking, it returns an empty list.

![Competition](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4.svg)
![Rank](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/muhammadaldy198/undervisited-radar-forecaster/rank.svg)
![Reward](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/muhammadaldy198/undervisited-radar-forecaster/reward.svg)

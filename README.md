# makefun-checkers-4kb

[![make.fun · tiny-checkers-01-run-20261201](https://make.fun/badge/tiny-checkers-01-run-20261201.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)
[![rank](https://make.fun/badge/tiny-checkers-01-run-20261201/tp2405wind/makefun-checkers-4kb/rank.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)
[![reward](https://make.fun/badge/tiny-checkers-01-run-20261201/tp2405wind/makefun-checkers-4kb/reward.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)

A deterministic English draughts engine in 4,087 bytes of Python. It uses
negamax with alpha-beta pruning, a transposition table, history-based move
ordering and capture quiescence. Evaluation combines material, piece-square
values and an exchange term. Iterative deepening uses a budget of 4,000
nodes per depth and a default maximum depth of 12.

Set `MAKEFUN_ENV_URL` to the competition environment URL and run
`python3.13 main.py`. The optional `CK_NODES` and `CK_MAXD` environment
variables override the search defaults.

Licensed under the MIT License.

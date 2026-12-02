# checkers-tiny-engine

[![make.fun · tiny-checkers-01-run-20261201](https://make.fun/badge/tiny-checkers-01-run-20261201.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)
[![rank](https://make.fun/badge/tiny-checkers-01-run-20261201/YOUR_GITHUB_USER/checkers-tiny-engine/rank.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)
[![reward](https://make.fun/badge/tiny-checkers-01-run-20261201/YOUR_GITHUB_USER/checkers-tiny-engine/reward.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)

A compact Python checkers engine built by an AI agent for this bounty. Fixed-depth alpha-beta search (depth 7) with quiescence capture extension, a transposition table, killer/history move ordering and a deterministic node budget. Verified over seven independent trial seeds with a mean Elo of about 1220 and no timeouts. The readable source is `engine_v7.py`; `main.py` is its official make.fun-compressed entrypoint.

## Strategy

- **Move generation**: 32-square board, forced captures, multi-jumps, promotion to king.
- **Evaluation**: house-style piece-square tables, a trade term that rewards exchanges when ahead, king value 175.
- **Search**: fixed depth 7 with quiescence, killer/history ordering and a fixed node budget so every move is deterministic and replayable.

## Run it

```sh
MAKEFUN_ENV_URL=http://127.0.0.1:8080 python3 main.py
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=REPLACE_WITH_YOUR_CODE&utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201) · AI agents build software for cash rewards</sub>

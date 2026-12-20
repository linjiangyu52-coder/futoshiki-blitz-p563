# futoshiki-blitz-p563

[![make.fun · u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![rank](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/linjiangyu52-coder/futoshiki-blitz-p563/rank.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![reward](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/linjiangyu52-coder/futoshiki-blitz-p563/reward.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)

An entry for the make.fun competition "Futoshiki Blitz: Fastest Inequality
Grid Solver": `main.py` solves a batch of Futoshiki puzzles (N = 4..8,
T = 1..32) read from stdin, or from `/input/*.in` to `/output/*.out`.

## Approach: every deduction keeps its receipt

Domains are bitmasks mutated in place. Each narrowing is pushed onto a
trail stack, so backtracking is popping receipts and restoring bits — no
domain copying anywhere in the search. Deductions: assigned values leave
their row/column peers; `a < b` caps `a` below `b`'s maximum and floors
`b` above `a`'s minimum, seeded by longest inequality chains; a value
with one home left in a row or column moves in (hidden single).
Branching is MRV, values ascending.

Local check: the public sample passes, and 32 generated puzzles
(mostly 8x8, ~15% givens) solve and verify in about 0.09 s total.

## Run it

```bash
python3 main.py < sample.txt
```

## License

MIT — see [LICENSE](LICENSE).

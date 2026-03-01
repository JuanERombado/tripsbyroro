# Roamy Solver

Config-first hypothesis solver for the `Trips by Roamy` frontier.

## What it does

- loads the March 1 workspace inputs from `memory-bank/`
- normalizes and resolves location names to cached coordinates
- generates ranked `Stage1 -> Stage2 -> Stage1` triplets using great-circle math
- applies optional Stage 1 pair constraints
- searches candidate 40-row assemblies in `path`, `cycle`, or `unordered_set` mode
- scores decode projections for English-likeness
- writes reproducible artifacts to `outputs/`

## Commands

```bash
python -m roamy_solver.main generate --config configs/roamy/default.json
python -m roamy_solver.main solve --config configs/roamy/default.json
python -m roamy_solver.main report --config configs/roamy/default.json
```

## Important defaults

- geometry uses cross-track plus segment-bounds checks
- midpoint closeness is a ranking signal, not a hard rule
- pair constraints are soft by default
- grouped solving order defaults to `car -> horse -> plane`
- default Stage 1 universe is `stage1-delfinadap-51.tsv`
- all runs are offline and use cached coordinates only

## Key artifacts

- `outputs/run_manifest.json`
- `outputs/triplets_all.jsonl`
- `outputs/triplets_pruned.jsonl`
- `outputs/triplets_summary.tsv`
- `outputs/graph_summary.json`
- `outputs/top_candidates.json`
- `outputs/top_candidates.md`

## Current limitation

`data/solver/stage1_symbol_map.tsv` is generated as a blank scaffold unless you manually populate symbols. The solver still runs, but decode streams will stay underspecified until that mapping is improved.

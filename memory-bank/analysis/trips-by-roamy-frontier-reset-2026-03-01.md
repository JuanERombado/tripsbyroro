# Trips by Roamy Frontier Reset (2026-03-01)

This is the cleaned March 1 frontier note for the active endgame branch.

## What is known

### Known handoff instruction from Trips by Boat

```text
IN JIMMYS VAULT FIRST PART STICKS ROAMY RESULTS IN BETWEEN STAGE ONE ANSWER PAIRS LAST PART HE SHOWED AT START
```

That sentence is stable across community pulls. The unresolved part is the operator, not the sentence itself.

### Official constraints from the live hints

From `HINT #17`:

- Roamy is not a new puzzle.
- It is an organizer.
- It uses groups of three blanks.
- No new information is required.

From `HINT #18`:

- Car, Horse, and Plane should be separated.
- They were grouped in that order for a reason.

From `HINT #19`:

- no additional official rule was added

## Current best working model

Treat Roamy as a 40-row assembly page using prior data only.

Best current data families:

1. Stage 1 locations / Stage 1 answer pairs
2. Trips-by-Boat handoff output
3. Beast Travel non-boat locations
4. Roamy example geometry as a ranking aid

## What the workspace currently believes

### High confidence

- the final solve still runs through Roamy
- all 40 Roamy rows matter
- the older February docs overstated geometry as if it might fully determine the rows
- that was too strong; geometry helps rank candidates, but does not close the whole structure by itself

### Medium confidence

- many Roamy rows are some form of triplet using:
  - Stage 1 endpoint
  - Roamy / Beast Travel location
  - Stage 1 endpoint
- the Car / Horse / Plane grouping order is likely part of how the valid candidate space is reduced

### Low confidence / unresolved

- whether one global row schema fits all 40 without exceptions
- whether the seeded rows in the community doc are fixed truths or mixed examples
- the exact meaning of `ROAMY RESULTS`
- the exact reuse rules for Stage 1 pairs
- how `FIRST PART` and `LAST PART` are derived

## Active blockers

1. **Roamy triple schema**
   - We still do not have a proved rule that deterministically generates all 40 triples.

2. **Stage 1 pair model**
   - The current pair table is not sufficient to prove a full 40-row solve by itself.

3. **Geometry is not enough**
   - It explains example behavior and some high-ranking candidates.
   - It does not uniquely solve every row.

4. **Instruction assembly still ambiguous**
   - `FIRST PART`
   - `ROAMY RESULTS`
   - `IN BETWEEN STAGE ONE ANSWER PAIRS`
   - `LAST PART HE SHOWED AT START`
   all still need exact operational definitions.

## Current disciplined solve strategy

Do not brute-force unrestricted permutations.

Instead:

1. split candidate work by `Car`, then `Horse`, then `Plane`
2. treat Roamy as consuming already-known inputs only
3. use geometry as a ranking filter, not as the only rule
4. keep one canonical working set of Stage 1 pairs
5. test small operator families against the known instruction
6. only promote a final theory if it explains all 40 rows and the instruction together

## Best local artifacts for the next attack

- `memory-bank/raw/pdf_2026-03-01_latest/page-158.txt`
- `memory-bank/raw/pdf_2026-03-01_latest/page-159.txt`
- `memory-bank/raw/pdf_2026-03-01_latest/page-160.txt`
- `memory-bank/raw/pdf_2026-03-01_latest/page-161.txt`
- `memory-bank/raw/pdf_2026-03-01_latest/page-162.txt`
- `memory-bank/raw/trips-by-roamy-live-current-latest.html`
- `memory-bank/parsed/stage1-delfinadap-51.tsv`
- `memory-bank/parsed/stage2-delfinadap-locations.tsv`
- `memory-bank/analysis/stage1-answer-pairs.tsv`
- `memory-bank/analysis/roamy-40-geometry-candidates.tsv`
- `memory-bank/analysis/frontier-m1-roamy-operator-sweep.tsv`

## Practical next moves

1. Rebuild the active dashboards so they reference the March 1 source set.
2. Freeze a single active Stage 1 pair inventory.
3. Re-score Roamy by grouped mode order: Car -> Horse -> Plane.
4. Test whether grouped solving collapses the candidate space enough to define `ROAMY RESULTS`.
5. Then return to the Boat instruction and test insertion operators again with the smaller candidate family.

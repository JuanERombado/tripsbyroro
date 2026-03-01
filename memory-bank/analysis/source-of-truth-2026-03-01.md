# Source of Truth Refresh (2026-03-01)

This document replaces the older February snapshot summaries as the active baseline for the workspace.

## Canonical source inputs

### 1. Latest community PDF export

- Source file: `C:\Users\jromb\Downloads\The Mr. Beast Files.pdf`
- Local extraction output: `memory-bank/raw/pdf_2026-03-01_latest/`
- Extracted page count: `332`

### 2. Current live official hints page

- Snapshot: `memory-bank/raw/mrbeast-salesforce-live-current-latest.html`

Relevant exact hint text:

#### HINT #17

- `Trips by Roamy isn't a puzzle.`
- `It's a tool to organize your thoughts.`
- `It has groups of three blanks that you must fill in with information you've already gathered.`
- `No new information is required.`
- `The entries follow a very specific pattern, which we've reinforced today.`
- `You won't need to use the first part of it again, or the middle, but the last part shows up one more time in the list.`

#### HINT #18

- `Trips by Car, Trips by Horse, and Trips by Plane require different puzzle-solving skills.`
- `We separated them into those groups for a reason, and put those groups in that order for a reason.`
- `You can do that too.`
- `Try doing one set at a time and you'll narrow down your options.`
- `Then you might see something you haven't seen yet.`

#### HINT #19

- `We see lots of itineraries being followed.`
- `We don't want to interfere with you getting to your destination.`
- `So no hints today.`

### 3. Current live Roamy page

- Snapshot: `memory-bank/raw/trips-by-roamy-live-current-latest.html`

Core page text:

```text
Each path along your new vacation
Employs three points of embarkation
And since the challenge is quite ample
We've given you a new example
Should all your hopes of cash unravel
Complete these trips on Beast dot Travel
Putting in some heavyweight work'll
Get what you need for each...
```

Example assets visible in the live page:

- `HB.png`
- `FIRSTLETTERS.png`
- `Grid.png`

## What the March 1 PDF adds to Roamy

### Page 158

Community read of the Roamy example:

- `Crossword.inputs.cartoon = Manistee, Michigan`
- line between crossword solution `Eyjafjallajokull` and HaileyBaylee solution `DeKalb, Illinois`
- passes roughly within `10 km` near `Manistee, Michigan`

Working use:

- geometry is part of the example
- but the official hints still frame Roamy as an organizer, not a standalone new puzzle

### Pages 159-161

Community-recorded seeded / example triplets visible in the Roamy section:

- `1. Tijuana, Beatty, Yellowknife`
- `2. Yellowknife, L'Ascension, Montreal`
- `7. Copenhagen, Genoa, Kandi`
- `14. Thane, Mayotte, Maputo`
- `17. Lower Hutt, Christchurch, Ile de la Possession`
- `20. Doha, Sokode, Divo`
- `23. Accra, Nova Russas, Lima`
- `30. Nome, Edmonton, Toad Suck?`
- `35. Casablanca, Marrakesh, Ascension Island`
- `37. Buffalo, Charlotte, Tampa`

### Page 162

Community grouping note:

- `Large: STAGE ONE`
- `Medium: ROAMY RESULTS`

Community "potential triplets" list includes:

- `Copenhagen, Visby, Tallinn`
- `Ejfkl, Montreal, Buffalo`
- `Montreal, Marquette, Yellowstone`
- `NAZARE, MARRAKESH, DIVO`
- `ACCRA, CASTELO BRANCO, EJFKL`
- `KUPANG, TACURONG, SEOUL`
- `QUITO, MANAUS, ASCENSION ISLAND`
- `BUFFALO, CHARLOTTE, TAMPA`
- `New Orleans, Ambanja, Armavir`
- `Cairo, Ambanja, Heard Island`
- `MAPUTO, MOSUL, ARMAVIR`

## Active interpretation after refresh

Use this as the current repo baseline:

1. `Trips by Boat` already produced the important handoff instruction.
2. `Trips by Roamy` is an assembly / organizer layer using already gathered information.
3. Official hints say no new data is required for Roamy.
4. Official hints also say Car, Horse, and Plane should be treated separately and in that order.
5. The Roamy example reinforces a three-point relation, and geometry is a useful ranking signal.
6. Geometry alone is still not strong enough to prove all 40 rows.

## What is no longer the active baseline

The older February snapshot notes are now historical only:

- `memory-bank/analysis/archive/2026-02/latest-pdf-roamy-review-2026-02-25.md`
- `memory-bank/analysis/archive/2026-02/latest-pdf-roamy-review-2026-02-26.md`
- `memory-bank/analysis/archive/2026-02/roamy-frontier-pass-2026-02-26.md`

They should be read only as prior state, not as the current canonical summary.

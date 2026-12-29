# Simulation notes

The scripts in `sim/` play the game with simple bots that look one turn ahead.
They are good for comparing rules against each other. They are not a
prediction of how real games will go: people block harder and think longer.

Unless noted, numbers are median turns per player.

## Rotation rule (three players, race to center only)

| Rule | Turns | Walled off at turn start | Setback per round |
|---|---|---|---|
| Choose 1 or 2 clicks | 5.7 | 63% | +0.5 turns |
| Standard die, 1 to 6 | 4.4 | 81% | +1.3 turns |
| Die marked 1, 1, 2, 2, 3, 3 | 5.7 | 75% | +0.9 turns |

Script: `orbit4.py`.

## Chamber layouts (model A)

34 layouts were compared at four players. The pick was chambers 4, 6, 6, 12
with gaps 1, 2, 2, 3.

| Mode | 2 players | 3 players | 4 players |
|---|---|---|---|
| Courier | 8 | 14 | 13 |
| Heist, thief | 10 | 13 | 12 |
| Heist, center | 10 | 15 | 24 |

- Fewer gaps (1, 1, 2, 2) ran 22 to 30 turns each and sometimes stalled.
- More gaps (2, 2, 3, 4) ran 8 to 10 turns and blocking barely mattered.
- Four chambers in every band made every outer chamber a home, and Heist fell
  into bump loops.

Script: `lay.py` (`python3 lay.py 1` for the sweep, `python3 lay.py 2 '<json>'`
for the detailed rerun).

## Slot model (model B), four players, gaps 1, 2, 2, 3

| Rule | Courier | Heist, thief |
|---|---|---|
| Wall die, then one step | 13 | 20 |
| Wall die and a separate move die | 13 | 12 |
| One die split between walls and steps | 24 | 26 |

Only ten games per cell, so trust the ranking more than the numbers. Pawns were
allowed to share a slot in this run; the one-pawn-per-slot rule is untested.

Script: `slot.py`.

## Earlier scripts

| Script | What it tested |
|---|---|
| `orbit_sim.py` | Rotating floors with walled chambers (rejected) |
| `orbit2.py`, `orbit3.py` | First fixed-floor versions and gap counts |
| `orbit5.py` | First full games with the trip home and bumping |

`orbit3.py`, `orbit4.py` and `orbit5.py` import `orbit2_lib.py`. All scripts
need Python 3 with NumPy.

# orbit

A 3D-printable board game for two to four players. Four rotating walls with gaps
surround a relic in the center. Turn the walls to open a path for yourself and
close it on everyone else, grab a relic ring, and carry it home.

**Status: design stage.** The rules and dimensions here are drafts. Nothing has
been modeled or test-printed yet.

## What's here

| Path | Contents |
|---|---|
| `docs/rules.md` | Current rules draft, both modes, house rules |
| `docs/parts.md` | Parts, draft dimensions, colors, lettering, print approach |
| `docs/decisions.md` | What is settled, what is proposed, what is open |
| `docs/simulation.md` | What the bot simulations found, with caveats |
| `sim/` | The Python simulation scripts behind those numbers |
| `art/` | Drawings |

## The idea in one minute

- The floor is fixed. Four thin circular walls sit in grooves and turn in twelve
  clicks each. Each wall has one to three gaps.
- On your turn you roll, turn walls by exactly what you rolled, then move.
- Reach the center to take a relic ring. It slips over the top of your pawn.
- Get back to your own home on the rim to win.
- **Courier** mode is a race. **Heist** mode has one relic and lets rivals bump
  the carrier.
- A hinged, sliding house-rules card records which variants are in play.

## Next steps

1. Lock the movement model (see `docs/decisions.md`).
2. Print a test coupon: one wall arc in its groove with click valleys, one
   slider row with lettering, one hinge.
3. Model the parts.

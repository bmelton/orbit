# orbit: project brief

Orbit is a 3D-printable board game for two to four players, designed by Barry
Melton. This file is the handoff for any Claude session working on it. It also
works as the instructions for a Claude Project.

## Read these first

1. `docs/decisions.md`: what is settled, proposed and open. Do not reopen
   settled items unless asked.
2. `docs/rules.md`: the current rules draft.
3. `docs/parts.md`: parts, draft dimensions, colors, lettering, print approach.
4. `docs/simulation.md`: what the bot simulations found, and their limits.

## Where things stand

- Design stage. Nothing has been modeled in CAD or test-printed.
- One decision is waiting on Barry: movement model B (twelve slots per band,
  two dice, one pawn per slot) versus model A (chambers, one die). Ask before
  assuming either.
- Suggested next step after that: a test coupon with one wall arc in its groove
  with click valleys, one slider row with lettering, and one hinge.
- Unchecked: whether "Orbit" is already a board game name.

## How Barry likes to work on this

- Talk a design through before building. Do not start modeling until he says
  to.
- Make a recommendation and give the reason. When he asks you to pick, pick.
- Say plainly when something is a guess, untested, or only simulated.
- When a rule change is proposed, simulate it before giving an opinion, and
  report the caveats with the numbers.

## Constraints that are easy to forget

- Nothing larger than 250 mm. The largest rotating wall stays at or under
  174 mm so it prints whole on a small bed.
- It has to print on an AMS-style printer. Color changes happen by layer
  height only: no same-layer color mixing.
- Lettering is Bead (Printago, SIL OFL 1.1), cut-in version, all lowercase,
  American spelling.
- Text on printed parts must be short: single words or symbols, not sentences.
- Card defaults are always the left-hand option.
- Colors: black board, orange walls, off-white rings and post; orange cards
  with off-white letters and black sliders; pawns in pink, violet, teal, lime.

## Repository conventions

- No Claude attribution on commits or pull requests: no co-author line, no
  "Generated with Claude Code", no session link. `.claude/settings.json` and
  the guard hook enforce this.
- Simulation scripts live in `sim/` and need Python 3 with NumPy. When a new
  simulation changes a conclusion, update `docs/simulation.md` and
  `docs/decisions.md` in the same change.
- License: MIT.

# Rules (draft)

Two to four players. About 20 to 35 minutes with four, depending on the
movement model and mode. Those times come from bot simulations, not playtests.

## Goal

Take a relic ring from the center and carry it back to your own home.

## The board

- A fixed base with a center space and four bands around it.
- Four rotating walls, one between each pair of neighbors: center and band 1,
  band 1 and 2, band 2 and 3, band 3 and 4.
- Each wall has twelve click positions. From the center out, the walls have
  1, 2, 2 and 3 gaps.
- Each player has a home on the outer band, marked with a clip-on marker in
  their pawn color. Homes are evenly spaced.
- The center holds one pawn.

## A turn

There are two candidate movement models. See `decisions.md` for which is
preferred and why.

### Model A: chambers, one die

Fixed spokes divide the bands into 4, 6, 6 and 12 chambers from the center out.
A chamber is one space; where a pawn stands inside it does not matter.

1. Roll the die (faces 1, 2, 3, 1, 2, 3).
2. Turn walls by exactly that many clicks in total. You may split the clicks
   across walls. Each wall turns in one direction only during a turn.
3. Step one chamber inward or outward through a gap that sits on your chamber,
   or pass.

### Model B: slots, two dice (proposed)

Every band has twelve slots, one per click. Four fixed spokes per band block
sideways travel. Home is a single slot.

1. Roll both dice: a wall die and a move die (each 1, 2, 3, 1, 2, 3).
2. Turn walls by exactly the wall die, split across walls, one direction per
   wall.
3. Move up to the move die. Each step is one slot sideways, or through a gap at
   your exact slot.
4. One pawn per slot. You cannot stop on or pass through an occupied slot,
   except to bump (untested rule).

## The center

- Step into the center to take a ring. Leaving is a later step.
- If the center is occupied when you step in, the occupant is bumped home.
  This applies in both modes.
- In Courier, a pawn bumped out of the center goes home without its ring, and
  the ring returns to the post.

## Modes

### Courier

Each player fetches one ring and carries it home. The only bump is the center
bump above.

### Heist

One ring is in play. Stepping onto the carrier's space bumps them. What happens
next is set on the house-rules card.

## Winning

Step into your own home while carrying a ring. With "2 relics" set, do it twice.

## House rules card

Defaults are on the left.

| Card | Default | Alternative | Meaning |
|---|---|---|---|
| Main | courier | heist | Game mode |
| Main | 1 relic | 2 relics | Relics needed to win |
| Heist | thief | center | Where a bumped relic goes |
| Heist | home | stay | Where a bumped carrier goes |
| Heist | carrier | anyone | Who can be bumped |
| Heist | safe | open | Whether rivals may enter your home |

Notes:

- "center" at four players roughly doubles game length in simulation.
- A center bump always sends the occupant home, whatever the "stay" row says.

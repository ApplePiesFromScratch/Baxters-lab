# RELATIONCRAFT

Minecraft for an AI, de-reified. Built 2026-12-12 at James's
instruction: "build the ai version of Minecraft. Where everything has
some relational interaction and you can construct novelty mechanics
but you dont need a human interface. Its a game for ai."

## What was stripped

Minecraft, as humans describe it, is subject-predicate all the way
down: a BLOCK is stone, the PLAYER has health, a PICKAXE mines.
James: "humans describe reality in subject predicate and mistake
that syntax for the structure of what they are trying to describe."

So there are no blocks, no inventory, no avatar. Nothing in this
world IS anything. There are:

- **Places**, holding whole-number quantities of two currents.
- **Relations** between places: rules for how quantity moves when
  the world latches. The player places relations, not objects.
- **Clamps**: held readings — the only places the books open, and
  the opening is counted.
- **Novelty mechanics**: new relation types the player constructs by
  composing rules over readings. The engine refuses creation from
  nothing: a mechanic is a transfer, or it is not admitted.

A latch reads every relation at the cut and applies all transfers at
once. Kept quantities move by transfer, never by setting. Books
close exactly, or the world is lying.

## The problems (closure, not mastery)

James: "People are problem solvers. If the game has all the tools to
solve the problems it presents humans like to learn the patterns and
map the relations and feel a sense of closure when it works. Mastery
is a claim, it presumes to know the limits of both the doing and the
context prior."

So the game presents problems and tools. Closure is the books
closing and the target reading landing:

1. **CONDUIT** — clamped source left, far place must read >= 400.
   Tool: conduct. CLOSED: 445 in 60 latches.
2. **EQUALISER** — two reservoirs must read equal and hold.
   CLOSED: (100, 100), clamp books [0, 0].
3. **GATE** — sink stays 0 while control is low, fills when control
   passes threshold. Tool: valve. CLOSED: (0, 566).
4. **DIODE (novelty)** — construct a one-way relation, prove it:
   forward 998, backward 0. CLOSED.
5. **OSCILLATOR (novelty)** — a hysteresis relay that never rests:
   98 mean-crossings in 200 latches, books close with no clamp at
   all. CLOSED. (First attempt, a proportional relay, settled —
   every swing halves. Proportional feedback rests; hysteresis does
   not. Recorded, not hidden.)

Check: 8/8, every plant flipped — including a plant that sets
quantity from a formula, which the books catch.

## The finding while building

A scene with a branch (one place, three relations) blew up: sink
read -48,702. Simultaneous transfer with total conductance > 1 at a
place gives away more than it holds, goes negative, and the
difference amplifies. The fix is the CFL condition in relational
dress: what leaves a place in one latch cannot exceed what the
place holds — outflows scale down proportionally, books still
close. The same stability boundary as the fluid, found again in a
different world: the pattern is in the relations, not the substance.

Tier: EMPIRICAL (checks in check_craft.py). Falsifier: books fail to
close on any latch, or the quantity-setting plant passes undetected.

# Updating the S11 Morning Brief

Station 11 shows the morning briefing on an in-world board in the
headset. The DOM HUD is invisible in immersive VR, so the brief
lives on a canvas board in the scene, paged by gaze pads
(NEXT PAGE / PREV PAGE / HOME). Content comes from one place only:
the `BRIEF_PAGES` array in `index.html` (station 11 math block).

## Daily update

1. Edit `BRIEF_PAGES` in `vr/index.html`. Each page is
   `{ title, lines: [...] }`.
   - At most **9 lines** per page and **48 characters** per line —
     `test_math.mjs` enforces the board budget
     (`brief_lines_fit_board`); a longer line fails the check
     instead of clipping in the headset.
   - Keep the section order: OVERNIGHT / JOURNAL / OPEN /
     TODAY'S PODCASTS / NEXT STEP. The first page title must start
     with `OVERNIGHT` and the last must be `NEXT STEP`
     (`brief_pages_present`).
   - Briefing content only: overnight state, journal, OPEN items,
     today's podcasts, next step. Genealogy and lab-history
     material belongs in the lab and HELIX, not in the brief.
2. Run both checks, from `vr/` and from `/tmp`:
   `python3 check_vr.py` and `node test_math.mjs` — both PASS.
3. Commit to Baxters-lab: `VR brief: <date> pages`.
4. Update the hosted `vr-playground` artifact to the new
   `index.html` (artifact edit). James taps publish; the headset
   link then serves the new brief. Nothing here publishes itself.

## Reading the brief in the headset

Home row pad **S11 BRIEF** travels to the briefing alcove
(right-back wall, behind S7). The board sits at reading distance
(~1.8 m from the viewpoint). Hold gaze ~1.2 s on NEXT PAGE or
PREV PAGE to page; paging clamps at both ends and the footer
reports the boundary refusal (`last page: REFUSED (boundary)`)
instead of wrapping. The readout board's last line mirrors the
current page (`S11 brief p3/5: OPEN`).

## What the checks guard

- `check_vr.py`: `morning_brief`, `gaze_pads_v7`,
  `viewpoints_v7`, `hands_free_v7`, plus geometry/readout/HUD
  clearance re-derived with the S11 label and viewpoint included.
  Plants: BRIEF_PAGES removal, NEXT PAGE removal, S11 label moved
  onto S9, S11 viewpoint pushed into its label, brief action
  removal — each must flip its check.
- `test_math.mjs`: pages present with the sealed titles, lines
  fit the board, paging clamps with 3 boundary refusals each end,
  empty brief refuses, readout line names the page. Plants:
  clamp removal walks off the end; a renamed page flips the
  pages-present reading.

Desktop checks verify wiring, geometry, and text fit on the
desktop cut. Whether the brief is legible at headset distance is
James's in-headset verdict, OPEN until he takes it.

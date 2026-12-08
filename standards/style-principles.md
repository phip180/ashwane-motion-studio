# Style principles (the quality bar)
Distilled from a frame-by-frame study of several professional launch films and motion reels. Techniques only. Read before any style frame; check every render against it before showing the person.

## Eight principles
1. **One idea per frame.** One headline, one number, or one object. Never a text column + small picture + HUD + highlight at once.
2. **Strict palette per piece.** 2 neutrals + 1 accent, held for the whole film; full-bleed accent floods only as punctuation.
3. **Scale.** Hero type fills 40–90 % of the frame width; numbers stand alone and huge. Small text is rare and quiet.
4. **Composition on purpose.** Centred or on one consistent margin; generous, balanced negative space — never an empty half next to a cramped edge.
5. **Type pairing used deliberately.** Bold grotesk + italic serif, or one serif — same roles every time; accent/highlighter on at most one word.
6. **Screens are designed, not dumped.** Either rebuild UI as clean cards, or show screenshots large with depth, glow, perspective and camera moves. Never small, flat, mismatched thumbnails.
7. **Motion has continuity.** Camera moves through a space, cards fly in depth, letters blur in; motion blur on fast moves; calm holds between.
8. **Polish details.** Faint HUD, consistent radius/shadows, nothing touching the frame edge, no half-animated states visible (counters at 0, empty frames).

## How an energetic reel moves
Measured with `tools/motion-audit.py` (neighbouring frames at 30 fps, 256-px grey copy):

| Measure | Professional reel | Typical first attempt | Target |
|---|---|---|---|
| Frames with nothing moving | 2 % | 18 % | ≤ 5 % |
| Longest freeze | 0.13 s | 1.7 s | ≤ 0.3 s |
| Typical share of the picture moving | 6 % | 1 % | ≥ 4 % |
| Full-frame changes per minute | ~94 | ~18 | — |

1. **Scenes turn into each other.** A dot floods the frame, a pill grows into a card, letters shrink into dots. Hard cuts only in a fast word section.
2. **True motion blur.** Several in-between moments averaged into each frame. Here: render at 240 fps and average every 4 frames, 60 % shutter (`tools/render.sh blur`, or `blur: 4` in a reel). HyperFrames' built-in blur finds nothing to blur in function-driven scenes.
3. **Letters move one by one** from behind an invisible edge, slightly tilted, 0.02–0.03 s apart.
4. **Overlap.** The next thing starts before the last one ends.
5. **Weight.** Squash, stretch, overshoot, contact shadow. One object's hit causes the next movement.
6. **Contrast.** One small object, then a wall of colour. Fast, then a short silence before the hit.

Calm films (explainers, whiteboards) fail the movement targets by design: note the exception in `LOG.md` instead of adding motion for its own sake.

## Common faults in early drafts
Too many ideas per 30 s; palette jumps between scenes; text crammed at the left edge with dead space in the middle; small unreadable dashboard screenshots; mixed type treatments with highlighter boxes; visible defects (a stat counter showing "0", empty frames, a faded, cut-off end card). The fix list is the eight principles above.

#!/usr/bin/env python3
"""Write scene times, music and sound-effect tags into index.html. Run after every change of beats, takes or sounds.
Times are film seconds; b(n) is beat n. Only give a sound to something the viewer sees. Volumes are relative to the music (0.62)."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path.home() / "motion-studio/tools")); import reel_tags
film = reel_tags.Film(pathlib.Path(__file__).resolve().parents[1]); b, add = film.beat, film.add
# add(time, "click|drop|pop|slam|swish|swoosh|tick|whip", volume, "what is seen")
# recorded app takes: for t in film.clicks("t1-name", b(4)): add(t, "click", 4.0, "click")
add(b(1), "pop", 2.4, "dot lands"); add(b(1) + .02, "swish", 1.6, "letters thrown up"); add(b(2), "pop", 2.6, "dot lands as full stop"); add(b(3), "swish", 2.0, "dot leaps")
add(b(4), "slam", 2.2, "dot slams, colour floods out"); add(b(4) + .02, "swoosh", .8, "flood"); add(b(5), "pop", 2.4, "dot lands as full stop"); add(b(7), "swish", 1.8, "dot leaps, letters drop")
add(b(8), "slam", 2.4, "dot hits, wall snaps up"); add(b(9), "pop", 2.4, "dot lands as full stop"); add(b(10.6), "swish", 1.8, "dot leaps"); add(b(11.5), "whip", 1.8, "dot floods the frame")
w = b(12)
add(w + .02, "slam", 2.6, "word 1"); add(w + b(.5), "pop", 2.0, "letters stand down"); add(w + b(1) - .03, "whip", 2.0, "strips slide"); add(w + b(1) + .05, "slam", 2.2, "word 2"); add(w + b(1.5), "swish", 1.8, "strips jolt")
add(w + b(2) + .02, "slam", 2.8, "word 3"); add(w + b(2.5), "pop", 2.0, "letters kick"); add(w + b(3) - .03, "swish", 2.2, "cascade"); add(w + b(3.42), "swoosh", .9, "letters swallowed by the dot")
e = b(16)
add(e, "slam", 2.4, "dot hits, line thrown up"); add(e + b(1), "pop", 2.0, "dot touches the line"); add(e + b(1) + .02, "swish", 1.6, "second line rises"); add(e + b(2), "slam", 2.4, "final full stop"); add(e + b(2) + .3, "pop", 1.4, "small bounce"); add(e + b(4), "pop", 1.5, "small skip")
film.write()

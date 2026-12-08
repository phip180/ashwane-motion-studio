# Sound standard
Owner: Miftahul (`motion-video-director`, `reference/local-sound-workflow.md`). Summary:
- Every meaningful visible action gets a deliberate sound or a documented silence; no music unless the brief asks.
- Order of sources: approved library (Brag `assets/music`, `assets/sfx`; the person's licensed packs) → MVD procedural SFX (local, free) → paid generation (ElevenLabs) only with approval per request.
- `tools/render.sh final` normalises the whole mix to −14 LUFS / ≤ −1 dBTP automatically; set relative levels (music ~0.5 under voice) in the composition, not absolute loudness.
- Mix: dialogue first; music ducked under voice; SFX transients on the visual frame; trim tails. Targets: −14 LUFS integrated for social, true peak ≤ −1 dBTP; verify with `hyperframes audio` (loudness, onsets) or `ffmpeg -i mix.wav -af ebur128=peak=true -f null -` (integrated LUFS + true peak).
- Record source, licence and processing of every sound in `LOG.md`.
- No AI audio models are installed or needed (PANNs/CLAP/CoNeTTE stay optional and uninstalled).

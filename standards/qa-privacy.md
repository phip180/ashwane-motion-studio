# Final QA & privacy checklist (copy into LOG.md with ✓/✗ and how each was verified)

**Privacy & truth (blocking)**
- [ ] Final watched with `/watch` (pacing, hook, story) and compared with the reference report; findings in `LOG.md`.
- [ ] Every asset traced to an asset manifest; manifest Exclusions respected.
- [ ] No passwords, keys, tokens, `.env` values, capability URLs, admin/tenant URLs, emails, phone numbers, customer or student records in any frame (step through stills at every scene change + 1 s).
- [ ] No identifiable children or third-party people without recorded consent.
- [ ] Only assets whose manifest **Cleared** value starts with `yes` (or `draft only` for draft cuts); `yes — hide client branding` means client names, crests and logos are blurred or replaced in every frame.
- [ ] Claims match evidence; prototypes/concepts labelled; unapproved marks shown as proposed.

**Picture**
- [ ] `tools/render.sh check` ok, no unexplained warnings; safe zones clean.
- [ ] Contact sheet reviewed for overlaps, cropping, legibility, flicker.
- [ ] Duration, fps, resolution, codec as briefed (`ffprobe` line in LOG.md).

**Sound**
- [ ] Every cue audible in the actual mix; narration intelligible; loudness/true peak within `standards/sound.md`.

**Delivery**
- [ ] Versioned file in `renders/`; licences listed; production record created and linked.
- [ ] State which checks were measured, which inferred, which were human-reviewed.

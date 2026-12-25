---
name: real-sound
description: Build premium, realistic soundtracks for code-made videos and animations from real licensed recordings - launch films, product and feature videos, UI walkthroughs, logo stings, explainers, trailers and animated shorts made with Remotion, HyperFrames, three.js, GSAP or any renderer. Use this whenever a video or animation needs sound design, SFX, foley, ambience, music, a soundtrack, a score, UI click / whoosh / riser / impact / logo-sting sounds, or a music edit to picture; whenever a synthesized or "random" sounding soundtrack must be replaced with real recordings; or when the user asks to source, license, credit, mix, master, critique or mux audio for a film. It covers cue lists from the picture, sourcing from Freesound / Mixkit / composer libraries with licence checks, a music edit at bar lines, a JSON sound design rendered by a deterministic mixer, measured QA (clicks, masking, harshness, sync, loudness) plus earshot listening, a multi-agent critique, mastering, credits and the mux.
---

# real-sound

Builds a soundtrack you cannot hear, ONLY from real licensed recordings: placed on cue frames by a deterministic mixer, measured, critiqued, fixed, mastered, credited, muxed. Code trims, places, levels, EQs, resamples and stretches music; it never generates a sound.

`<skill>` = this folder. `{{PY}}` = full path of a Python with numpy, scipy, soundfile and earshot (`<earshot repo>/.venv/Scripts/python.exe`, elsewhere `.venv/bin/python`); bare `python` on Windows is often the Store stub. Run scripts with `-I`; `--help` lists flags.

## Workflow

Gate each step. Sub-agents get the brief verbatim plus a prompt from `templates/prompts/` with every `{{NAME}}` filled (list: `references/process.md`).

0. **Cues** `out/cues.json` (`templates/cues.json`; Cinetic: `export-cues.ts`): frames computed from picture code, never typed; stable ids `act:thing:n`.
1. **Brief** `audio/SOUND_BRIEF.md` from its template: every cue has a sound need or "nothing".
2. **Sourcing**, parallel per category (`ui keyboard motion impacts ambience music`, + `foley` for characters): `audio/assets/<cat>/<source>-<id>_<slug>.<ext>`, `manifests/<cat>.json`. Sequential downloads; URLs, credit rules: `references/licences.md`.
```
{{PY}} -I <skill>/scripts/analyze.py <files> --png DIR --out X.json   # --music: tempo, key
{{PY}} -m earshot realness <dir>    # also describe, compare, ab, measure
{{PY}} -m earshot rank "a crisp trackpad click" <dir> --top 5
{{PY}} -m earshot match <file> "a cork pop" --alts "a gunshot"
{{PY}} -m earshot find <long take> "a key press" --top 8   # skip head cut / tail cut
```
   Gate: "real or pro-produced" on the trim used (`--start --end`); "uncertain" needs evidence and a trim re-check in the manifest.
3. **Licence audit**: auditor reads each item's own page, records `licence_seen`, `licence_confirmed` in `audio/assets/manifests/audit.json`; then `audit.py` (step 10; `--fetch` compares bytes) must exit 0.
4. **Music**: one track; dB arc per film bar (`templates/arc.json`):
```
{{PY}} -I <skill>/scripts/arrange.py <track> --film-bpm 120 --arc audio/arc.json --out out/audio-review/music/arrange.json
```
   Paste its `music` block into `audio/design/music.json`. On LOW downbeat confidence choose between the printed grids by first note, section entrances and chord changes; re-run with `--phase N`. Harmony continues across splices, drop downbeat on the hero frame, final chord on the logo, `tail_fade`.
5. **Fragments**, parallel, `audio/design/<cat>.json` (keys: `references/design-format.md`; example: `templates/design_fragment.json`, placeholder files). Verify solo, `D=out/audio-review/ui`:
```
{{PY}} -I <skill>/scripts/mix.py --only ui --dump D/dump   # trims, then exits
{{PY}} -I <skill>/scripts/mix.py --only ui --trace D/adds.json --out D/solo.wav
{{PY}} -I <skill>/scripts/qa.py --only ui --report D/solo_report.json --stems D/solo_stems --trace D/adds.json --out D/qa.json
{{PY}} -m earshot timeline D/solo.wav --cues out/cues.json
```
6. **Integrate** (`audio/sounddesign.json`: includes, buses, master), 7. **QA**, no fail:
```
{{PY}} -I <skill>/scripts/mix.py --trace out/qa/adds.json
{{PY}} -I <skill>/scripts/qa.py --layers --listen --realness --video out/film.mp4
```
8. **Critique**: five parallel read-only critics (`critic_sync edges masking tonal director`), each testing fixes in its own folder:
```
{{PY}} -I <skill>/scripts/variant.py --ops V/ops_v1.json --out V/v1 --render --qa
```
9. **Fix**: ONE fixer merges, tests against the previous `qa.json`, then `variant.py --ops … --apply`. Second round if levels or music edit changed.
10. **Deliver**:
```
{{PY}} -I <skill>/scripts/audit.py --root . --report out/qa/mix_report.json
{{PY}} -I <skill>/scripts/credits.py --design audio/sounddesign.json --audit audio/assets/manifests/audit.json
node <skill>/scripts/mux.mjs --video out/film.mp4 --audio out/audio/soundtrack.wav --out out/film_sound.mp4
{{PY}} -m earshot timeline out/film_sound.mp4 --cues out/qa/cues_sounded.json
```
   Both Python scripts exit 0; MP4 vs WAV lag 0. Paste `out/CREDITS_description.txt` into the video description (required for CC BY).

## Sound map

| picture | sound, position |
|---|---|
| cursor, hover, scroll, progress, streaming text, hard cut | nothing |
| click | ONE voice, one level; press frame, release ~85 ms later |
| typing | one sliced keyboard, <= ~12 keys/s, one per word above ~25 chars/s; music dips 6-10 dB |
| card, chip | soft pop at 50 % of travel, climbing across a run |
| toggle, final counter value | latch or tick on contact/lock frame |
| camera move (~2 per film) | swish, apex on velocity peak |
| tension | music build or riser ending 30-250 ms before the hit |
| hero reveal | music DROP on the frame, optional one impact |
| logo | music stops on a bar line or filters down, 0.2-0.7 s near-silence, ONE soft note in key when the wordmark reads, tail to silence |

-14 LUFS +-0.5, true peak <= -1.5 dBTP WAV / <= -1 after AAC, LRA 5-9 LU, loudest at the drop (30-60 % in), logo 8-20 dB under, ~5 effects per 10 s, dry, centred.

## Traps

- Allowed: CC0, PD, CC BY 2.0-4.0, Mixkit free, Pixabay (user downloads by hand). NC, ND, SA, Sampling+, personal, custom, disputed, unverified = blocked.
- Never commit or publish raw recordings.
- No `--trace`: qa skips sections. Mix and qa need the same run and `--only`.
- `"qa_ok": "<reason>"` only for critic-confirmed exceptions.
- PowerShell does not expand `*` for `analyze.py`.

## Read when

- Choosing takes, brand personality, cheap tells: `references/sound-design.md`
- Critic measures, thresholds: `references/process.md`
- Errors: `references/troubleshooting.md`
- Full output layout: `## Files` in `references/tam-metin.md`; tool per need: `## Tools` there
- Cinetic: `docs/INTEGRATION.md`; reference launch films: `docs/launch-video-sound.md` (both earshot repo)

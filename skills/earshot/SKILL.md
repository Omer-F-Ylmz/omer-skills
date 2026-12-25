---
name: earshot
description: Listen with earshot whenever you must judge, choose, trim, verify or compare sound you cannot hear - picking a sound effect, music or ambience from candidates, finding the cleanest moment in a recording, checking whether audio reads as a real recording or as code-synthesized, reviewing a soundtrack or a video's audio (what happens when, sync to picture, loudness, mix), A/B-ing a mix change, making a sound in code and improving it by listening (earshot forge), or giving a code-made film its sound effects from the shipped bank (earshot sfx / kit). Use it before telling anyone how audio sounds.
---

# earshot: ears for an agent

You cannot hear. Never say how audio sounds, or that it "fits", without an earshot reading, and quote the number ("strong match, z +3.9; p_real 0.96; -14.2 LUFS"). Everything runs locally on CPU except `llm`.

## Running it
- CLI: `earshot <command> ... [--json] [--out result.json]`. Each call reloads the models (~20-40 s, even for a cached file). For more than a handful of calls use the MCP tools (absolute paths; `full=true` = all JSON) or one script: `from earshot import api; api.find(...); api.realness(...)`.
- Shared machine: `EARSHOT_THREADS=2-3` or `--threads 2`. Any ffmpeg-readable file works, mp4 audio included. `earshot doctor` checks packages, ffmpeg and models.
- Not installed, or no MCP tools: read `## Setup (once)` in `references/tam-metin.md`.

## Choose an asset
1. **Shortlist:** `earshot rank "a soft felt mallet hit on a wooden block" sfx/ --top 5`
2. **Trim:** `earshot find winner.ogg "a single clean mallet hit" --top 3` gives start / end in seconds.
   - `--kind event` = onset-based (hits, clicks, steps); `--kind texture` = plain windows (beds; crossfade them); the default reads the query.
   - Segment kinds: `stroke` = one onset until it decays, `event` = strokes that belong together (key down + up), `window` = a stretch.
   - `head` / `tail` = level of the first 5 ms / last 10 ms against the trim's peak; -30 dB or lower = clean. Do not use a trim marked 'head cut' or 'tail cut' as is.
3. **Identity:** `earshot describe winner.ogg --start 1.12 --end 1.48`: check top tags and attack / decay. Under ~0.5 s, 'tagger unsure' or a near class (Zipper for a swish) is neutral; only an outright different class (Speech, Music, Engine, Vehicle) is a red flag.
4. **Realness:** `earshot realness winner.ogg --start 1.12 --end 1.48`, on the exact trim you will use.
   - The trim's own verdict decides. A multi-take file's p_real is a mean over every take and the silence between them, so a high whole-file score does not prove the trim real, and the two numbers use different thresholds.
   - Trim or file up to 6 s: lo 0.17 / hi 0.77. Longer: lo 0.40 / hi 0.77, weakly calibrated. Between lo and hi = 'uncertain' (a 0.50 clip is uncertain, not "half real" and not a pass). Compare verdicts, not raw p_real, across lengths.
   - Always read the evidence list in the output, not only the number; it is strong evidence, not proof.
   - User wants real or pro-produced sound: reject 'likely code-synthesized'. For 'uncertain', read the evidence list before using it, then either write why you kept it or take the next trim / candidate.
   - Synthesis is the point (UI tones, procedural music, forge): information, not a gate.
   - Clean pro synth tones (UI sounds, chimes, stabs) also read code-synthesized; exact digital zeros alone prove nothing. Realness hears how it sounds, not where it came from.
   - Model unavailable: say real-vs-synthetic was not checked; describe's classes (Sine wave, Beep, Synthesizer) are weaker evidence.
5. **Two finalists:** `earshot ab a.ogg b.ogg --query "..."` with `--a-start/--a-end/--b-start/--b-end` (both may be the same file). Palette fit: `earshot compare x.ogg --refs approved/ [--start --end]`.
6. **Export the chosen trim** to its own file with find's times: `ffmpeg -i winner.ogg -ss 1.12 -to 1.48 trim.wav`. Deliver that file, not the multi-take source.
7. **One claim:** `earshot match trim.wav "a deep thocky key press" --alts "a clicky blue switch" "a typewriter key"`. Trim flags are not documented for `match`, so give it the exported trim.

**Queries:** source + material + action + character, not use ("a heavy wooden door slamming in a small room", not "a sound for the logo"). Alternatives must be realistic confusions. Borderline z: run 2-3 phrasings of the same sound (that one, then "a solid wood door banging shut indoors", "a thick door thudding closed") and trust only what holds under all. When you advise this, write the phrasings out.

## Review a mix or film
1. `earshot timeline film.mp4 --cues cues.json` (or `soundtrack.wav --video film.mp4`; `--detail low|high`). offset_ms = sound minus picture (negative = early); sync means something only when better than 'chance'. An untagged event is not a missing sound.
2. `earshot sheet film.mp4 -o sheet.png --cues cues.json` (`--from 10 --to 25` zooms). OPEN THE PNG: gaps, pile-ups, masking, late hits. Green = within a frame, amber = within 100 ms, red = no sound. A cut with no hit may carry a soft whoosh: check here before adding a sound.
3. `earshot critique film.mp4` (`--fast` skips AudioSet / realness): fix critical rows first, then re-run 1-3 on the new render. Its "onset on visual events" counts only new attacks within ±100 ms.
4. Exact meters: `earshot measure mix.wav [--music]`.

**A/B a change:** `earshot ab before.wav after.wav --query "..."` (or `--refs pro_refs/`), with trims for multi-take files; then compare `timeline` runs. Change one thing at a time.

## Make a sound in code (forge)
Every sample is computed, with no recorded audio inside, not even an impulse response; recordings are only references. Recipe: `earshot/forge/recipes/<name>.py`.

`earshot forge <recipe> --refs <real refs> --budget 144 --reps 2 --tone 1.5 --keep 4 --robust 8 --dir <round dir>` (about 3-5 min per 160 renders)

Before the first round read `## Loop 4: make a sound in code (earshot forge)` in `references/tam-metin.md` (recipe parts, script form, reading picks). Always:
- The search optimises earshot's own models, so p_real, z and typicality saturate. Judge by `tone` (bands outside every reference, tail, length), the `robust` mean, `alt_zs` (closest confusion) and spectrograms beside the references.
- Fix the selection rule before looking at the AudioSet tags; they are held out only while you do not steer by them.
- Change the recipe's structure, not only its ranges; log each round's change and numbers.
- Report next to the refs' own scores (`report.json` ref_scores). Ask for a blind human test before saying "as good as real".

## Film sound kit (sfx / kit, no models)
1. `earshot kit init --preset calm -o audio/kit.json`: calm = text-led, crisp = energetic product, minimal = effects-only, launch = cut to music. All but launch keep riser, swell and suck off.
2. `earshot sfx list --kind hit` (or `--category ui_pop`), then set each role's `sound`, `edits` (`pitch`, `dur`, `apex`), `takes` (12+ for typing, 2-4 elsewhere), `level_db`. Audition: `earshot sfx render ID -o x.wav [--pitch E5] [--dur 0.8 --apex 0.32]`.
3. `earshot kit render audio/kit.json --out audio/kit` writes the takes and `kit.lock.json`. Place onset on the frame for hits and touches, peak on a whoosh's apex, end on a riser's hit (its peak if the role aligns on `peak`, as in launch).
4. `earshot kit check audio/kit.json --out audio/kit`: swap the sound or knob rather than keep a warned take; read the notes too.
5. Verify on the finished film with `timeline --cues` and `sheet`.

Cut to music (launch, or any role with `bed_db`): do not use fixed levels; effects ride 3-10 dB over the bed.
```python
from earshot.forge import kit
lock = kit.render('audio/kit.json', 'audio/kit')
role = lock['roles']['pop']; take = role['takes'][i]
bed = kit.bed_level(music, t_cue)        # None if music is silent: gain_db then uses level_db
gain = kit.gain_db(take, role, bed)      # dB on the take, never over -1 dBFS peak
start = kit.place(take, role, t_cue)
cues = kit.space_run(run_times, role['min_gap_ms'])
```
Pull the music down 6-12 dB for 0.3-0.5 s only before a hit, drop, big whoosh or swell, back on the hit; do not duck under every effect. Report the gains and bed levels.

Say plainly that bank sounds are code-made (15 are fitted from CC0 recordings) and were checked by measurement, not by listening. If the brief wants recorded sound, use `skills/real-sound`. For the music-led families (`ui_pop`, `knock`, `cut_hit`, `mallet`, `reverse_swell`...) read `## Loop 5: make a film's sound kit (earshot sfx / earshot kit)` in `references/tam-metin.md`; for adding a fit, `docs/SFX.md` in the earshot repo.

## Audio LLM (uploads to Google)
`earshot llm mix.wav --yes-upload [--with-timeline] [--prompt "..."]` needs GEMINI_API_KEY or GOOGLE_API_KEY AND the user's explicit consent to the upload. Ask first; never pass `--yes-upload` / `consent=true` on your own. Never write a literal key into a project file. Its timestamps are approximate: confirm its fixes with timeline / ab.

## Reading the numbers
Prefer measurements, then verdicts / z / probabilities.

| number | reading |
|---|---|
| LUFS, dBTP, LRA, ms, Hz | exact |
| z | >= 3 strong, 2.5-3 plausible, 2-2.5 weak, < 2 no match |
| p_vs_alts | only which wording fits best; judge by z |
| cosine | never a probability or confidence; same sound and query only |
| p_real | verdict by length plus evidence list: see Realness above |
| typicality z | >= -1 fits the set, < -2 outlier |
| critique | range of 7 pro launch films, not a target; true peak <= -1 dBTP master, <= 0 decoded AAC / MP3 |

## Traps
- CLAP hears 50 Hz - 14 kHz, AST up to 8 kHz: check "air" and low-pass with `measure` (bandwidth_hz, bands).
- An instant attack reads ~4 ms; click decay cannot read below ~10-20 ms.
- Slow crossfades are missed or found late, and motion inside a shot is no event: pass `--cues` for animation.
- Isolated hits read best with find / describe on a trim; dense mixes blur tags, so describe a stem or segment.
- Not covered: taste (give evidence and a shortlist; the user decides), words or lyrics, licence and provenance.

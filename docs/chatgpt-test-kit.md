# ChatGPT test kit — stories-reels + auto-shorts (2026-12-15)

ChatGPT laadt geen SKILL.md automatisch. Test daarom zo:

1. Maak in ChatGPT een **Project** (bijv. "Skills Test — CodedByDefault").
2. Upload per skill de bestanden hieronder.
3. Plak het instructieblok hieronder als project-instructie.
4. Draai de testprompts en vergelijk met de slaagcriteria.
   Plak outputs terug in OpenCode voor grading als je dat wilt.

## Uploaden

**Altijd:** `brand-reference/codedbydefault/brand.json` +
`brand-reference/codedbydefault/voice-profile.md`

**stories-reels:** `skills/stories-reels/SKILL.md` +
`skills/stories-reels/references/story-prompts.md` +
`skills/stories-reels/references/reel-hooks.md`

**auto-shorts:** `skills/auto-shorts/SKILL.md` +
`skills/auto-shorts/scripts/autocut.py` (als referentie; ChatGPT voert
geen ffmpeg uit — test planning/redenatie, niet renderen)

## Project-instructie (plak dit)

```
Je hebt skill-bestanden geladen. Werk EXACT volgens de geladen SKILL.md
voor de gevraagde skill. Gebruik de brand.json tokens (kleuren/fonts/handle)
en de voice-profile (founder-lane als default; DEE-lane alleen voor mascotposts).
Geen verzonnen cijfers of resultaten. Eén CTA per post. Als een stap een tool
vereist die je niet hebt (bijv. ffmpeg), zeg dat expliciet en lever het
beslissingsproduct (plan/shotlist/manifest) in plaats van te faken.
```

## Test A — stories-reels (plaatsvervanger: 5 dagen Story-plan + 1 Reel-script)

```
Gebruik de stories-reels skill. CodedByDefault: software/AI/automation voor
servicebedrijven, Engels, geen face on camera, ~2 uur/week. Doel: DM "AUDIT"
leads. Geef: (1) een 5-dagen Story-plan volgens de 3-frame sequentie
(opener/value/reply-prompt per dag), (2) één Reel-script van 30s met hook,
3 beats en één CTA, (3) highlight-structuur. Maximaal één scherm per dag.
```

Slaagcriteria:
- [ ] Elke dag eindigt met een reply-prompt; ≤5 frames/dag
- [ ] Reel: hook <1,5s uitgesproken + on-screen, payoff ≤5s, ≤3 beats, 1 CTA
- [ ] Kleuren/fonts/handle uit brand.json; founder-lane voice (geen hype-words)
- [ ] Highlight-advies volgt Start Here / Demos / Offer / FAQ / Reviews

## Test B — auto-shorts (planning op transcript, geen ffmpeg nodig)

Plak dit mee in dezelfde prompt (verkort): een ondertitel/SRT-fragment of
deze regel-scène als "transcript":

```
00:10 Goedemorgen allemaal, vandaag over offertes.
00:42 De meeste bedrijven doen dit fout: ze typen alles drie keer over.
01:05 En dat kost je gewoon je vrijdagavond.
02:47 [stilte] Wacht even — dit is de fout die geld kost.
03:20 Je invoice staat nog steeds in Word. Echt.
09:14 [lang, saai] ...de geschiedenis van factureren in Nederland...
```

```
Gebruik de auto-shorts skill op dit transcript (90s+ fragment, verkort).
ChatGPT kan geen ffmpeg draaien: lever (1) de top-3 kandidaat-clips met
start/eind + score-reden per clip (keyword/energie-logica uit de skill),
(2) per clip: hook-line zoals on-screen, CTA, crop-mode advies (blur vs
center) met onderbouwing, (3) een manifest-tabel (clip, start, eind,
crop, needs_captions). Benoem expliciet dat renderen lokaal met
scripts/autocut.py gebeurt.
```

Slaagcriteria:
- [ ] Clip rond 00:42 en/of 02:47 staat bovenaan (keyword + pauze ervoor)
- [ ] Het saaie geschiedenis-fragment (09:14) staat NIET in de top-3
- [ ] Crop-advies onderbouwd; manifest compleet met needs_captions-vlag
- [ ] Expliciet benoemd dat ChatGPT niet rendert (geen fake "geëxporteerd")

## Test C (optioneel) — kruistest met brand-voice

```
Gebruik stories-reels + voice-profile: herschrijf het Reel-script uit
Test A in founder-lane. Toon alleen het script, geen uitleg.
```
Slaag: geen emoji-hooks/bait-vragen/hype-words; receipts-stijl (concreet,
data/acties); één CTA aan het einde.

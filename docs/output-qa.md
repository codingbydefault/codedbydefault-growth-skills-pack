# Output-QA — bewijs i.p.v. bewering

Elke skill die een bestand oplevert (tekst, beeld, video-frame, template,
site) moet het resultaat **mechanisch controleren** met
`tools/output-qa.py` en de render/export bekijken. Instructie alleen is
geen gate.

## Altijd

```bash
python3 tools/output-qa.py <output-bestand> [<output>...]
```

Matcht: banned slop-zinnen, placeholder/lorem/TODO-lekkage, onbesourceerde
metric-claims (`%`/`x` zonder bron in de buurt), HTML zonder `lang`,
onleesbare/afwijkende image-afmetingen.

## Extra per type

| Type | Commando / bewijs |
|---|---|
| Beeld (post/story) | `python3 tools/output-qa.py --min-width 1080 --aspect 1:1 of 4:5 of 9:16 img.png` |
| Verticaal video-frame | exporteer 1 frame (ffmpeg `-frames:v 1`) + `--aspect 9:16 --min-width 1080` op die PNG |
| Template | render één template-PNG per archetype + QA hierboven; check dat brand-tokens uit `brand.json` komen (geen hardcoded hex in layout) |
| Website | screenshot op shipping-formaat + bovenstaande tekstchecks op de gewijzigde bestanden; contrast op gerenderde tekst ≥4.5:1 (body) / ≥3:1 (large) |
| Copy-only | tekstchecks hierboven op het conceptbestand vóór menselijke goedkeuring |

## Slagen = rapporteren

De skill rapporteert in de output: welke bestanden ge-QA’d zijn, het
`output-qa.py`-resultaat (pass/problems) en — waar van toepassing — het
bekeken render/frame. Een FAIL wordt gefixt en opnieuw gedraaid, niet
wegverklaard. Claims zonder bron worden verwijderd of bebrond, nooit
"plausibel" gelaten.

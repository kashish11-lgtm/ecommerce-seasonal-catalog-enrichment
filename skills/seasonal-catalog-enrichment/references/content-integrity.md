# Content Integrity Rules (non-negotiable)

Seasonal enrichment improves the **words** around a product. It never changes **what the product is**.

## 1. Text only, no media
Never propose, create, edit, reorder or remove images, videos, swatches, A+ / enhanced brand content, banners or infographics.

## 2. Locked product facts – never changed, anywhere
Size and dimensions (a 20 cm product stays 20 cm), weight, material, colour, capacity/volume, pack size / quantity / count, model, brand, barcode/EAN/MPN, price/MRP, stock, warranty, certifications, compatibility, ingredients, specifications, category/product type, variation/parent links, country of origin. The attribute fields that hold these are never edited, and any text that mentions them must keep stating them exactly.

## 3. What may change (text fields only: title, description, feature bullets, in English and Arabic)

| Change type | What it does | Rule |
|---|---|---|
| `KEYWORD_ADD` / `TAG_ADD` | adds search terms or tags where the platform has a field | existing terms stay |
| `COLLECTION_ADD` / `OCCASION_ADD` | maps to a seasonal collection, fills an occasion/season field | nothing else removed |
| `TITLE_APPEND` | adds a phrase to the end of the title | current title kept exactly |
| `DESC_APPEND` | adds a sentence to the end of the description | existing description untouched |
| `BULLET_APPEND` | adds words to the end of an existing bullet | bullet kept exactly |
| `BULLET_ADD` | writes a new bullet in an empty bullet slot | only facts the product really has |
| `REWORD` | rewrites a title, description or bullet for search and season | every figure, size, pack count, colour and material in the current text stays, word for word; nothing new of those kinds is added |
| `FIELD_FILL` | fills an empty text field, e.g. the missing Arabic title | figures, colours and materials must come from the product's own data (give it in "Reference value", e.g. the English title) |
| `SEASONAL_REMOVE` | removes expired seasonal wording | only seasonal words, ideally ones this plugin added |

Risk tiers: keyword/tag/collection adds → Tier 1; appends, `BULLET_ADD`, `FIELD_FILL`, `SEASONAL_REMOVE` → Tier 2; `REWORD` → Tier 2, shown with current and proposed text side by side.

## 4. What new text may contain
- Season, event, occasion, gifting and use-case words ("Ramadan hosting", "New Year closet reset", "Eid gifting", "back to school")
- An event year ("Ramadan 2027")
- Benefits and features the listing already states (e.g. slim, non-slip, swivel hook)
- Figures, colours and materials only if the product's own data states them

## 5. What new text may never contain
- New or different numbers, sizes, weights, pack counts, prices or discounts
- A colour or material the product doesn't have
- Features the product doesn't have
- Claims: best, No.1, guaranteed, certified, organic, original/genuine, cheapest, free gift
- Competitor brands or other retailers' trademarked event names

## 6. Writing well – use judgement, not a formula
There is no limit on how many changes a SKU gets. Write the way strong listings in that category on that platform are written: look at the top-ranked listings for the product's main search terms and follow their pattern (what leads the title, how long titles run, how bullets are structured). Avoid repetition and keyword stuffing – a keyword or phrase the listing already says, the same phrase twice, near-duplicates (box/boxes, organiser/organizer) – unless the platform's best listings clearly do it and it reads naturally. Titles stay readable and within the platform's hard title limit. The check flags repetition as **WARN** (kept, shown to the approver with the reason); only the hard rules above are **FAIL**.

## 7. Enforcement
Run `scripts/integrity_check.py` on every proposals file before it goes into the approval sheet, and again on approved rows (including edited values) right before applying. FAIL rows are removed and listed with the reason. When applying, snapshot every field before and after: only the approved field may differ.

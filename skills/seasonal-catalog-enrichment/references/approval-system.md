# Validation and Approval System

## 1. Validation checks (every proposed row)
Record PASS or FAIL with a reason for each row:
- Every attribute the change relies on exists in the source data (no invented colour, material or feature)
- The SKU is inside the approved scope (brand, product type and market from the profile)
- The change type is one the user allowed in Round D
- Passes the integrity check in `content-integrity.md` §7: text-only, no locked product fact (size, weight, material, colour, pack count…) or image field touched, appends keep existing text, rewordings keep every figure, colour and material, existing title/description kept exactly, no new numbers, measurements, quantities or claims (see `content-integrity.md`)
- No duplicate terms, competitor brands, trademarked third-party event names or superlative claims
- Within the marketplace's field length limits
- Arabic is in correct script and reads naturally (if unsure, set it to FAIL-REVIEW)
- Stock is still at or above the minimum
- The event date is confirmed from a source dated this year

## 2. Risk tiers

| Tier | What | Who approves | How |
|---|---|---|---|
| 1 Low | seasonal tags, collection mapping, occasion fields, keyword adds with High/Medium evidence | category manager / brand owner | batch approval per brand × product type allowed |
| 2 Medium | title or description appends, seasonal keyword removals, any Hypothesis or Emerging term | category manager / brand owner | row-by-row |
| 3 High | brand-registered or shared multi-seller listings, regulated categories (beauty, health, baby, food), anything near a claim | owner **and** brand/content team | row-by-row, two names |

If the user is a seller acting alone, they can approve all tiers. They must still record a name and date for each decision.

## 3. Approval sheet

Use one tab per store. Within each tab, group rows by **brand → product type → event** so each reviewer can filter to their own part.

Columns:
`Row ID | Store | Platform ID | Brand | Seller | Product type | SKU | Market | Event | Change type | Field | Current value | Proposed value | Added text only | Integrity | Language | Relevance score | Reason | Evidence / source | Term strength | Risk tier | Validation | Decision (Approve / Reject / Edit) | Edited value | Approver | Decision date | Comments | Expiry date`

Add a summary tab: number of rows by brand × product type × tier, plus a quick view of what is pending.

**Gate rules**
- Stop after sharing the sheet and ask for decisions.
- Batch approval is allowed for Tier 1 only, and must be stated explicitly, e.g. "Approve all Tier 1 for Brand A, Drawer Organisers, UAE".
- Blank decision = Rejected. Re-validate every Edit value before applying it.
- Silence, "looks good", "go ahead with everything", or a deadline do not count as approval for Tier 2 or 3. Ask again row by row.
- Changes may only touch SKUs inside the approved scope. If new SKUs come up, run the scoping step again.

Approval is per store: approving one store never approves the same change on another store.

## 4. After approval
- **Upload file:** approved rows only, in the marketplace's bulk template. Ask for the template if it's unknown.
- **Done tab** (audit trail, the sheet's "Done" tab): `Row ID | SKU | field | before | after | approver | decision date | applied at | applied by | expiry date`
- **Rollback file:** restores every "before" value
- **Sunset file:** removes seasonal tags and keywords on their expiry date. Offer a scheduled task for this.
- Report: applied / rejected / waiting for Tier 3 sign-off, broken down by brand × product type.

WARN rows (repetition – a judgement call) go for approval with the warning shown; FAIL rows don't.

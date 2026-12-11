#!/usr/bin/env python3
"""Content-integrity gate. Every proposals file must pass this before it goes to approval,
and again (with --approved) before any upload or request file is built.

Usage: python3 integrity_check.py <proposals.csv|xlsx> [--out checked.csv]

Columns used (case-insensitive): Change type, Field, Current value, Proposed value
(and "Edited value", which replaces Proposed value when it is filled in).

Optional column "Reference value": the product's own facts (e.g. its English title) – numbers in a
FIELD_FILL (such as a translated Arabic title) must appear there.

Change types: KEYWORD_ADD, TAG_ADD, COLLECTION_ADD, OCCASION_ADD, TITLE_APPEND, DESC_APPEND,
BULLET_APPEND, BULLET_ADD (fill an empty bullet slot), REWORD (title / description / bullet),
FIELD_FILL (fill an empty text field, e.g. Arabic title), SEASONAL_REMOVE.

A row is WARN (kept, shown to the approver) when it repeats keywords or phrases the listing
already has – repetition is a judgement call, not a hard rule.

A row FAILS if:
  - its change type is not one of the allowed text-only change types
  - the field is a locked product fact (size, dimensions, weight, material, colour, pack count, model,
    brand, price, stock, images, specs, ...)
  - an *_APPEND does not keep the current text exactly at the start of the new text
  - a REWORD drops or changes any number, size, colour or material the current text states,
    or adds a new one
  - a FIELD_FILL is used on a field that already has text, or adds numbers not in the Reference value
  - the added text brings in a number, measurement, quantity, percentage or price
  - the added text uses a claim word (best, No.1, guaranteed, ...)
  - KEYWORD_ADD / TAG_ADD removes any existing term
  - SEASONAL_REMOVE removes a term that is not seasonal / not previously added by the plugin
"""
import argparse, re, sys
MAX_TITLE = 200  # characters; override with --max-title for the platform
import pandas as pd

ALLOWED = {"KEYWORD_ADD", "TAG_ADD", "COLLECTION_ADD", "OCCASION_ADD", "TITLE_APPEND", "DESC_APPEND",
           "BULLET_APPEND", "BULLET_ADD", "REWORD", "FIELD_FILL", "SEASONAL_REMOVE"}
TEXT_FIELDS = re.compile(r"^(product )?(title|item name|name|description|long description|product description|"
                         r"short description|feature bullet|bullet|key feature|highlight)s?\s*\d*\s*(\((en|ar|english|arabic)\))?$", re.I)
APPENDS = {"TITLE_APPEND", "DESC_APPEND", "BULLET_APPEND"}
COLOURS = r"black|white|grey|gray|beige|red|blue|green|pink|purple|gold|golden|silver|brown|ivory|navy|yellow|orange|cream|charcoal|rose gold|multicolou?r|transparent|clear|أسود|اسود|أبيض|ابيض|رمادي|بيج|أحمر|ازرق|أزرق|أخضر|وردي|ذهبي|فضي|بني"
MATERIALS = r"velvet|plastic|wood|wooden|metal|steel|stainless|chrome|iron|aluminium|aluminum|cotton|polyester|nylon|bamboo|glass|leather|fabric|acrylic|silicone|ceramic|rubber|foam|paper|kraft|مخمل|بلاستيك|خشب|خشبي|معدن|ستانلس|قطن|زجاج|جلد|قماش"
FACT_WORDS = re.compile(rf"\b({COLOURS}|{MATERIALS})\b", re.I)
NUM_TOKEN = re.compile(r"\d+(?:[.,x×]\d+)*")
LOCKED = ["image", "photo", "video", "a+", "aplus", "enhanced content", "swatch", "dimension", "length",
          "width", "height", "depth", "size", "weight", "capacity", "volume", "material", "colour", "color",
          "pack", "quantity", "count", "unit", "model", "brand", "mpn", "ean", "gtin", "upc", "barcode",
          "price", "mrp", "stock", "warranty", "certif", "compatib", "ingredient", "spec", "category",
          "product type", "variation", "parent", "origin", "manufacturer", "hsn"]
NUMERIC = re.compile(r"\d|\b(one|two|three|four|five|six|seven|eight|nine|ten|dozen|pair|half)\b"
                     r"|%|\b(aed|sar|inr|usd|cm|mm|kg|ml|ltr|litre|liter|inch|inches|pcs|pieces)\b", re.I)
CLAIMS = re.compile(r"\b(best|no\.?\s?1|number one|#1|guarantee\w*|cheapest|lowest price|top[- ]rated|"
                    r"certified|clinically|organic|free gift|100%|original|genuine|official)\b", re.I)
SEASONAL_HINT = re.compile(r"ramadan|eid|iftar|suhoor|diwali|holi|rakhi|christmas|xmas|new year|valentine|"
                           r"mother'?s day|father'?s day|national day|founding day|white friday|black friday|"
                           r"11\.11|12\.12|back to school|summer|winter|festive|holiday|gift|season|onam|"
                           r"\d{4}|رمضان|عيد|افطار|سحور|هدية|اليوم الوطني", re.I)


STOP = set("a an and or the of for with to in on at by from your our this that is are be as it its - – | & , .".split())
SYN = {"organiser": "organizer", "organisers": "organizer", "colour": "color", "colours": "color",
       "wardrobe": "closet", "organisation": "organization", "organising": "organizing", "grey": "gray"}


def norm_words(t):
    out = []
    for w in re.findall(r"[\w']+", str(t).lower()):
        if w in STOP:
            continue
        w = SYN.get(w, w)
        if len(w) > 3 and w.endswith("ies"):
            w = w[:-3] + "y"
        elif len(w) > 3 and w.endswith("s") and not w.endswith("ss"):
            w = w[:-1]
        out.append(SYN.get(w, w))
    return out


def bigrams(t):
    w = norm_words(t)
    return [" ".join(w[i:i + 2]) for i in range(len(w) - 1)]


def repetition(field, cur, new, added):
    """No cap on changes – but no repeated keywords. Titles/bullets strict, descriptions: no stuffing."""
    is_title = "title" in field or "name" in field
    is_bullet = bool(re.search("bullet|feature|highlight", field))
    if is_title and len(new) > MAX_TITLE:
        return f"title would be {len(new)} characters (platform limit {MAX_TITLE}) – too long"
    w = _repeat_note(field, cur, new, added, is_title, is_bullet)
    return ("WARN: " + w) if w else ""


def _repeat_note(field, cur, new, added, is_title, is_bullet):
    """Guideline, not a hard rule: flags repetition for the approver to judge."""
    if is_title or is_bullet:
        old = set(bigrams(cur))
        dup = [b for b in bigrams(added) if b in old]
        if dup:
            return f"added text repeats what the field already says: '{dup[0]}'"
        nb = bigrams(new)
        rep = sorted({b for b in nb if nb.count(b) > 1})
        if rep:
            return f"phrase repeated in the {'title' if is_title else 'bullet'}: '{rep[0]}'"
        wa = norm_words(added)
        if cur:
            seen = set(norm_words(cur))
            reused = sorted({w for w in wa if w in seen and len(w) > 2 and not w.isdigit()})
            if len(reused) >= 2:
                return f"added text repeats words the field already has: {reused}"
        dupw = sorted({w for w in wa if wa.count(w) > 1 and len(w) > 3})
        if dupw:
            return f"word repeated in the added text: '{dupw[0]}'"
    else:
        nb = bigrams(new)
        stuffed = sorted({b for b in nb if nb.count(b) >= 3})
        if stuffed:
            return f"phrase used 3+ times in the description (keyword stuffing): '{stuffed[0]}'"
    return ""


def terms(s):
    return [t.strip().lower() for t in re.split(r"[,;|\n]+", str(s or "")) if t.strip()]


def check(row):
    ct = str(row.get("change type", "")).strip().upper()
    field = str(row.get("field", "")).strip().lower()
    cur = "" if pd.isna(row.get("current value")) else str(row.get("current value"))
    edited = row.get("edited value")
    new = str(edited) if edited is not None and not pd.isna(edited) and str(edited).strip() else \
        ("" if pd.isna(row.get("proposed value")) else str(row.get("proposed value")))
    ref = "" if pd.isna(row.get("reference value")) else str(row.get("reference value") or "")
    if ct not in ALLOWED:
        return f"change type '{ct}' not allowed (text-only changes only)"
    if ct in APPENDS | {"BULLET_ADD", "REWORD", "FIELD_FILL"}:
        if not TEXT_FIELDS.match(field):
            return f"{ct} used on field '{field}' (only title, description and bullet text fields)"
        if ct.startswith("TITLE") and "title" not in field and "name" not in field:
            return f"{ct} used on field '{field}'"
        if ct.startswith("BULLET") and not re.search("bullet|feature|highlight", field):
            return f"{ct} used on field '{field}'"
    else:
        for lk in LOCKED:
            if lk in field:
                return f"field '{field}' is a locked product fact or image field"
    if ct == "REWORD":
        if not cur.strip():
            return "REWORD needs the current text"
        for tok in set(NUM_TOKEN.findall(cur)):
            if tok not in new:
                return f"REWORD drops or changes the figure '{tok}' (sizes, counts and specs must stay)"
        for tok in set(NUM_TOKEN.findall(new)):
            if tok not in cur:
                return f"REWORD adds a new figure '{tok}'"
        cf = {w.lower() for w in FACT_WORDS.findall(cur)}; nf = {w.lower() for w in FACT_WORDS.findall(new)}
        if cf - nf:
            return f"REWORD drops colour/material word(s): {sorted(cf - nf)}"
        if nf - cf:
            return f"REWORD adds colour/material word(s) not in the current text: {sorted(nf - cf)}"
        newclaims = {m.lower() for m in CLAIMS.findall(new)} - {m.lower() for m in CLAIMS.findall(cur)}
        if newclaims:
            return f"REWORD adds a claim word: {sorted(newclaims)}"
        return repetition(field, "", new, new)
    if ct in {"FIELD_FILL", "BULLET_ADD"}:
        if cur.strip():
            return f"{ct} is only for an empty field (this one already has text – use REWORD or an append)"
        if not new.strip():
            return f"{ct} has no text"
        allowed_src = ref
        for tok in set(NUM_TOKEN.findall(new)):
            if tok not in allowed_src:
                return f"{ct} adds the figure '{tok}', which is not in the product's own data (Reference value)"
        bad = {w.lower() for w in FACT_WORDS.findall(new)} - {w.lower() for w in FACT_WORDS.findall(ref)}
        if bad and ref:
            return f"{ct} adds colour/material word(s) not in the product's own data: {sorted(bad)}"
        if CLAIMS.search(new):
            return f"added text contains a claim word: '{CLAIMS.search(new).group(0)}'"
        return repetition(field, "", new, new)
    if ct in APPENDS:
        if not new.startswith(cur):
            return "existing text was changed or trimmed; only appending is allowed"
        added = new[len(cur):]
    elif ct == "SEASONAL_REMOVE":
        removed = [t for t in terms(cur) if t not in terms(new)]
        bad = [t for t in removed if not SEASONAL_HINT.search(t)]
        if [t for t in terms(new) if t not in terms(cur)]:
            return "SEASONAL_REMOVE also adds terms"
        if bad:
            return f"removes non-seasonal terms: {bad[:5]}"
        return ""
    else:
        lost = [t for t in terms(cur) if t not in terms(new)] if cur else []
        if lost:
            return f"existing terms dropped: {lost[:5]}"
        added = " ".join(t for t in terms(new) if t not in terms(cur)) if cur else new
    if FACT_WORDS.search(added):
        extra = {w.lower() for w in FACT_WORDS.findall(added)} - {w.lower() for w in FACT_WORDS.findall(cur + " " + ref)}
        if extra:
            return f"added text brings in colour/material word(s) not in the product's text: {sorted(extra)}"
    added_no_year = re.sub(r"\b20\d\d\b", "", added)  # an event year like "Ramadan 2027" is fine
    if NUMERIC.search(added_no_year):
        return f"added text contains a number/measure/quantity/price: '{added.strip()[:80]}'"
    if CLAIMS.search(added):
        return f"added text contains a claim word: '{CLAIMS.search(added).group(0)}'"
    if ct in APPENDS:
        return repetition(field, cur, new, added)
    return ""


def main():
    global MAX_TITLE
    p = argparse.ArgumentParser(); p.add_argument("proposals"); p.add_argument("--out")
    p.add_argument("--max-title", type=int, default=MAX_TITLE, help="platform title length limit (characters)")
    a = p.parse_args()
    MAX_TITLE = a.max_title
    df = pd.read_excel(a.proposals, dtype=str) if a.proposals.lower().endswith((".xlsx", ".xls")) \
        else pd.read_csv(a.proposals, dtype=str)
    low = df.rename(columns={c: c.strip().lower() for c in df.columns})
    reasons = [check(r) for _, r in low.iterrows()]
    df["Integrity"] = ["WARN" if r.startswith("WARN: ") else ("FAIL" if r else "PASS") for r in reasons]
    df["Integrity reason"] = [r[6:] if r.startswith("WARN: ") else r for r in reasons]
    out = a.out or a.proposals.rsplit(".", 1)[0] + "_checked.csv"
    df.to_csv(out, index=False, encoding="utf-8-sig")
    n = sum(1 for r in reasons if r and not r.startswith("WARN: "))
    nw = sum(1 for r in reasons if r.startswith("WARN: "))
    print(f"{len(df) - n - nw} PASS, {nw} WARN (repetition – use judgement), {n} FAIL -> {out}")
    for i, r in enumerate(reasons):
        if r:
            print(f"  row {i + 1}: {r}")
    sys.exit(1 if n else 0)


if __name__ == "__main__":
    main()

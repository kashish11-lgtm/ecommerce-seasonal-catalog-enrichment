#!/usr/bin/env python3
"""Profile and filter a catalog export so the user can choose exactly which SKUs to enrich.

Usage:
  profile:  python3 scope_catalog.py profile <catalog.csv|xlsx> [--out profile.json]
  filter:   python3 scope_catalog.py filter  <catalog.csv|xlsx> --scope scope.json --out scoped.csv
  coverage: python3 scope_catalog.py coverage --channel "Amazon UAE=amz_ae.csv" --channel "Amazon IN=amz_in.csv" ... --out coverage.csv

coverage -> builds a product x store matrix showing where each product is listed. Products are
            matched across stores by barcode (EAN/GTIN/UPC/MPN) first, then by brand SKU, then by
            normalised brand+title as a last resort (marked "fuzzy" for the user to check).

profile  -> detects the columns (SKU, brand, seller, category, product type, market, stock,
            colour, material, title) and prints SKU counts per brand, seller, category,
            product type and market, plus fill rates for key attributes.
filter   -> applies the user's choices in scope.json and writes only the selected SKUs.

scope.json example:
{
  "include": {"brand": ["Brand A"], "product_type": ["Drawer Organiser", "Storage Box"],
              "market": ["UAE"]},
  "exclude": {"sku": ["SKU123"]},
  "min_stock": 1,
  "max_skus": 500,
  "sample_first": 20
}
Keys inside include/exclude are the logical names below; values match case-insensitively.
"""
import argparse, json, sys
import pandas as pd

ALIASES = {
    "barcode": ["ean", "barcode", "gtin", "upc", "ean13", "model number", "mpn"],
    "sku": ["sku", "sku id", "sku_id", "partner sku", "seller sku", "asin", "item id", "product id", "zsku"],
    "title": ["title", "product title", "product name", "name", "item name"],
    "brand": ["brand", "brand name"],
    "seller": ["seller", "seller name", "partner", "vendor", "merchant"],
    "category": ["category", "category name", "family", "department"],
    "product_type": ["product type", "product_type", "subcategory", "sub category", "sub-category", "item type", "type"],
    "market": ["market", "country", "site", "marketplace", "region", "location"],
    "stock": ["stock", "inventory", "qty", "quantity", "available stock", "soh", "units in stock"],
    "colour": ["colour", "color", "colour name", "color name"],
    "material": ["material", "material type"],
    "keywords": ["keywords", "search terms", "backend keywords", "tags", "search keywords"],
}
GROUP_KEYS = ["brand", "seller", "category", "product_type", "market"]
ATTR_KEYS = ["title", "colour", "material", "keywords"]


def load(path):
    if path.lower().endswith((".xlsx", ".xlsm", ".xls")):
        return pd.read_excel(path, dtype=str)
    return pd.read_csv(path, dtype=str, encoding_errors="replace")


def detect(df):
    norm = {c.strip().lower().replace("_", " "): c for c in df.columns}
    found = {}
    for key, names in ALIASES.items():
        for n in names:
            n2 = n.replace("_", " ")
            if n2 in norm:
                found[key] = norm[n2]
                break
    return found


def profile(args):
    df = load(args.catalog)
    cols = detect(df)
    out = {"total_skus": int(len(df)), "columns_detected": cols,
           "columns_missing": [k for k in ALIASES if k not in cols], "groups": {}, "fill_rates": {}}
    for k in GROUP_KEYS:
        if k in cols:
            vc = df[cols[k]].fillna("(blank)").str.strip().value_counts()
            out["groups"][k] = {"distinct": int(len(vc)), "top": {str(i): int(v) for i, v in vc.head(40).items()}}
    for k in ATTR_KEYS:
        if k in cols:
            s = df[cols[k]].fillna("").str.strip()
            out["fill_rates"][k] = round(float((s != "").mean()) * 100, 1)
    if "stock" in cols:
        st = pd.to_numeric(df[cols["stock"]], errors="coerce")
        out["stock"] = {"zero_or_blank": int((st.fillna(0) <= 0).sum()), "in_stock": int((st > 0).sum())}
    text = json.dumps(out, indent=2, ensure_ascii=False)
    if args.out:
        open(args.out, "w", encoding="utf-8").write(text)
    print(text)


def match(series, values):
    vals = {str(v).strip().lower() for v in values}
    return series.fillna("").str.strip().str.lower().isin(vals)


def filt(args):
    df = load(args.catalog)
    cols = detect(df)
    scope = json.load(open(args.scope, encoding="utf-8"))
    mask = pd.Series(True, index=df.index)
    log = []
    for k, vals in (scope.get("include") or {}).items():
        if not vals:
            continue
        if k not in cols:
            sys.exit(f"Scope uses '{k}' but no matching column was found. Detected: {cols}")
        mask &= match(df[cols[k]], vals)
        log.append(f"include {k} in {vals}: {int(mask.sum())} left")
    for k, vals in (scope.get("exclude") or {}).items():
        if not vals or k not in cols:
            continue
        mask &= ~match(df[cols[k]], vals)
        log.append(f"exclude {k} in {vals}: {int(mask.sum())} left")
    if scope.get("min_stock") is not None and "stock" in cols:
        st = pd.to_numeric(df[cols["stock"]], errors="coerce").fillna(0)
        mask &= st >= float(scope["min_stock"])
        log.append(f"stock >= {scope['min_stock']}: {int(mask.sum())} left")
    out = df[mask]
    cap = scope.get("max_skus")
    if cap and len(out) > int(cap):
        log.append(f"capped at max_skus={cap} (from {len(out)})")
        out = out.head(int(cap))
    out.to_csv(args.out, index=False, encoding="utf-8-sig")
    if scope.get("sample_first"):
        n = int(scope["sample_first"])
        out.head(n).to_csv(args.out.replace(".csv", "_pilot.csv"), index=False, encoding="utf-8-sig")
        log.append(f"pilot file with first {min(n, len(out))} SKUs written")
    print("\n".join(log))
    print(f"SELECTED: {len(out)} of {len(df)} SKUs -> {args.out}")


def _norm(t):
    import re
    return re.sub(r"[^a-z0-9]+", " ", str(t).lower()).strip()


def coverage(args):
    frames = []
    for spec in args.channel:
        name, path = spec.split("=", 1)
        df = load(path)
        cols = detect(df)
        def col(k):
            return df[cols[k]].fillna("").str.strip() if k in cols else pd.Series([""] * len(df), index=df.index)
        bc, sku, brand, title = col("barcode"), col("sku"), col("brand"), col("title")
        key = bc.where(bc != "", "SKU:" + sku.str.upper())
        how = pd.Series("barcode", index=df.index).where(bc != "", "sku")
        nob = (bc == "") & (sku == "")
        key = key.where(~nob, "T:" + (brand + " " + title).map(_norm))
        how = how.where(~nob, "fuzzy")
        frames.append(pd.DataFrame({"key": key, "match": how, "brand": brand, "title": title,
                                    "store": name.strip(), "store_id": sku.where(sku != "", "listed (no SKU id)")}))
    allf = pd.concat(frames)
    stores = [s.split("=", 1)[0].strip() for s in args.channel]
    piv = allf.pivot_table(index="key", columns="store", values="store_id", aggfunc="first")
    info = allf.groupby("key").agg(brand=("brand", "first"), title=("title", "first"), match=("match", "first"))
    out = info.join(piv).reset_index()
    for st in stores:
        if st not in out:
            out[st] = None
    bt = (out["brand"].fillna("") + " " + out["title"].fillna("")).map(_norm)
    firm = dict(zip(bt[out["match"] != "fuzzy"], out["key"][out["match"] != "fuzzy"]))
    out["possible_same_as"] = [firm.get(b, "") if m == "fuzzy" else "" for b, m in zip(bt, out["match"])]
    out["listed_on"] = out[stores].notna().sum(axis=1)
    out["missing_from"] = out[stores].apply(lambda r: ", ".join(st for st in stores if pd.isna(r[st])), axis=1)
    out.to_csv(args.out, index=False, encoding="utf-8-sig")
    print(f"{len(out)} distinct products across {len(stores)} stores -> {args.out}")
    for st in stores:
        print(f"  {st}: {int(out[st].notna().sum())} listed")
    print(f"  on every store: {int((out['listed_on'] == len(stores)).sum())}; on only one: {int((out['listed_on'] == 1).sum())}; fuzzy matches to check: {int((out['match'] == 'fuzzy').sum())}")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("profile"); a.add_argument("catalog"); a.add_argument("--out")
    b = sub.add_parser("filter"); b.add_argument("catalog"); b.add_argument("--scope", required=True); b.add_argument("--out", required=True)
    c = sub.add_parser("coverage"); c.add_argument("--channel", action="append", required=True); c.add_argument("--out", required=True)
    args = p.parse_args()
    {"profile": profile, "filter": filt, "coverage": coverage}[args.cmd](args)

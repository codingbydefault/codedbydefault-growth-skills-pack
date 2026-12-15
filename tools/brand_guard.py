#!/usr/bin/env python3
"""brand_guard.py — single-source-of-truth guard for brand folders.

Every agent/renderer resolves its brand by slug from brand-reference/<slug>/.
The canonical logo is pinned in brand.json under:
  "logo": {"primary": "logo/<file>", "sha256": "<hex>", "updated": "YYYY-MM-DD"}
This tool checks that the logo exists, lives inside the brand folder, and
matches the pinned hash — so the right logo is used for the right company and
an update is picked up everywhere at once.

Commands:
  resolve --brand-reference <dir> --slug <slug>
  check   --brand-reference <dir> --slug <slug> [--json]
  check   --brand-reference <dir> --all [--json]
  pin     --brand-reference <dir> --slug <slug> --logo <path-inside-brand> [--date YYYY-MM-DD]

Exit code 1 on any FAIL. Stdlib only.
"""
import argparse, hashlib, json, sys, datetime
from pathlib import Path


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def load_brand(brand_ref, slug):
    bdir = Path(brand_ref) / slug
    bfile = bdir / "brand.json"
    if not bfile.is_file():
        return bdir, None, f"missing {bfile}"
    try:
        data = json.loads(bfile.read_text(encoding="utf-8"))
    except Exception as e:
        return bdir, None, f"invalid JSON in {bfile}: {e}"
    return bdir, data, None


def resolve_logo(bdir, brand):
    """Return (logo_abs_path, logo_meta, error). Never leaves brand folder."""
    logo = brand.get("logo")
    if not isinstance(logo, dict) or not logo.get("primary"):
        return None, logo, "brand.json has no logo.primary (pin the selected logo with brand_guard.py pin)"
    rel = Path(str(logo["primary"]))
    bdir_r = bdir.resolve()
    path = (bdir / rel).resolve()
    try:
        path.relative_to(bdir_r)
    except ValueError:
        return None, logo, f"logo.primary escapes brand folder: {rel}"
    if not path.is_file():
        return None, logo, f"logo file missing: {rel}"
    return path, logo, None


def check_brand(brand_ref, slug):
    bdir, brand, err = load_brand(brand_ref, slug)
    if err:
        return {"slug": slug, "ok": False, "errors": [err], "warnings": []}
    errors, warnings = [], []
    logo_path, logo, lerr = resolve_logo(bdir, brand)
    if lerr:
        errors.append(lerr)
        actual = None
    else:
        actual = sha256(logo_path)
        pinned = str(logo.get("sha256") or "").lower()
        if not pinned:
            errors.append("logo.sha256 missing in brand.json (run brand_guard.py pin)")
        elif pinned != actual:
            errors.append(
                f"logo hash mismatch for {logo.get('primary')}: pinned {pinned[:12]}… != actual {actual[:12]}… "
                "(logo changed on disk; re-pin after founder confirmation)"
            )
        if not logo.get("updated"):
            warnings.append("logo.updated missing (pin sets it)")
        if not brand.get("business"):
            errors.append("brand.json missing business name")
    return {
        "slug": slug,
        "brand_dir": str(bdir),
        "business": brand.get("business"),
        "logo_primary": logo.get("primary") if isinstance(logo, dict) else None,
        "logo_path": str(logo_path) if logo_path else None,
        "logo_sha256": actual,
        "logo_updated": logo.get("updated") if isinstance(logo, dict) else None,
        "ok": not errors,
        "errors": errors,
        "warnings": warnings,
    }


def cmd_check(args):
    ref = Path(args.brand_reference)
    if args.all:
        if not ref.is_dir():
            print(f"FAIL brand-reference dir missing: {ref}")
            return 1
        slugs = sorted(
            d.name for d in ref.iterdir()
            if d.is_dir() and (d / "brand.json").is_file()
            and not d.name.startswith(("_", "demo-"))
        )
        if not slugs:
            print(f"FAIL no real brand folders found in {ref}")
            return 1
    else:
        if not args.slug:
            print("FAIL --slug required (or use --all)")
            return 1
        slugs = [args.slug]

    results = [check_brand(ref, s) for s in slugs]
    if args.json:
        print(json.dumps(results, indent=2, ensure_ascii=False))
    else:
        for r in results:
            status = "PASS" if r["ok"] else "FAIL"
            print(f"{status}  {r['slug']}  logo={r.get('logo_primary') or '-'}  sha256={ (r.get('logo_sha256') or '-')[:12] }  updated={r.get('logo_updated') or '-'}")
            for e in r["errors"]:
                print(f"  error: {e}")
            for w in r["warnings"]:
                print(f"  warning: {w}")
    return 0 if all(r["ok"] for r in results) else 1


def cmd_resolve(args):
    ref = Path(args.brand_reference)
    bdir, brand, err = load_brand(ref, args.slug)
    if err:
        print(err, file=sys.stderr)
        return 1
    path, logo, lerr = resolve_logo(bdir, brand)
    if lerr:
        print(lerr, file=sys.stderr)
        return 1
    actual = sha256(path)
    pinned = str(logo.get("sha256") or "").lower()
    if pinned and pinned != actual:
        print(f"logo hash mismatch for {args.slug}: re-pin after confirmation", file=sys.stderr)
        return 1
    print(path)
    return 0


def cmd_pin(args):
    ref = Path(args.brand_reference)
    bdir, brand, err = load_brand(ref, args.slug)
    if err:
        print(err, file=sys.stderr)
        return 1
    logo_in = Path(args.logo)
    candidates = [bdir / logo_in, bdir / "logo" / logo_in]
    path = next((p for p in candidates if p.is_file()), None)
    if not path:
        print(f"logo file not found inside brand folder: {args.logo}", file=sys.stderr)
        return 1
    bdir_r = bdir.resolve()
    path = path.resolve()
    try:
        rel = path.relative_to(bdir_r)
    except ValueError:
        print("logo must live inside the brand folder", file=sys.stderr)
        return 1
    date = args.date or datetime.date.today().isoformat()
    digest = sha256(path)
    logo = brand.get("logo") if isinstance(brand.get("logo"), dict) else {}
    logo.update({"primary": rel.as_posix(), "sha256": digest, "updated": date})
    brand["logo"] = logo
    (bdir / "brand.json").write_text(json.dumps(brand, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"PASS  pinned {args.slug} logo -> {rel.as_posix()}  sha256={digest[:12]}…  updated={date}")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("resolve"); r.add_argument("--brand-reference", required=True); r.add_argument("--slug", required=True); r.set_defaults(func=cmd_resolve)
    c = sub.add_parser("check"); c.add_argument("--brand-reference", required=True); c.add_argument("--slug"); c.add_argument("--all", action="store_true"); c.add_argument("--json", action="store_true"); c.set_defaults(func=cmd_check)
    p = sub.add_parser("pin"); p.add_argument("--brand-reference", required=True); p.add_argument("--slug", required=True); p.add_argument("--logo", required=True); p.add_argument("--date"); p.set_defaults(func=cmd_pin)
    args = ap.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())

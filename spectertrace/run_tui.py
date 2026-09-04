"""SpecterTrace Phase 2 — Terminal UI (TUI) entrypoint.

Run:  python run_tui.py [--email EMAIL] [--alias ALIAS]
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

# Ensure app package is importable
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from app.core.leakscan import check_breach
from app.core.aliashunter import search_alias
from app.core.anonymity import calculate_score


def format_breaches(breaches: list | None) -> str:
    if breaches is None:
        return "  ⚠  Lookup failed (network error or HIBP API key invalid)"
    if not breaches:
        return "  ✓  No breaches found (or HIBP_API_KEY not configured)"
    lines = [f"  Found {len(breaches)} breach(es):"]
    for b in breaches:
        name = b.get("Name", "Unknown")
        domain = b.get("Domain", "N/A")
        date = b.get("BreachDate", "N/A")
        desc = b.get("Description", "")[:80]
        lines.append(f"    • {name} ({domain}) — {date}")
        if desc:
            lines.append(f"      {desc}...")
    return "\n".join(lines)


def format_aliases(aliases: dict | None) -> str:
    if not aliases:
        return "  No alias provided or no platforms checked"
    lines = []
    for platform, result in aliases.items():
        if not isinstance(result, dict):
            lines.append(f"    {platform}: {result}")
            continue
        exists = result.get("exists")
        url = result.get("url", "")
        error = result.get("error")
        if exists is True:
            status = "✓ EXISTS"
        elif exists is False:
            status = "✗ Not found"
        else:
            status = f"? Unknown ({error})"
        lines.append(f"    {platform:10} {status}  →  {url}")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(
        prog="spectertrace",
        description="SpecterTrace Phase 2 — Digital Footprint Intelligence Engine (TUI)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python run_tui.py --email "target@example.com" --alias "targetuser"
  python run_tui.py --alias "elonmusk"
  python run_tui.py --email "test@gmail.com"
        """,
    )
    parser.add_argument("--email", "-e", help="Target email for breach lookup")
    parser.add_argument("--alias", "-a", help="Target username/alias for presence check")
    parser.add_argument("--json", action="store_true", help="Output raw JSON instead of formatted text")

    args = parser.parse_args()

    if not args.email and not args.alias:
        parser.print_help()
        return 1

    print("\n" + "=" * 60)
    print("  SpecterTrace Phase 2 — Digital Footprint Intelligence")
    print("=" * 60 + "\n")

    # --- Breach check ---
    if args.email:
        print(f"[+] Checking breaches for: {args.email}")
        breaches = check_breach(args.email)
        print(format_breaches(breaches))
        print()

    # --- Alias presence ---
    if args.alias:
        print(f"[+] Scanning alias presence for: {args.alias}")
        aliases = search_alias(args.alias)
        print(format_aliases(aliases))
        print()

    # --- Anonymity score ---
    print("[+] Calculating anonymity score...")
    score = calculate_score(
        breaches if args.email else [],
        aliases if args.alias else {},
        []  # social_profiles not implemented yet
    )
    bar = "█" * (score // 5) + "░" * (20 - score // 5)
    print(f"    Anonymity Score: {score}/100  [{bar}]")
    if score >= 80:
        print("    Status: HIGH — Hard to deanonymize")
    elif score >= 50:
        print("    Status: MEDIUM — Some exposure")
    else:
        print("    Status: LOW — Significant digital footprint")
    print()

    # --- JSON output if requested ---
    if args.json:
        import json
        out = {
            "email": args.email,
            "breaches": breaches if args.email else None,
            "alias": args.alias,
            "aliases": aliases if args.alias else None,
            "anonymity_score": score,
        }
        print(json.dumps(out, indent=2, default=str))

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
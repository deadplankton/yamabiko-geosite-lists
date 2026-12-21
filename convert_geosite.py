#!/usr/bin/env python3
"""Convert selected v2fly geosite categories to yamabiko list files.

The input is v2fly's generated dlc.dat_plain.yml, in which include: and
&affiliation relationships have already been resolved.  The output uses
Clash-style DOMAIN-SUFFIX / DOMAIN / DOMAIN-KEYWORD lines understood by
yamabiko's list parser.

Examples:
  python convert_geosite.py google-deepmind geolocation-cn
  python convert_geosite.py google@ads google@-ads --out-dir lists
"""

from __future__ import annotations

import argparse
import re
import sys
import urllib.request
from pathlib import Path

DEFAULT_SOURCE = (
    "https://github.com/v2fly/domain-list-community/"
    "releases/latest/download/dlc.dat_plain.yml"
)

NAME_RE = re.compile(r'^\s*-\s+name:\s+"([^"]+)"\s*$')
RULE_RE = re.compile(r'^\s*-\s+"([^"]+)"\s*$')


def parse_categories(text: str) -> dict[str, list[str]]:
    """Parse the simple, regular YAML shape emitted by domain-list-community."""
    categories: dict[str, list[str]] = {}
    current: str | None = None
    in_rules = False

    for line in text.splitlines():
        name_match = NAME_RE.match(line)
        if name_match:
            current = name_match.group(1)
            categories[current] = []
            in_rules = False
            continue
        if current is None:
            continue
        if line.strip() == "rules:":
            in_rules = True
            continue
        if in_rules:
            rule_match = RULE_RE.match(line)
            if rule_match:
                categories[current].append(rule_match.group(1))
    return categories


def split_category_spec(spec: str) -> tuple[str, list[str], list[str]]:
    """Return category, required attributes, excluded attributes.

    Accepted forms: google, google@ads, google@cn@-ads.
    """
    parts = spec.split("@")
    category = parts[0].strip()
    required: list[str] = []
    excluded: list[str] = []
    for attr in parts[1:]:
        attr = attr.strip()
        if not attr:
            continue
        if attr.startswith("-") or attr.startswith("!"):
            excluded.append(attr[1:])
        else:
            required.append(attr)
    return category, required, excluded


def convert_rule(rule: str, required: list[str], excluded: list[str]) -> str | None:
    """Convert one resolved v2fly rule, or return None if it must be dropped."""
    # Generated form is type:value, optionally followed by :@attr:@attr.
    # The value itself may contain ':' only in regexp rules; split once for
    # the type, then split attributes from the right-hand side.
    if ":" not in rule:
        return None
    kind, rest = rule.split(":", 1)

    pieces = rest.split(":@")
    value = pieces[0].strip()
    attrs = [piece.strip() for piece in pieces[1:] if piece.strip()]

    if any(attr not in attrs for attr in required):
        return None
    if any(attr in attrs for attr in excluded):
        return None

    if kind == "domain":
        return f"DOMAIN-SUFFIX,{value}"
    if kind == "full":
        # Yamabiko accepts DOMAIN in a list but treats it as a suffix match,
        # so exact-host semantics are widened.  This is intentional here;
        # dropping the rule would lose the domain entirely.
        return f"DOMAIN,{value}"
    if kind == "keyword":
        return f"DOMAIN-KEYWORD,{value}"
    if kind == "regexp":
        return None
    return None


def safe_filename(spec: str) -> str:
    # Keep geolocation-cn, geolocation-!cn and google@ads distinct.
    name = spec.replace("@", "_at_").replace("!", "_not_")
    return re.sub(r"[^A-Za-z0-9._-]+", "-", name).strip("-") + ".txt"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("categories", nargs="+", help="e.g. google-deepmind google@ads")
    parser.add_argument("--source", default=DEFAULT_SOURCE, help="dlc.dat_plain.yml URL or local path")
    parser.add_argument("--out-dir", default="lists", help="output directory")
    args = parser.parse_args()

    if args.source.startswith(("https://", "http://")):
        request = urllib.request.Request(
            args.source, headers={"User-Agent": "yamabiko-geosite-converter"}
        )
        with urllib.request.urlopen(request, timeout=60) as response:
            text = response.read().decode("utf-8")
    else:
        text = Path(args.source).read_text(encoding="utf-8")

    all_categories = parse_categories(text)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    failed = False
    for spec in args.categories:
        category, required, excluded = split_category_spec(spec)
        if category not in all_categories:
            print(f"ERROR: category not found: {category}", file=sys.stderr)
            failed = True
            continue

        converted: list[str] = []
        dropped = 0
        for rule in all_categories[category]:
            result = convert_rule(rule, required, excluded)
            if result is None:
                # Attribute-filtered rules are not really "dropped"; count
                # only regexp/unknown rules that matched the filter.
                if rule.startswith("regexp:"):
                    dropped += 1
                continue
            converted.append(result)

        converted = sorted(set(converted))
        output = out_dir / safe_filename(spec)
        header = [
            f"# Converted from v2fly geosite:{spec}",
            "# DOMAIN entries are suffix-matched by yamabiko; regexp rules are omitted.",
        ]
        output.write_text("\n".join(header + converted) + "\n", encoding="utf-8")
        print(f"{spec}: {len(converted)} rules -> {output} (regexp omitted: {dropped})")

    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())

"""Convert mingforge's line-oriented YAML payload. Fail closed on schema changes."""
import argparse
import ipaddress
import json
import re
from pathlib import Path

SOURCE = "https://raw.githubusercontent.com/mingforge/ios-rules/main/rule/Stash/AdBlock.yaml"

def split(text):
    groups = {name: {} for name in ("Domain", "Keyword", "IP")}
    total = None
    header = False
    count = 0
    for i, line in enumerate(text.splitlines(), 1):
        s = line.strip()
        if s.startswith("# TOTAL:"):
            total = int(s.split(":", 1)[1])
        if not s or s.startswith("#"):
            continue
        if s == "payload:" and not header:
            header = True
            continue
        if not header or not s.startswith("- "):
            raise ValueError(f"Unexpected YAML on line {i}")
        rule = s[2:].strip()
        if len(rule) >= 2 and rule[0] in ("'", '"') and rule.endswith(rule[0]):
            rule = rule[1:-1]
        kind, _, value = rule.partition(",")
        if not re.fullmatch(r"[a-zA-Z0-9_.:/-]+", value):
            raise ValueError(f"Invalid or unsupported value on line {i}")
        if kind in ("DOMAIN", "DOMAIN-SUFFIX"):
            if "/" in value or ":" in value or value.startswith(".") or ".." in value:
                raise ValueError(f"Unexpected domain on line {i}")
            key = ("+." if kind == "DOMAIN-SUFFIX" else "") + value
            group = "Domain"
        elif kind == "DOMAIN-KEYWORD":
            group, key = "Keyword", rule
        elif kind in ("IP-CIDR", "IP-CIDR6"):
            group = "IP"
            key = str(ipaddress.ip_network(value))
        else:
            raise ValueError(f"Unknown rule on line {i}: {kind}")
        groups[group][key] = None
        count += 1
    if count != total or not all(groups.values()):
        raise ValueError(f"Expected {total} entries, got {count}. All three groups required.")
    return groups

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    parser.add_argument("--out", type=Path, default=Path("rules"))
    args = parser.parse_args()
    groups = split(args.source.read_text(encoding="utf-8-sig"))
    args.out.mkdir(parents=True, exist_ok=True)
    for group, entries in groups.items():
        path = args.out / f"AdBlock-{group}.yaml"
        with path.open("w", encoding="utf-8", newline="\n") as out:
            out.write(f"# Source: {SOURCE}\n# Count: {len(entries)}\npayload:\n")
            for item in entries:
                out.write("  - " + json.dumps(item) + "\n")
        print(f"{path}: {len(entries)}")

if __name__ == "__main__":
    main()

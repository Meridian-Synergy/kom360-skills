#!/usr/bin/env python3
"""Checks that every Kom360 MCP tool named in the pack exists.

The reference list is scripts/mcp-tools.json, generated from kom360-api
(see scripts/gen_mcp_tools.py for the command that regenerates it).

A name counts as a tool name when it is written:
  - Kom360:tool_name (the convention of the skills);
  - snake_case followed by "(", as in propose_post_idea(revises: id);
  - between backticks and starting with the verb of a real tool (get_, propose_,
    record_, ...), as in `get_tasks_due` or `get_brief.task.daily_caps`: the
    part before the first "." or "(" must then be a tool. Field names and
    codes that share such a verb are listed in NOT_TOOLS.
Every SKILL.md must also cite the guide version of mcp-tools.json in its
metadata (kom360-guide).

Usage: python3 scripts/check_tool_names.py
Exit code 0 when every check passes, 1 otherwise. Needs PyYAML.
"""
import json
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
TOOLS_FILE = ROOT / "scripts" / "mcp-tools.json"

# Fields and codes of the Kom360 API that start like a tool but are not tools.
NOT_TOOLS = {
    "confirm_before",      # reserve_action answer: deadline of a human confirmation
    "request_changes",     # review_post decision
}
PLACEHOLDERS = {"tool_name", "nom_outil"}  # naming notes in the READMEs

PREFIXED_RE = re.compile(r"Kom360:([a-z_]+)")
CALL_RE = re.compile(r"(?<![\w.:])([a-z]+(?:_[a-z]+)+)\(")
TICK_RE = re.compile(r"`([a-z]+(?:_[a-z]+)+)(?=[`.(])")


def files() -> list:
    out = sorted((ROOT / "skills").rglob("*.md"))
    out += sorted((ROOT / "shared").glob("*.md"))
    out += sorted((ROOT / "references").glob("*.md")) if (ROOT / "references").is_dir() else []
    out += [ROOT / "README.md", ROOT / "README.fr.md"]
    return [p for p in out if p.is_file()]


def main() -> int:
    data = json.loads(TOOLS_FILE.read_text(encoding="utf-8"))
    tools = set(data["tools"])
    guide = data["guide_version"]
    verbs = {t.split("_", 1)[0] + "_" for t in tools}
    errors = []

    for md in files():
        rel = md.relative_to(ROOT)
        for i, line in enumerate(md.read_text(encoding="utf-8").splitlines(), 1):
            found = set(PREFIXED_RE.findall(line)) | set(CALL_RE.findall(line))
            found |= {n for n in TICK_RE.findall(line) if any(n.startswith(v) for v in verbs)}
            for name in sorted(found - tools - NOT_TOOLS - PLACEHOLDERS):
                errors.append(f"{rel}:{i}: {name!r} is not a Kom360 MCP tool (scripts/mcp-tools.json)")

    for skill_md in sorted((ROOT / "skills").glob("*/SKILL.md")):
        m = re.match(r"^---\n(.*?)\n---\n", skill_md.read_text(encoding="utf-8"), re.S)
        meta = (yaml.safe_load(m.group(1)) or {}).get("metadata", {}) if m else {}
        cited = meta.get("kom360-guide") if isinstance(meta, dict) else None
        if cited != guide:
            errors.append(f"{skill_md.relative_to(ROOT)}: metadata kom360-guide is {cited!r}, expected {guide!r}")

    for e in errors:
        print("FAIL", e)
    print(f"{len(tools)} Kom360 tools known (guide {guide}), {len(files())} files read, {len(errors)} problem(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())

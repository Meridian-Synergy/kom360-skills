#!/usr/bin/env python3
"""Writes scripts/mcp-tools.json from a local checkout of kom360-api.

The Kom360 API is not reachable from the CI, so the list of MCP tool names
(and the guide version the skills are written against) is kept in this
repository. Regenerate it whenever the Kom360 MCP server changes:

    python3 scripts/gen_mcp_tools.py /path/to/kom360-api

It reads TOOL_NAMES in src/mcp/tools.ts and GUIDE_VERSION in
src/mcp/onboarding.ts. Then run python3 scripts/check_tool_names.py.
"""
import json
import re
import sys
from pathlib import Path

OUT = Path(__file__).resolve().parent / "mcp-tools.json"


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    api = Path(sys.argv[1])
    tools_ts = (api / "src" / "mcp" / "tools.ts").read_text(encoding="utf-8")
    onboarding_ts = (api / "src" / "mcp" / "onboarding.ts").read_text(encoding="utf-8")

    m = re.search(r"export const TOOL_NAMES = \[(.*?)\] as const", tools_ts, re.S)
    if not m:
        print("TOOL_NAMES not found in src/mcp/tools.ts")
        return 1
    body = re.sub(r"//[^\n]*", "", m.group(1))
    tools = re.findall(r"'([a-z_]+)'", body)
    v = re.search(r"export const GUIDE_VERSION = '([^']+)'", onboarding_ts)
    if not tools or not v:
        print("tool names or GUIDE_VERSION not found")
        return 1
    if len(set(tools)) != len(tools):
        print("duplicate tool names in TOOL_NAMES")
        return 1

    data = {
        "source": "kom360-api, src/mcp/tools.ts (TOOL_NAMES) and src/mcp/onboarding.ts (GUIDE_VERSION)",
        "regenerate": "python3 scripts/gen_mcp_tools.py /path/to/kom360-api",
        "guide_version": v.group(1),
        "tools": sorted(tools),
    }
    OUT.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"{OUT.name}: {len(tools)} tools, guide {v.group(1)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Checks the Kom360 skills pack.

Rules come from the Agent Skills specification (agentskills.io/specification),
the Claude platform docs (agent-skills overview and best practices) and the
claude.ai help article on custom skills, all read on 2026-12-11. The stricter
value wins where they differ (description: 200 characters, see README).

Usage: python3 scripts/check_skills.py [--fix]
  --fix  rewrites the shared guardrails block of every SKILL.md from
         shared/guardrails.md, then checks.
Exit code 0 when every check passes, 1 otherwise. Needs PyYAML.
"""
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / "skills"
GUARDRAILS = ROOT / "shared" / "guardrails.md"

ALLOWED_KEYS = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
RESERVED = ("anthropic", "claude")
DESCRIPTION_MAX_SPEC = 1024
DESCRIPTION_MAX_CLAUDE_AI = 200
COMPATIBILITY_MAX = 500
BODY_MAX_LINES = 500
REFERENCE_TOC_FROM = 100

# The 26 tools of the Kom360 MCP server (kom360-api, src/mcp/server.ts, TOOL_NAMES).
KOM360_TOOLS = {
    "get_onboarding", "declare_instance", "start_job", "get_brief", "reserve_action", "record_action",
    "finish_job", "get_status", "propose_target", "record_audience", "report_incident",
    "submit_post", "get_revision_requests", "submit_post_revision", "get_publications_due",
    "record_publication", "review_post", "get_tasks_due", "propose_task", "record_post_metrics",
    "submit_finding", "request_media_preview_upload", "confirm_media_preview", "propose_rule",
    "propose_strategy_change", "propose_learning",
}

START = "<!-- kom360:guardrails:start -->"
END = "<!-- kom360:guardrails:end -->"
LINK_RE = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
TOOL_RE = re.compile(r"Kom360:([a-z_]+)")
RAW_PREFIX = "https://raw.githubusercontent.com/Meridian-Synergy/kom360-skills/main/"
NOD_MAX_CHARS = 20000
SHELL_FENCE_RE = re.compile(r"^\s*```(bash|sh|shell|console|powershell)\b", re.M | re.I)


def slug(heading: str) -> str:
    s = heading.strip().lower()
    s = re.sub(r"[^\w\- ]", "", s)
    return s.replace(" ", "-")


def anchors(path: Path) -> set:
    return {slug(m.group(1)) for m in re.finditer(r"^#+\s+(.*)$", path.read_text(encoding="utf-8"), re.M)}


def fix_guardrails(skill_md: Path, block: str) -> None:
    text = skill_md.read_text(encoding="utf-8")
    pattern = re.compile(re.escape(START) + r".*?" + re.escape(END), re.S)
    new = pattern.sub(START + "\n" + block.strip() + "\n" + END, text)
    skill_md.write_text(new, encoding="utf-8")


def check_skill(folder: Path, block: str) -> list:
    errors = []
    skill_md = folder / "SKILL.md"
    if not skill_md.is_file():
        return [f"{folder.name}: SKILL.md missing"]
    text = skill_md.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not m:
        return [f"{folder.name}: no YAML frontmatter"]
    try:
        fm = yaml.safe_load(m.group(1))
    except yaml.YAMLError as e:
        return [f"{folder.name}: invalid YAML: {e}"]
    if not isinstance(fm, dict):
        return [f"{folder.name}: frontmatter is not a mapping"]

    extra = set(fm) - ALLOWED_KEYS
    if extra:
        errors.append(f"{folder.name}: unexpected keys {sorted(extra)}")

    name = fm.get("name")
    if not isinstance(name, str) or not NAME_RE.match(name) or len(name) > 64:
        errors.append(f"{folder.name}: invalid name {name!r}")
    elif name != folder.name:
        errors.append(f"{folder.name}: name {name!r} does not match the folder")
    elif any(r in name for r in RESERVED):
        errors.append(f"{folder.name}: name contains a reserved word")

    desc = fm.get("description")
    if not isinstance(desc, str) or not desc.strip():
        errors.append(f"{folder.name}: description missing")
    else:
        if len(desc) > DESCRIPTION_MAX_SPEC:
            errors.append(f"{folder.name}: description over {DESCRIPTION_MAX_SPEC} characters")
        if len(desc) > DESCRIPTION_MAX_CLAUDE_AI:
            errors.append(f"{folder.name}: description is {len(desc)} characters, over {DESCRIPTION_MAX_CLAUDE_AI} (claude.ai help article)")
        if "<" in desc or ">" in desc:
            errors.append(f"{folder.name}: description contains angle brackets")
        if not re.search(r"\bUse (when|for|to)\b", desc):
            errors.append(f"{folder.name}: description does not say when to use the skill")

    comp = fm.get("compatibility")
    if comp is not None and (not isinstance(comp, str) or len(comp) > COMPATIBILITY_MAX):
        errors.append(f"{folder.name}: compatibility must be a string of at most {COMPATIBILITY_MAX} characters")
    meta = fm.get("metadata")
    if meta is not None and (not isinstance(meta, dict) or not all(isinstance(k, str) and isinstance(v, str) for k, v in meta.items())):
        errors.append(f"{folder.name}: metadata must map strings to strings")

    body_lines = text[m.end():].count("\n")
    if body_lines > BODY_MAX_LINES:
        errors.append(f"{folder.name}: SKILL.md body has {body_lines} lines (max {BODY_MAX_LINES})")

    # Shared guardrails block, identical everywhere.
    gm = re.search(re.escape(START) + r"\n(.*?)\n" + re.escape(END), text, re.S)
    if not gm or gm.group(1).strip() != block.strip():
        errors.append(f"{folder.name}: guardrails block differs from shared/guardrails.md (run with --fix)")

    # Every Kom360 tool named must exist.
    for md in folder.rglob("*.md"):
        for tool in TOOL_RE.findall(md.read_text(encoding="utf-8")):
            if tool not in KOM360_TOOLS and tool != "tool_name":  # placeholder in the naming note
                errors.append(f"{md.relative_to(ROOT)}: unknown Kom360 tool {tool!r}")

    # Nod (n8n Labs) imports SKILL.md alone: under 20,000 characters, no shell blocks.
    if len(text) > NOD_MAX_CHARS:
        errors.append(f"{folder.name}: SKILL.md is {len(text)} characters, over {NOD_MAX_CHARS} (Nod)")
    for lang in SHELL_FENCE_RE.findall(text):
        errors.append(f"{folder.name}: ```{lang} block in SKILL.md (Nod strips shell blocks)")

    # Links: targets exist, anchors exist, references one level deep.
    # SKILL.md links repository files by their raw address (Nod fetches SKILL.md only).
    for md in folder.rglob("*.md"):
        content = md.read_text(encoding="utf-8")
        for target in LINK_RE.findall(content):
            path_part, _, anchor = target.partition("#")
            if path_part.startswith(RAW_PREFIX):
                dest = (ROOT / path_part[len(RAW_PREFIX):]).resolve()
            elif re.match(r"^[a-z]+:", target):
                continue
            else:
                if md == skill_md and path_part:
                    errors.append(f"{md.relative_to(ROOT)}: relative link {target}; use {RAW_PREFIX}... (Nod fetches SKILL.md only)")
                dest = (md.parent / path_part).resolve() if path_part else md
            if not dest.exists():
                errors.append(f"{md.relative_to(ROOT)}: broken link {target}")
                continue
            if folder.resolve() not in dest.parents and dest != folder.resolve():
                errors.append(f"{md.relative_to(ROOT)}: link leaves the skill folder: {target}")
            if anchor and dest.suffix == ".md" and anchor not in anchors(dest):
                errors.append(f"{md.relative_to(ROOT)}: missing anchor #{anchor} in {path_part or md.name}")
            if md != skill_md and dest.suffix == ".md" and dest != md:
                errors.append(f"{md.relative_to(ROOT)}: reference links to another file ({target}); keep references one level deep")

    # Long reference files start with a table of contents.
    for ref in folder.rglob("*.md"):
        if ref == skill_md:
            continue
        lines = ref.read_text(encoding="utf-8").splitlines()
        if len(lines) > REFERENCE_TOC_FROM and not any(l.strip() == "## Contents" for l in lines[:20]):
            errors.append(f"{ref.relative_to(ROOT)}: over {REFERENCE_TOC_FROM} lines without a '## Contents' section")
    return errors


def check_dashes() -> list:
    """House rule: no em dash in any text of the pack."""
    errors = []
    for md in ROOT.rglob("*.md"):
        if ".git" in md.parts:
            continue
        for i, line in enumerate(md.read_text(encoding="utf-8").splitlines(), 1):
            if "—" in line:
                errors.append(f"{md.relative_to(ROOT)}:{i}: em dash")
    return errors


def main() -> int:
    block = GUARDRAILS.read_text(encoding="utf-8")
    folders = sorted(p for p in SKILLS.iterdir() if p.is_dir())
    if "--fix" in sys.argv:
        for f in folders:
            if (f / "SKILL.md").is_file():
                fix_guardrails(f / "SKILL.md", block)
    errors = []
    for f in folders:
        errors += check_skill(f, block)
    errors += check_dashes()
    if not folders:
        errors.append("no skill found under skills/")
    for e in errors:
        print("FAIL", e)
    print(f"{len(folders)} skills checked, {len(errors)} problem(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())

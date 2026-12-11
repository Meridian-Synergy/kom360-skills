# Contributing to Kom360 skills

Thanks for helping. Bug fixes and improvements are welcome.

## Before you open a pull request

1. Open an issue first for anything larger than a typo, so we can agree on the change.
2. Keep each skill grounded in the **real Kom360 MCP tools** (names, inputs, refusals). If a tool
   does not exist, do not invent it: open an issue instead.
3. Keep the shared guardrails intact (`shared/guardrails.md`): never bypass a refusal, respect
   emergency stops and read-only billing, never publish without human approval.
4. Use fictitious data only in examples (`example.org`).
5. Run the format check locally:

   ```bash
   python3 scripts/check_skills.py
   ```

## Pull requests

- One topic per pull request, with a clear title and a short description of what changed and why.
- The CI runs the format check; a maintainer reviews every pull request before merge.
- By contributing, you agree that your contribution is licensed under the MIT license of this
  repository.

## Security

Do not open a public issue for a security problem. See [SECURITY.md](SECURITY.md).

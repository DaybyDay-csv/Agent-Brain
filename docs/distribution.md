# Distribution channels

## Decision (2026-12-22)

Agent-Brain is distributed primarily as a **Git repository and GitHub Release archive**
(`git clone` / `git archive`). PyPI and other package registries are **not used at this stage**.

## Why not PyPI

Agent-Brain is a template repository plus scripts, not an installable Python library:

- `bin/*.py` are standalone CLIs that expect to live at the root of a Git checkout with
  `index.jsonl`, `brain/`, `global/` and `.github/` next to them. They import sibling modules by
  path (`bin/brain_registry.py`, `global/asistente/*.py`) rather than as a package.
- Users need the whole tree (templates, workflows, docs, examples, hooks), not a wheel. A PyPI
  wheel would install code without the template, creating a confusing half-install.
- `git archive` already provides a reproducible, dependency-free install with no account or
  credential requirement, and GitHub Releases attach the same changelog and tag.
- Adding a PyPI package would require restructuring into an importable package (`agent_brain/`),
  console entry points, version metadata and a release pipeline — useful only if a CLI-only
  install becomes a real user demand. Doing it now would add maintenance without removing friction.

Name check on 2026-12-22: `https://pypi.org/pypi/agent-brain/json` and
`https://pypi.org/pypi/agentbrain/json` returned HTTP 404 (no project registered at that time).
No account, token or publication was created.

## If a package is revisited later

Prerequisites before publishing (requires owner authorization for accounts/credentials):

1. Extract a proper Python package (`agent_brain/`) with `pyproject.toml`, semantic version from
   `CHANGELOG.md`, MIT license metadata and console scripts (`agent-brain`).
2. Decide what a pip install ships: CLI plus templates/docs as package data, or CLI only with a
   separate `agent-brain init` command that fetches/copies the template.
3. Add tests installing the built wheel in a clean environment and running the synthetic demo.
4. Configure Trusted Publishing via GitHub Actions OIDC (no long-lived token) and require green
   CI before release.
5. Keep GitHub Releases as the source of truth and mirror notes to PyPI.

Alternative channels considered: Homebrew tap (not warranted; no binary), npm (not applicable),
container image (not needed; stdlib only).

## Current installation commands

See [release.md](release.md):

```bash
git clone https://github.com/DaybyDay-csv/Agent-Brain.git
cd Agent-Brain
python3 examples/run-synthetic.py --target /tmp/agent-brain-demo
```

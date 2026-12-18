# Onboarding utilities

`python3 bin/doctor.py` checks local prerequisites and registry structure. It returns ready for a core installation even when optional publishing tools are absent; use `--require-publish` to require `gh` and Gitleaks. It never claims remote visibility or live integration health.

In a clean private checkout:

```bash
python3 bin/new-project.py demo 'Demo project' \
  --alias demo --workspace-key demo-workspace --activate --confirm-private
```

The command copies the template and atomically appends the registry. Without `--activate`, status is `proposed`. It does not commit, push or update portfolio automatically. Complete the documents, update `global/PORTFOLIO.md`, review the diff and publish explicitly. Do not run concurrent writers in one checkout. `--confirm-private` is an operator assertion, not a remote privacy check.

`python3 bin/brain.py` implements selection/read/log. `python3 examples/run-synthetic.py --target /tmp/agent-brain-demo` exercises all onboarding tools with two fictitious projects.

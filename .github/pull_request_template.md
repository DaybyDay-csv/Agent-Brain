## Summary

What problem does this change solve and why?

## Tests

- [ ] `python3 -m unittest discover -s global/asistente -p 'test_*.py' -v`
- [ ] `python3 bin/test_onboarding.py -v`
- [ ] `python3 bin/test_sync.py -v`
- [ ] `python3 bin/test_update.py -v`
- [ ] `python3 bin/test_distribution.py -v`
- [ ] `python3 examples/run-synthetic.py --target /tmp/agent-brain-demo` (new target)

## Security and privacy

- [ ] No credentials, personal data or real project records added
- [ ] Permissions / isolation / duplicate-run guards unchanged or strengthened
- [ ] Trust boundaries in `AGENTS.md` respected (evidence is not authority; models get no write tools)

# Onboarding utilities

Run `python3 bin/doctor.py` to check local prerequisites and registry structure. It does not check remote visibility or live integrations. Verify private visibility independently before adding data.

Run `python3 bin/new-project.py demo 'Demo project' --confirm-private` in a clean private checkout. The command creates a proposed project and registry entry, but does not commit, push or update portfolio automatically. Complete the documents, update portfolio, change status to active and review the diff before publishing. Do not run concurrently with other writers. The confirmation flag is an operator assertion, not a remote privacy check. These tools require Python 3.11+.

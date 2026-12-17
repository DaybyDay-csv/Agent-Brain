# Security audit

Status: in progress. Scope: public distribution and private operational instance.

## Findings

- High: synchronization previously trusted the configured push remote. Mitigation: require a single supported GitHub push URL and authenticated PRIVATE visibility before publishing. Test pending. This does not protect manual Git pushes or connector writes.
- High: secret scanning cannot identify all private project data. Require human review of outgoing commits and private repository access.
- Medium: project creation privacy flag is an operator assertion. Verify remote visibility independently.
- Medium: live bridge and webhook deployment require TLS, restricted network access, secret rotation and private state permissions.
- Medium: workflow dependencies use version tags; review immutable pinning and dependency provenance.
- Open: inspect complete public tree and history for private identifiers, review runtime provider boundaries and verify CI.

No real credentials or private project data are needed for audit tests. Do not claim production security until remaining checks are complete.

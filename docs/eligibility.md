# Claude for Open Source eligibility assessment

Assessed: 2026-12-22. Program page: <https://claude.com/contact-sales/claude-for-oss>.
Metrics collected from the GitHub API and local tooling; no paid API was used.

## Published criteria

The program lists five paths plus a discretionary path ("If you maintain something the ecosystem
quietly depends on, apply anyway and tell us about it"). A six-month Claude Ultra subscription
is granted to accepted applicants; eligibility is decided by Anthropic.

## Compliance matrix

| Path | Requirement | Observed | Met? | Evidence |
|---|---|---|---|---|
| 1. Maintainer/library author | ≥500 dependent repos, ≥100 dependent packages, or ≥200,000 combined monthly downloads | 0 dependent repos, 0 packages published, 0 downloads | No | Repo has 0 forks and is on no registry; PyPI `agent-brain` / `agentbrain` returned 404 on 2026-12-22 |
| 2. Core contributor | Listed committer/maintainer of a recognized foundation or language project | Not a maintainer of CPython, Rust, Node.js TSC, Apache PMC, CNCF, Kubernetes, Linux, Django, Rails or similar | No | GitHub account profile and public history |
| 3. Active contributor | ≥100 PRs merged into repos you do not own in the last 12 months | 0 merged PRs into external repositories | No | `gh search prs --author=DaybyDay-csv --merged` returns only own repositories |
| 4. Community builder | One repo with ≥20 unique external contributors with merged PRs in the last 12 months | 0 external contributors; 1 contributor total | No | `repos/DaybyDay-csv/Agent-Brain/contributors` returns only `DaybyDay-csv` |
| 5. Critical infrastructure | OpenSSF criticality score ≥ 0.4 | **0.14768** (partial: `-depsdev-disable`, no deps.dev signals; 0.13095 before the v0.2.0 release the same day) | No | Criticality Score dev build from `ossf/criticality_score` source, run 2026-12-22 |
| Discretionary | Maintainer of something the ecosystem quietly depends on | Project created 2026-12-16, public for 6 days, 0 stars/forks/dependents | Not plausible yet | Repo API metadata |
| General | Open source license | MIT License | Yes | `LICENSE` |

## Account and repository facts (2026-12-22)

- GitHub account `DaybyDay-csv`: created 2026-03-23, 16 public repositories, 0 followers.
- `DaybyDay-csv/Agent-Brain`: created 2026-12-16, MIT, Python, 0 stars, 0 forks, 1 contributor,
  releases `v0.1.0` and `v0.2.0` (both 2026-12-22), 3 open `good first issue` issues and 1 closed
  issue.
- OpenSSF Criticality Score details (partial run, `-depsdev-disable`, after v0.2.0):
  `default_score 0.14768`; legacy metrics: `contributor_count 1`, `commit_frequency 2.48`,
  `created_since 0`, `recent_release_count 2`, `updated_issues_count 0`, `org_count 0`,
  `github_mention_count 0`, `issue_comment_frequency 0`, `closed_issues_count 1`,
  `updated_since 0`. An earlier run the same day (before the release) scored `0.13095` with
  `recent_release_count 0`, `commit_frequency 2.27` and `closed_issues_count 0`.
- Distance to 0.4 threshold: **-0.25232**.

## Legitimate actions that would improve criticality and adoption

These are long-horizon, honest actions — no artificial stars, forks, downloads or PRs:

1. **Adoption**: publish the repository in relevant communities (see `community.md`), write a
   short technical post, and invite real users to try the offline demo and report feedback.
2. **Dependents**: make the CLI installable or embeddable (e.g. a documented Python package or
   template usage) so other projects can depend on it legitimately.
3. **Releases**: cut regular semantic releases with clear notes.
4. **Issues/PRs**: triage and respond to real issues; add `good first issue` labels; accept
   genuine external contributions. The created/closed counts and issue comments directly affect
   legacy criticality metrics.
5. **Ecosystem links**: document integrations with Claude Code, OpenCode/ZCode and agent tooling
   so the project is mentioned in real discussions/docs.
6. **Time**: `created_since` and `updated_since` are age-based; six days old scores zero.

## Application status (2026-12-22)

The maintainer submitted the Claude for Open Source application on 2026-12-22 under the
discretionary path, selecting `DaybyDay-csv/Agent-Brain`. The submission was made manually by the
maintainer in the official form; no automatic submission was performed by the agent. No response,
tracking ID or acceptance has been recorded in this repository yet. A recurring reminder to check
the email inbox was recorded in the private operational Brain (`global/WAITING-FOR.md` and
`brain/DaybyDay/OPERATIONS.md`). The factual assessment above remains the baseline for follow-up.

## Recommendation

**Do not submit the application now.** None of the five published thresholds is met, and the
discretionary route requires a project the ecosystem quietly depends on, which a six-day-old
repository with zero external usage does not evidence. Submitting now would likely be declined
and gives no benefit. Re-assess after real adoption (external users, issues, contributors,
dependent repositories) and after the criticality score grows; keep the drafted application
ready in the meantime.

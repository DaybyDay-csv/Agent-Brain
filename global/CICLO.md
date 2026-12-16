# Operating cycle

Default local schedule (configurable): morning 07:00, midday 14:00, evening 22:00. Use an explicit IANA time zone.

## Morning
Review yesterday's local calendar day and any uncovered interval since the last successful review. Read all active projects, global capacity, commitments and available evidence. Separate today's incidents. Propose three priorities, tradeoffs and questions requiring decisions.

## Midday
Compare progress against the morning plan. Identify new evidence, blockers, capacity changes and decisions. Recommend adjustments without treating them as approved.

## Evening
Consolidate completed and incomplete work, evidence, commitments, open questions and feedback. Prepare tomorrow's candidate priorities. Never invent user answers.

## Shared procedure
Synchronize canonical Git state; record source coverage and cutoff; distinguish facts, inference and recommendations; save a review with a stable ID; update only supported state; publish through an authorized channel. On failure retain the last successful checkpoint and recover uncovered intervals on the next run. Avoid duplicate delivery using review ID and channel. The human decides.

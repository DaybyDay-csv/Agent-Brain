# Runtime implementation plan

GitHub is durable memory; n8n orchestrates; a private transactional database holds run reservations, source checkpoints, delivery receipts and budget; a configurable AI provider analyzes evidence; a restricted writer applies approved changes. No desktop dependency. Use separate read and write credentials, private test and production environments, and synthetic first tests. Model receives only necessary sanitized data and never credentials or direct write tools.

Use a low-cost model for extraction and routine summaries; escalate only for complex prioritization or conflicting evidence. Set verified current provider prices, input/output caps and monthly budget before paid calls. Reserve worst-case cost atomically, reconcile actual usage, keep uncertain charges reserved, and stop at limit. No automatic top-ups. No default spending authorization.

See config.example.json, contracts.json, tareas.json and PRUEBAS.md. These are implementation contracts, not evidence of deployed services. The included n8n workflow is a safe schedule preview only.

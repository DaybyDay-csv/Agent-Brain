# n8n automation package

Import Brain-Cycles.json as an inactive workflow. It contains three schedule triggers and a safe preview node; it does not read private sources, call paid APIs, write GitHub or send messages. Set the workflow IANA time zone before activation. Test manually using synthetic data. Configure the adapters described in ../asistente/README.md before production. Do not activate alongside existing reports without a cutover plan.

## Production pipeline contract
Schedule → persistent unique run reservation → read private Brain at pinned SHA → collect authorized sources and checkpoints → reserve model budget → model analysis using common + phase prompt → validate output/evidence → persist review → authorized evening writer → optional transport. On missing access or budget, emit PARTIAL/basic report. No direct model tools or credentials. Store runtime state in a private database, not this public repository.

## Messaging
WhatsApp is optional. Validate eligibility, dedicated app, verified recipient, approved template, webhook signature and actual destination delivery in a test environment. Keep morning/evening delivery optional; midday chat-only by default. Reserve unique delivery ID before sending; unknown provider outcomes require reconciliation, not blind retry. Authenticate inbound sender and match quoted message, review ID and open question before accepting feedback. No WhatsApp workflow is enabled or supplied as a live integration; provider-specific wiring remains to be implemented. Chat output is the fallback where available; do not assume n8n can inject messages into ChatGPT chats.

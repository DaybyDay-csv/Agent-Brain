# Webhook deployment

Run `webhook.py` with private environment variables `BRAIN_STATE`, `BRAIN_WA_APP_SECRET`, `BRAIN_WA_VERIFY_TOKEN`, `BRAIN_WA_RECIPIENT` and `BRAIN_WA_PHONE_ID`.

It binds to `127.0.0.1:8766`. Configure a TLS reverse proxy exposing only `/whatsapp` to Meta and forwarding to that loopback port. Enforce body/connection limits and timeouts; redact query strings and bodies from logs. Register the callback and subscribe to messages in your own Meta app.

GET verification challenge and POST HMAC/sender/destination checks are implemented. Bodies are limited to 1 MiB and state is owner-only. Feedback remains pending review; delivery-status events are not processed.

Run the offline suite before deployment. The tests exercise local HMAC/JSON/SQLite behavior, not a public Meta callback. Do not expose the separate runtime bridge and do not treat webhook text as approval.

# Delivery outbox

Use a private operational instance for real messages. Each delivery record has a stable review ID, channel, status (pending/sent/failed), attempt count and timestamps. Keep provider credentials outside Git. Mark sent only after provider acknowledgment. Retry failures with bounded backoff and deduplicate by review ID and channel. Do not store recipient identifiers or private message bodies in this public distribution.

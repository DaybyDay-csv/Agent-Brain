# Runtime bridge

Run `serve.py` on the same host/network namespace as n8n:

```bash
export BRAIN_BRIDGE_TOKEN='a-random-secret-with-at-least-32-characters'
export BRAIN_CONFIG=/private/config.json
export BRAIN_STATE=/private/runtime
python3 global/asistente/serve.py
```

The server binds to `127.0.0.1:8765` and accepts only authenticated POST routes `/review/morning`, `/review/midday` and `/review/evening`. It synchronizes before running and returns the runtime report. It exposes no writer or transport route.

Configure `Brain-Cycles-Bridge.json` with a protected Header Auth credential. Set the HTTP timeout above 240 seconds and disable automatic retries. A duplicate run returns HTTP 409; sync/runtime availability failures return 503. Inspect the stored report before retrying.

The evidence validator is wired into runtime. Reference checks still do not prove semantic truth.

For containers, `127.0.0.1` refers to each container itself. Use a separately secured private deployment with TLS and network controls rather than publishing this server. The loopback implementation is not an internet-ready ingress.

`test_bridge.py` verifies real loopback HTTP authentication, a simulated review and duplicate rejection. It does not certify an actual n8n installation or live deployment.

"""Verify Meta webhook signature and store allowlisted inbound text for human review."""
import hashlib,hmac,json,sqlite3
def ingest(db,raw,signature,secret,allowed_sender,phone_id):
    if not secret or not allowed_sender or not phone_id: raise ValueError("Missing configuration")
    expected="sha256="+hmac.new(secret.encode(),raw,hashlib.sha256).hexdigest()
    if not hmac.compare_digest(expected,signature): raise ValueError("Invalid signature")
    if len(raw)>1048576: raise ValueError("Payload too large")
    data=json.loads(raw)
    db.execute("CREATE TABLE IF NOT EXISTS feedback(id TEXT PRIMARY KEY,received TEXT,body TEXT,status TEXT)")
    count=0
    with db:
        for entry in data.get("entry",[]):
            for change in entry.get("changes",[]):
                value=change.get("value",{})
                if value.get("metadata",{}).get("phone_number_id")!=phone_id: continue
                for msg in value.get("messages",[]):
                    if msg.get("from")!=allowed_sender or msg.get("type")!="text": continue
                    body=msg["text"]["body"]
                    if not isinstance(body,str) or len(body)>4096: continue
                    count+=db.execute("INSERT OR IGNORE INTO feedback VALUES (?,?,?,'pending_review')",(msg["id"],msg["timestamp"],body)).rowcount
    return count

"""Explicit WhatsApp template delivery; no automatic retries."""
import argparse, json, os, pathlib, sqlite3, urllib.request, re
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--state",required=True)
    p.add_argument("--review",required=True)
    p.add_argument("--approve",required=True)
    a=p.parse_args()
    if a.approve!=a.review or not re.fullmatch(r"\d{4}-\d{2}-\d{2}-(morning|midday|evening)",a.review): raise SystemExit("Explicit approval required")
    if os.environ.get("BRAIN_SEND_ENABLED")!="true": raise SystemExit("Sending disabled")
    state=pathlib.Path(a.state).resolve()
    if state.is_relative_to(pathlib.Path(__file__).resolve().parents[2]): raise SystemExit("Private state required")
    db=sqlite3.connect(state/"runtime.sqlite")
    row=db.execute("SELECT report FROM runs WHERE id=? AND status='finished'",(a.review,)).fetchone()
    if not row: raise SystemExit("Unknown review")
    phone=os.environ["BRAIN_WA_PHONE_ID"]
    recipient=os.environ["BRAIN_WA_RECIPIENT"]
    version=os.environ["BRAIN_WA_GRAPH_VERSION"]
    if not re.fullmatch(r"\d+",phone) or not re.fullmatch(r"\d{7,15}",recipient) or not re.fullmatch(r"v\d+\.\d+",version): raise SystemExit("Invalid transport configuration")
    payload={"messaging_product":"whatsapp","to":recipient,"type":"template","template":{"name":os.environ["BRAIN_WA_TEMPLATE"],"language":{"code":os.environ["BRAIN_WA_LANGUAGE"]},"components":[{"type":"body","parameters":[{"type":"text","text":a.review}]}]}}
    db.execute("CREATE TABLE IF NOT EXISTS deliveries(id TEXT PRIMARY KEY,status TEXT,provider_id TEXT)")
    with db:
        if not db.execute("INSERT OR IGNORE INTO deliveries VALUES (?, 'reserved', NULL)",(a.review,)).rowcount: raise SystemExit("Already reserved; inspect delivery")
    try:
        req=urllib.request.Request("https://graph.facebook.com/"+version+"/"+phone+"/messages",data=json.dumps(payload).encode(),headers={"Authorization":"Bearer "+os.environ["BRAIN_WA_TOKEN"],"Content-Type":"application/json"})
        with urllib.request.urlopen(req,timeout=30) as response: result=json.load(response)
        provider_id=result["messages"][0]["id"]
        with db: db.execute("UPDATE deliveries SET status='accepted',provider_id=? WHERE id=?",(provider_id,a.review))
    except Exception:
        with db: db.execute("UPDATE deliveries SET status='uncertain' WHERE id=?",(a.review,))
        raise SystemExit("Delivery uncertain; do not retry automatically")
    print("Provider accepted notification; delivery not confirmed")
if __name__=="__main__": main()

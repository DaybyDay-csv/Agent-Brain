"""Link inbound feedback to a known review without interpreting it as approval."""
import argparse,json,pathlib,re,sqlite3
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--state",required=True)
    p.add_argument("--message",required=True)
    p.add_argument("--review",required=True)
    a=p.parse_args()
    state=pathlib.Path(a.state).resolve()
    if state.is_relative_to(pathlib.Path(__file__).resolve().parents[2]): raise SystemExit("Private state required")
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}-(morning|midday|evening)",a.review): raise SystemExit("Invalid review ID")
    db=sqlite3.connect(state/"runtime.sqlite")
    db.execute("CREATE TABLE IF NOT EXISTS feedback_links(message_id TEXT PRIMARY KEY,review_id TEXT NOT NULL)")
    with db:
        db.execute("BEGIN IMMEDIATE")
        msg=db.execute("SELECT body,status FROM feedback WHERE id=?",(a.message,)).fetchone()
        review=db.execute("SELECT report FROM runs WHERE id=? AND status='finished'",(a.review,)).fetchone()
        if not msg or not review or not review[0]: raise SystemExit("Unknown message or review")
        if msg[1]!="pending_review": raise SystemExit("Message already processed")
        db.execute("INSERT INTO feedback_links VALUES (?,?)",(a.message,a.review))
        db.execute("UPDATE feedback SET status='linked_pending_decision' WHERE id=?",(a.message,))
    print(json.dumps({"message_id":a.message,"review_id":a.review,"status":"linked_pending_decision","approved":False}))
if __name__=="__main__": main()

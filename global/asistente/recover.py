"""Offline operator recovery. Stop all workers before use."""
import argparse,pathlib,sqlite3,re,json
def abandon(db,rid):
    with db:
        db.execute("BEGIN IMMEDIATE")
        row=db.execute("SELECT status FROM runs WHERE id=?",(rid,)).fetchone()
        if row!=("reserved",): raise ValueError("Only reserved runs can be abandoned")
        db.execute("UPDATE runs SET status='abandoned',report=? WHERE id=?",(json.dumps({"review_id":rid,"status":"abandoned","coverage":"PARTIAL"}),rid))
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--state",required=True)
    p.add_argument("--review",required=True)
    p.add_argument("--confirm-workers-stopped",action="store_true")
    a=p.parse_args()
    if not a.confirm_workers_stopped: raise SystemExit("Stop all workers first")
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}-(morning|midday|evening)",a.review): raise SystemExit("Invalid review")
    state=pathlib.Path(a.state).resolve()
    if state.is_relative_to(pathlib.Path(__file__).resolve().parents[2]): raise SystemExit("Private state required")
    with sqlite3.connect((state/"runtime.sqlite").as_uri()+"?mode=rw",uri=True) as db: abandon(db,a.review)
    print("Abandoned; reservation retained; no retry authorized")
if __name__=="__main__": main()

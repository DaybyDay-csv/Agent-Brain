"""Prepare an explicitly approved local review commit. Never push."""
import argparse, json, pathlib, re, subprocess
ROOT=pathlib.Path(__file__).resolve().parents[2]
def git(*args):
    return subprocess.check_output(["git","-C",str(ROOT),*args],text=True).strip()
def main():
    p=argparse.ArgumentParser()
    p.add_argument("proposal")
    p.add_argument("--approve",required=True)
    a=p.parse_args()
    data=json.loads(pathlib.Path(a.proposal).read_text())
    rid=data["review_id"]
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}-evening",rid) or a.approve!=rid: raise SystemExit("Explicit evening approval required")
    if git("status","--porcelain"): raise SystemExit("Clean checkout required")
    if git("rev-parse","HEAD")!=data["brain_sha"]: raise SystemExit("Revision changed; regenerate proposal")
    if data.get("coverage")!="VERIFIED": raise SystemExit("Only verified reviews accepted by this prototype")
    path=ROOT/"global/DAILY"/(rid[:10]+".md")
    if path.exists(): raise SystemExit("Existing daily review; reconcile manually")
    if path.parent.resolve()!=ROOT/"global/DAILY": raise SystemExit("Unsafe destination")
    body=data["approved_markdown"]
    if not isinstance(body,str) or not body.strip(): raise SystemExit("Empty review")
    with path.open("x",encoding="utf-8") as f: f.write(body.rstrip()+"\n")
    print("Draft created:",path.relative_to(ROOT))
    print("Review privacy and diff, commit explicitly, then use brain-sync.sh publish.")
if __name__=="__main__": main()

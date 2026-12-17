"""Register a project in a private operational checkout. Never commit or push."""
import argparse,json,pathlib,re,shutil,subprocess
ROOT=pathlib.Path(__file__).resolve().parents[1]
def main():
    p=argparse.ArgumentParser()
    p.add_argument("id")
    p.add_argument("name")
    p.add_argument("--confirm-private",action="store_true")
    a=p.parse_args()
    if not a.confirm_private: p.error("Verify private repository visibility first")
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,63}",a.id): p.error("Invalid project ID")
    if not a.name.strip() or any(ord(c)<32 for c in a.name): p.error("Invalid name")
    if subprocess.check_output(["git","-C",str(ROOT),"status","--porcelain"],text=True).strip(): p.error("Clean checkout required")
    registry=ROOT/"index.jsonl"
    original=registry.read_text()
    entries=[json.loads(line) for line in original.splitlines() if line.strip()]
    target=ROOT/"brain"/a.id
    if target.exists() or any(e["id"]==a.id for e in entries): p.error("Project already exists")
    if any(a.name.casefold() in [e["name"].casefold(),e["id"].casefold(),*[x.casefold() for x in e.get("aliases",[])]] for e in entries): p.error("Ambiguous name")
    shutil.copytree(ROOT/"brain/_template",target)
    try:
        with registry.open("a",encoding="utf-8") as f:
            f.write(("" if not original or original.endswith("\n") else "\n")+json.dumps({"id":a.id,"name":a.name,"path":"brain/"+a.id,"status":"proposed"},ensure_ascii=False)+"\n")
    except Exception:
        shutil.rmtree(target)
        raise
    print("Project created as proposed. Fill documents, update global/PORTFOLIO.md, review registry, activate and commit explicitly.")
if __name__=="__main__": main()

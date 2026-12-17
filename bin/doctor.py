"""Read-only local installation checks; no credentials or remote calls."""
import pathlib,shutil,sys,json,subprocess
ROOT=pathlib.Path(__file__).resolve().parents[1]
def main():
    checks={x:bool(shutil.which(x)) for x in ("git","bash","gitleaks")}
    checks["python_3_11"]=sys.version_info>=(3,11)
    checks["registry"]=False
    try:
        entries=[json.loads(l) for l in (ROOT/"index.jsonl").read_text().splitlines() if l.strip()]
        ids=[e["id"] for e in entries]
        checks["registry"]=len(ids)==len(set(ids)) and all(e["path"]=="brain/"+e["id"] and (ROOT/e["path"]/"_index.md").is_file() and (ROOT/e["path"]).resolve().is_relative_to(ROOT/"brain") for e in entries)
    except (OSError,ValueError,KeyError,TypeError): pass
    checks["template"]=(ROOT/"brain/_template/_index.md").is_file()
    checks["git_checkout"]=subprocess.run(["git","-C",str(ROOT),"rev-parse","--is-inside-work-tree"],capture_output=True).returncode==0 if checks["git"] else False
    print(json.dumps({"checks":checks,"private_visibility":"manual verification required","live_integrations":"not checked"},indent=2))
    return 0 if all(checks.values()) else 1
if __name__=="__main__": sys.exit(main())

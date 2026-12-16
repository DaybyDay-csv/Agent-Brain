"""Read authorized, published session evidence from a pinned Git revision."""
import json, re, subprocess
def collect(root,sha,entries):
    if not re.fullmatch(r"[0-9a-f]{40,64}",sha): raise ValueError("Invalid revision")
    def git(*args): return subprocess.check_output(["git","-C",str(root),*args])
    catalog={}
    for e in entries:
        if e["status"]!="active": continue
        pid=e["id"]
        if not re.fullmatch(r"[a-z0-9][a-z0-9-]*",pid) or e["path"]!="brain/"+pid: raise ValueError("Invalid project")
        prefix=e["path"]+"/log/"
        paths=git("ls-tree","-r","--name-only","-z",sha,"--",prefix).decode().split("\0")
        for path in paths:
            if not path.startswith(prefix) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}-[A-Za-z0-9_-]+\.md",path[len(prefix):]): continue
            raw=git("show",sha+":"+path)
            if len(raw)>65536: raise ValueError("Oversized log; review manually")
            eid=sha+":"+path
            catalog[eid]={"project_id":pid,"path":path,"revision":sha,"text":raw.decode("utf-8"),"date_hint":path[len(prefix):][:10]}
    return catalog

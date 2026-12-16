"""Import explicitly authorized local JSON evidence snapshots; no network access."""
import json,pathlib,re,datetime
def load(directory,allowed_projects,allowed_sources):
    root=pathlib.Path(directory).resolve()
    catalog={}
    for path in sorted(root.glob("*.json")):
        if path.is_symlink() or path.stat().st_size>1048576: raise ValueError("Unsafe snapshot")
        data=json.loads(path.read_text(encoding="utf-8"))
        if data["source"] not in allowed_sources: raise ValueError("Unauthorized source")
        for item in data["items"]:
            pid=item["project_id"]
            if pid not in allowed_projects: raise ValueError("Unknown project")
            ident=item["id"]
            if not re.fullmatch(r"[A-Za-z0-9_-]{1,128}",ident): raise ValueError("Invalid evidence ID")
            timestamp=datetime.datetime.fromisoformat(item["observed_at"])
            if timestamp.tzinfo is None: raise ValueError("Timezone required")
            key="external:"+data["source"]+":"+ident
            if key in catalog: raise ValueError("Duplicate evidence")
            if not isinstance(item["text"],str) or len(item["text"])>65536: raise ValueError("Invalid text")
            catalog[key]={"project_id":pid,"text":item["text"],"observed_at":timestamp.isoformat(),"source":data["source"],"verification":"imported_unverified"}
    return catalog

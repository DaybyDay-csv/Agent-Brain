"""Validate structured model claims against a trusted evidence catalog."""
def validate(report, catalog, project_ids):
    if not isinstance(report,dict): raise ValueError("Report must be object")
    if set(report)-{"facts","recommendations","questions"}: raise ValueError("Unknown fields")
    for key in ("facts","recommendations","questions"):
        if not isinstance(report.get(key),list): raise ValueError("Missing list: "+key)
    for fact in report["facts"]:
        if fact.get("project_id") not in project_ids: raise ValueError("Unknown project")
        refs=fact.get("evidence_ids")
        if not isinstance(refs,list) or not refs: raise ValueError("Missing evidence")
        for ref in refs:
            if ref not in catalog or catalog[ref]["project_id"]!=fact["project_id"]: raise ValueError("Invalid evidence reference")
        if not isinstance(fact.get("text"),str) or not fact["text"].strip(): raise ValueError("Missing claim")
    for key in ("recommendations","questions"):
        for item in report[key]:
            if item.get("project_id") not in project_ids or not isinstance(item.get("text"),str): raise ValueError("Invalid proposal")
            if item.get("approved"): raise ValueError("Model cannot approve")
    return {"reference_validation":"passed","semantic_validation":"human_review_required","report":report}

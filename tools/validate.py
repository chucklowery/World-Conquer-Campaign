from pathlib import Path
import json, re, sys
root = Path(__file__).resolve().parents[1]
errors=[]
for p in root.rglob("*.json"):
    try: json.loads(p.read_text(encoding="utf-8"))
    except Exception as e: errors.append(f"{p}: {e}")
reg=json.loads((root/"registry.json").read_text(encoding="utf-8"))["artifacts"]
ids=[a["id"] for a in reg]
if len(ids)!=len(set(ids)): errors.append("Duplicate artifact ID")
for a in reg:
    if not (root/a["path"]).is_file(): errors.append("Missing artifact "+a["path"])
    if a["status"] not in {"Draft","In Review","Approved","Locked","Superseded"}: errors.append("Invalid status "+a["id"])
    if a["status"] in {"Approved","Locked"} and not a.get("approval"): errors.append("Missing approval "+a["id"])
    for ref in a["references"]:
        if ref not in ids: errors.append("Unknown reference "+ref)
    if a["type"]=="mission":
        p=(root/a["path"]).parent/"gameplay.json"
        if not p.is_file(): errors.append("Missing gameplay "+a["id"]); continue
        g=json.loads(p.read_text())
        if g["id"]!=a["id"] or g["campaign_id"] not in a["references"]: errors.append("Mission metadata mismatch "+a["id"])
for p in root.rglob("*.md"):
    for link in re.findall(r"\]\(([^)]+)\)",p.read_text(encoding="utf-8")):
        if "://" in link or link.startswith("#") or link.startswith("mailto:"): continue
        path=link.split("#")[0]
        if path and not (p.parent/path).exists(): errors.append(f"Broken link {p}: {link}")
qa=(root/"decisions/C1-world-building-qa.md").read_text()
questions=re.findall(r"^## C1-Q(\d{2,3}) —",qa,re.M)
if questions!=[f"{i:02}" for i in range(1,133)]: errors.append("C1 Q&A sequence incomplete")
c2qa=(root/"decisions/C2-character-development-qa.md").read_text(encoding="utf-8")
c2_questions=re.findall(r"^## C2-Q(\d{3}) —",c2qa,re.M)
if c2_questions!=[f"{i:03}" for i in range(1,15)]: errors.append("C2 Q&A sequence incomplete")
for a in json.loads((root/"assets/provenance.json").read_text())["assets"]:
    if not all(a.get(k) for k in ("id","source","creator","permissions")): errors.append("Incomplete provenance")
if errors:
    print("\n".join(errors)); sys.exit(1)
print(f"Validated {len(reg)} registered artifacts, {len(questions)} C1 decisions, {len(c2_questions)} C2 decisions and local links")

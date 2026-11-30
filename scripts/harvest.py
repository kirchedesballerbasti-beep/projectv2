#!/usr/bin/env python3
"""Deterministic, provenance-first Markdown corpus harvester (stdlib only)."""
from __future__ import annotations
import argparse, hashlib, html, json, re
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import unquote

SKIP_DIRS={".git","data/generated","__pycache__"}
LINK_RE=re.compile(r"!?(\[[^\]]*\])\(([^)]+)\)")
HEADING_RE=re.compile(r"^(#{1,6})\s+(.+?)\s*#*\s*$")
VERSION_RE=re.compile(r"\b\d+\.\d+\.\d+(?:[-+][0-9A-Za-z.-]+)?\b")
def sha(s): return hashlib.sha256(s.encode("utf-8")).hexdigest()
def slug(s):
    s=re.sub(r"<[^>]+>","",s.lower())
    s=re.sub(r"[`*_~]","",s)
    s=re.sub(r"[^\w -]","",s,flags=re.UNICODE)
    return re.sub(r"\s+","-",s.strip())
def clean_cell(s):
    return re.sub(r"\s+"," ",html.unescape(s.replace("`","").replace("<br>"," "))).strip()
def write_jsonl(path, records):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("w",encoding="utf-8",newline="\n") as f:
        for record in records: f.write(json.dumps(record,ensure_ascii=False,sort_keys=True)+"\n")
def parse_table(lines,start):
    header=[clean_cell(x) for x in lines[start].strip().strip("|").split("|")]
    rows=[]; i=start+2
    while i<len(lines) and lines[i].strip().startswith("|"):
        cells=[clean_cell(x) for x in lines[i].strip().strip("|").split("|")]
        if any(cells): rows.append((i+1,cells))
        i+=1
    return header,rows,i
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--root",default="."); p.add_argument("--out",default="data/generated")
    a=p.parse_args(); root=Path(a.root).resolve(); out=(root/a.out).resolve()
    files=sorted(x for x in root.rglob("*.md") if not any(part in SKIP_DIRS for part in x.relative_to(root).parts) and out not in x.parents)
    docs=[]; sections=[]; links=[]; tables=[]; code=[]; apis=[]; versions=[]; dup=defaultdict(list); unresolved=[]
    for file in files:
        rel=file.relative_to(root).as_posix(); text=file.read_text(encoding="utf-8",errors="replace"); lines=text.splitlines()
        digest=sha(text); dup[digest].append(rel)
        stack=[]; doc_heads=[]; table_no=0; code_no=0; active_api=None; api_fields={}
        title=next((m.group(2).strip() for line in lines if (m:=HEADING_RE.match(line)) and len(m.group(1))==1),"")
        for n,line in enumerate(lines,1):
            m=HEADING_RE.match(line)
            if m:
                level=len(m.group(1)); heading=m.group(2).strip().strip("`")
                stack=[x for x in stack if x["level"]<level]
                stack.append({"level":level,"title":heading})
                anchor=slug(heading)
                sec_id=rel+"#"+anchor
                sections.append({"record_id":sec_id,"source_path":rel,"source_sha256":digest,"source_line":n,"level":level,"heading":heading,"anchor":anchor,"parent_path":[x["title"] for x in stack[:-1]]})
                doc_heads.append({"level":level,"heading":heading,"line":n,"anchor":anchor})
                if file.name.lower()=="apis.md" and level>=3 and "api" in heading.lower():
                    active_api=heading; api_fields={}
            lm=LINK_RE.finditer(line)
            for x in lm:
                raw=x.group(2).strip().split()[0].strip("<>")
                target=raw.split("#",1)[0]
                external=bool(re.match(r"^(https?:|mailto:|data:|//)",raw,re.I))
                links.append({"record_id":f"{rel}:link:{n}:{x.start()}","source_path":rel,"source_sha256":digest,"source_line":n,"label":x.group(1).strip("[]"),"target":raw,"kind":"external" if external else "local","anchor":raw.split("#",1)[1] if "#" in raw else None})
            if line.strip().startswith("|") and n<len(lines) and re.match(r"^\s*\|?\s*:?-{3,}",lines[n].strip()):
                table_no+=1; header,rows,end=parse_table(lines,n-1)
                for row_line,cells in rows:
                    tables.append({"record_id":f"{rel}:table:{table_no}:row:{row_line}","source_path":rel,"source_sha256":digest,"source_line":row_line,"table_number":table_no,"heading_path":[x["title"] for x in stack],"headers":header,"cells":cells})
                    if rel=="apis.md" and active_api and len(header)==2 and len(cells)>=2:
                        key=clean_cell(cells[0]).lower()
                        if key and key not in {"name"} and cells[1].strip(): api_fields[key]=clean_cell(cells[1])
                n=end
            if line.strip().startswith("```"):
                lang=line.strip()[3:].strip().split()[0] if line.strip()[3:].strip() else "plain"
                code_no+=1; block=[]; start=n; i=n
                while i<len(lines) and not lines[i].strip().startswith("```"):
                    block.append(lines[i]); i+=1
                raw="\n".join(block)
                code.append({"record_id":f"{rel}:code:{code_no}","source_path":rel,"source_sha256":digest,"source_line":start,"language":lang,"bytes":len(raw.encode()),"sha256":sha(raw),"line_count":len(block),"content_included":False})
            if rel in {"updates.md","migrations.md","migrations-manual.md","migrations-automated.md","migrations-manual-archive.md","migrations-automated-archive.md"}:
                for v in VERSION_RE.findall(line):
                    versions.append({"record_id":f"{rel}:version:{n}:{v}","source_path":rel,"source_sha256":digest,"source_line":n,"version":v})
        if rel=="apis.md":
            for k,v in api_fields.items(): pass
            # Re-scan API headings and their adjacent tables to make records robust to non-API sections.
            for idx,line in enumerate(lines):
                m=HEADING_RE.match(line)
                if not m or len(m.group(1))<3 or "api" not in m.group(2).lower(): continue
                heading=m.group(2).strip(); fields={}
                j=idx+1
                while j<len(lines):
                    hm=HEADING_RE.match(lines[j])
                    if hm and len(hm.group(1))<=len(m.group(1)): break
                    if lines[j].strip().startswith("|") and j+1<len(lines) and re.match(r"^\s*\|?\s*:?-{3,}",lines[j+1].strip()):
                        h,rs,end=parse_table(lines,j)
                        if len(h)==2:
                            for _,cells in rs:
                                if len(cells)>=2 and clean_cell(cells[0]): fields[clean_cell(cells[0]).lower()]=clean_cell(cells[1])
                        j=end; continue
                    j+=1
                if fields:
                    apis.append({"record_id":rel+"#api-"+slug(heading),"source_path":rel,"source_sha256":digest,"source_line":idx+1,"api_name":fields.get("name",heading),"section":heading,"fields":fields})
        docs.append({"record_id":rel,"record_type":"document","source_path":rel,"source_sha256":digest,"title":title,"bytes":file.stat().st_size,"word_count":len(re.findall(r"\b[\w'-]+\b",text,re.UNICODE)),"heading_count":len(doc_heads),"headings":doc_heads})
    for digest,paths in dup.items():
        if len(paths)>1:
            for path in paths: next(d for d in docs if d["source_path"]==path)["duplicate_group"]=digest
    # Check relative links against the local corpus; assets may intentionally be absent from Markdown-only snapshots.
    known={d["source_path"] for d in docs}
    for l in links:
        if l["kind"]=="local" and l["target"] and not l["target"].startswith("#"):
            target=unquote(l["target"].split("#",1)[0]); resolved=(Path(l["source_path"]).parent/target).as_posix()
            if target not in known and resolved not in known and not target.startswith("http"):
                unresolved.append({"source_path":l["source_path"],"line":l["source_line"],"target":target})
    component_path=root/"component-catalog.json"; components=[]
    if component_path.exists():
        try:
            catalog=json.loads(component_path.read_text(encoding="utf-8"))
            components=catalog.get("records",[])
        except (json.JSONDecodeError,AttributeError): pass
    for name,records in [("documents",docs),("sections",sections),("links",links),("tables",tables),("code_blocks",code),("api_records",apis),("version_mentions",versions),("components",components)]:
        write_jsonl(out/(name+".jsonl"),records)
    report={"schema_version":"1.0.0","documents":len(docs),"sections":len(sections),"links":len(links),"table_rows":len(tables),"code_blocks":len(code),"api_records":len(apis),"version_mentions":len(versions),"components":len(components),"exact_duplicate_groups":sum(len(v)>1 for v in dup.values()),"exact_duplicate_files":sum(len(v) for v in dup.values() if len(v)>1),"unresolved_local_link_candidates":len(unresolved),"unresolved_link_examples":unresolved[:100],"documents_without_h1":[d["source_path"] for d in docs if not d["title"]],"duplicate_groups":[v for v in dup.values() if len(v)>1]}
    (out/"quality_report.json").write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    print(json.dumps({k:v for k,v in report.items() if not k.endswith("examples") and k!="duplicate_groups"},indent=2))
if __name__=="__main__": main()

#!/usr/bin/env python3
"""Fetch official recruitment pages and build a conservative JSON feed.
This scanner discovers notices; it does not guarantee that every vacancy is found
or that eligibility can be conclusively inferred from unstructured notices.
"""
import json, re, hashlib, os, sys
from datetime import datetime, timezone
from urllib.parse import urljoin, urlparse
from pathlib import Path
import requests
from bs4 import BeautifulSoup

ROOT=Path(__file__).resolve().parents[1]
CONFIG=ROOT/"config/sources.json"; OUT=ROOT/"data/jobs.json"; SEEN=ROOT/"data/seen.json"
UA="GovtJobRadar/1.0 (+GitHub Actions; official recruitment link monitor)"
KEYWORDS=re.compile(r"(recruit|vacan|career|advertisement|notification|apply online|employment|post|job|result|engagement)",re.I)
def clean(s): return re.sub(r"\s+"," ",s or "").strip()
def digest(s): return hashlib.sha256(s.encode()).hexdigest()[:18]
def extract_date(text):
    # Deliberately conservative: only ISO dates are auto-populated. Other formats need review.
    m=re.search(r"\b(20\d{2})[-/](0[1-9]|1[0-2])[-/]([0-3]\d)\b",text)
    return f"{m.group(1)}-{m.group(2)}-{m.group(3)}" if m else None
def scan_source(src):
    found=[]; headers={"User-Agent":UA}
    try:
        resp=requests.get(src["url"],headers=headers,timeout=25);resp.raise_for_status()
        soup=BeautifulSoup(resp.text,"html.parser")
        for a in soup.select("a[href]"):
            title=clean(a.get_text(" ",strip=True)); href=urljoin(resp.url,a.get("href",""))
            if not title or len(title)<8 or not KEYWORDS.search(title): continue
            if urlparse(href).scheme not in ("http","https"): continue
            host=urlparse(src["url"]).hostname or ""
            target=urlparse(href).hostname or ""
            # Only accept same organisation domain or its subdomains.
            if not (target==host or target.endswith("."+host)): continue
            key=digest(src["name"]+"|"+href)
            found.append({"id":key,"organisation":src["name"],"post":title[:180],
              "source_url":src["url"],"notification_url":href if re.search(r"\.pdf($|\?)",href,re.I) else href,
              "application_url":None,"published_date":None,"closing_date":None,
              "total_vacancies":None,"sc_vacancies":None,"qualification":None,
              "salary":None,"salary_max":None,"age_limit":None,"selection_process":None,
              "employment_type":"Verify in official notification","location":"All India / verify notice",
              "application_status":"Check official notice","profile_match":False,
              "verification_note":"Discovered from an official organisation page. Qualification, category vacancies, dates and pay have not been independently extracted; verify the linked notice."})
        return found, None
    except Exception as e:
        return [], f"{src['name']}: {type(e).__name__}: {e}"
def main():
    cfg=json.loads(CONFIG.read_text()); old=json.loads(SEEN.read_text()) if SEEN.exists() else {"ids":[]}
    all_jobs=[]; errors=[]
    for src in cfg["sources"]:
        items,err=scan_source(src); all_jobs.extend(items)
        if err: errors.append(err)
        print(f"{src['name']}: {len(items)} candidate links"+(f" | {err}" if err else ""))
    # De-duplicate by URL-derived stable ID; preserve previously seen discoveries.
    byid={j["id"]:j for j in all_jobs}
    jobs=list(byid.values())
    # Conservative match: do not assert a match based only on a generic title.
    # User profile criteria are shown as review filters; official notice must confirm branch/category/age.
    jobs.sort(key=lambda x:(x["organisation"],x["post"].lower()))
    OUT.parent.mkdir(exist_ok=True)
    data={"meta":{"last_scan":datetime.now(timezone.utc).isoformat(),"scan_frequency":"Every 6 hours",
      "coverage":"India","profile":{"category":"SC","education":"B.Tech CSE","age_range":"26–30","employment":"Permanent / regular"},
      "sources":[s["name"] for s in cfg["sources"]],"scan_errors":errors,
      "notice":"Candidate links discovered from official pages. Data extraction is intentionally conservative; verify every detail in the original notice."},
      "jobs":jobs}
    OUT.write_text(json.dumps(data,indent=2,ensure_ascii=False))
    SEEN.write_text(json.dumps({"ids":sorted(set(old.get("ids",[]))|set(byid))},indent=2))
    print(f"Wrote {len(jobs)} candidate notice(s); {len(errors)} source error(s).")
if __name__=="__main__": main()

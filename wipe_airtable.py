#!/usr/bin/env python3
"""Clear the Leads table between demo takes."""
import os, json, urllib.request, urllib.parse
PAT=os.environ["AIRTABLE_PAT"]; U=f"https://api.airtable.com/v0/{os.environ['AIRTABLE_BASE_ID']}/{os.environ['AIRTABLE_TABLE_ID']}"
def req(url, method="GET"):
    r=urllib.request.Request(url, headers={"Authorization":f"Bearer {PAT}"}, method=method)
    with urllib.request.urlopen(r) as x: return json.loads(x.read() or b"{}")
recs=req(U)["records"]
for i in range(0, len(recs), 10):
    q="&".join(f"records[]={r['id']}" for r in recs[i:i+10])
    if q: req(f"{U}?{q}", "DELETE")
print(f"Cleared table ({len(recs)} rows deleted)")
